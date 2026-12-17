import os
import uuid
import glob
import json
import re
import subprocess
import threading
from flask import Flask, request, jsonify, send_file, render_template

YTDLP_FLAGS = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

app = Flask(__name__)
DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

jobs = {}


def run_download(job_id, url, format_choice, format_id):
    job = jobs[job_id]
    job["progress"] = {
        "percent": 0,
        "speed": "",
        "eta": "",
        "size": "",
        "stage": "Starting...",
        "retry_count": 0,
        "last_retry_msg": "",
        "logs": [],
        "tech": {
            "engine": "yt-dlp",
            "concurrency": "4 fragment workers (-N 4)",
            "max_retries": "10 attempts",
            "format": "MP3 (Audio)" if format_choice == "audio" else (format_id or "Best MP4"),
            "timeout": "2 hours limit",
            "output_template": f"{job_id}.%(ext)s",
        },
    }
    out_template = os.path.join(DOWNLOAD_DIR, f"{job_id}.%(ext)s")

    cmd = [
        "yt-dlp",
        "--no-playlist",
        "--newline",
        "-N", "4",
        "--retries", "10",
        "--fragment-retries", "10",
        "-o", out_template,
    ]

    if format_choice == "audio":
        cmd += ["-x", "--audio-format", "mp3"]
    elif format_id:
        cmd += ["-f", f"{format_id}+bestaudio/best", "--merge-output-format", "mp4"]
    else:
        cmd += ["-f", "bestvideo+bestaudio/best", "--merge-output-format", "mp4"]

    cmd.append(url)

    proc = None
    last_error_line = ""
    try:
        proc = subprocess.Popen(
            cmd,
            creationflags=YTDLP_FLAGS,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

        prog_regex = re.compile(
            r"\[download\]\s+([\d\.]+)%(?:\s+of\s+~?\s*([\d\.]+\w+))?(?:\s+at\s+([\d\.]+\w+/s))?(?:\s+ETA\s+([\d:]+))?"
        )

        for line in proc.stdout:
            line_str = line.strip()
            if not line_str:
                continue

            # Capture errors
            if "ERROR:" in line_str or "error:" in line_str.lower():
                last_error_line = line_str

            # Capture retry events
            if "retrying" in line_str.lower() or "retry" in line_str.lower():
                job["progress"]["retry_count"] += 1
                job["progress"]["last_retry_msg"] = line_str

            # Record event log (keep last 8 logs)
            if any(k in line_str for k in ["[download]", "[Merger]", "[ExtractAudio]", "[Fixup", "WARNING:", "ERROR:"]) or "retry" in line_str.lower():
                # Clean up repeated verbose download lines in logs buffer
                if not (job["progress"]["logs"] and "[download]" in line_str and "[download]" in job["progress"]["logs"][-1] and "%" in line_str and "%" in job["progress"]["logs"][-1]):
                    job["progress"]["logs"].append(line_str)
                    if len(job["progress"]["logs"]) > 8:
                        job["progress"]["logs"].pop(0)

            match = prog_regex.search(line_str)
            if match:
                percent_str, size_str, speed_str, eta_str = match.groups()
                try:
                    pct = float(percent_str)
                except (ValueError, TypeError):
                    pct = 0.0

                job["progress"]["percent"] = pct
                if size_str:
                    job["progress"]["size"] = size_str
                if speed_str:
                    job["progress"]["speed"] = speed_str
                if eta_str:
                    job["progress"]["eta"] = eta_str

                if pct >= 100:
                    job["progress"]["stage"] = "Processing download..."
                else:
                    job["progress"]["stage"] = f"Downloading {pct:.1f}%"
            elif "[Merger]" in line_str or "Merging formats" in line_str:
                job["progress"]["stage"] = "Merging video & audio..."
                job["progress"]["percent"] = 100
            elif "[ExtractAudio]" in line_str or ("Destination:" in line_str and line_str.endswith(".mp3")):
                job["progress"]["stage"] = "Converting audio to MP3..."
                job["progress"]["percent"] = 100
            elif "[Fixup" in line_str:
                job["progress"]["stage"] = "Finalizing file..."

        # Allow up to 2 hours (7200 seconds) for large video/movie downloads
        proc.wait(timeout=7200)

        if proc.returncode != 0:
            job["status"] = "error"
            job["error"] = last_error_line or "Download failed (yt-dlp returned error)"
            return

        files = glob.glob(os.path.join(DOWNLOAD_DIR, f"{job_id}.*"))
        # Exclude temporary download parts (.part, .ytdl)
        valid_files = [f for f in files if not f.endswith((".part", ".ytdl", ".temp"))]
        if not valid_files:
            job["status"] = "error"
            job["error"] = "Download completed but no file was found"
            return

        if format_choice == "audio":
            target = [f for f in valid_files if f.endswith(".mp3")]
            chosen = target[0] if target else valid_files[0]
        else:
            target = [f for f in valid_files if f.endswith(".mp4")]
            chosen = target[0] if target else valid_files[0]

        for f in files:
            if f != chosen:
                try:
                    os.remove(f)
                except OSError:
                    pass

        ext = os.path.splitext(chosen)[1]
        title = job.get("title", "").strip()
        # Sanitize title for filename
        if title:
            safe_title = "".join(c for c in title if c not in r'\/:*?"<>|').strip()[:150].strip()
            final_filename = f"{safe_title}{ext}" if safe_title else os.path.basename(chosen)
        else:
            safe_title = ""
            final_filename = os.path.basename(chosen)

        # Rename file on disk so downloads/ directory contains the human-readable title
        if safe_title:
            final_path = os.path.join(DOWNLOAD_DIR, final_filename)
            if os.path.exists(final_path) and os.path.abspath(final_path) != os.path.abspath(chosen):
                final_filename = f"{safe_title}_{job_id[:4]}{ext}"
                final_path = os.path.join(DOWNLOAD_DIR, final_filename)
            try:
                os.replace(chosen, final_path)
                chosen = final_path
            except OSError:
                pass

        job["status"] = "done"
        job["file"] = chosen
        job["filename"] = final_filename
    except subprocess.TimeoutExpired:
        if proc:
            proc.kill()
        job["status"] = "error"
        job["error"] = "Download timed out (2 hour limit exceeded)"
    except Exception as e:
        job["status"] = "error"
        job["error"] = str(e)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/info", methods=["POST"])
def get_info():
    data = request.json
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"error": "No URL provided"}), 400

    cmd = ["yt-dlp", "--no-playlist", "-j", url]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=60, creationflags=YTDLP_FLAGS
        )
        if result.returncode != 0:
            return jsonify({"error": result.stderr.strip().split("\n")[-1]}), 400

        info = json.loads(result.stdout)

        # Build quality options — keep best format per resolution
        best_by_height = {}
        for f in info.get("formats", []):
            height = f.get("height")
            if height and f.get("vcodec", "none") != "none":
                tbr = f.get("tbr") or 0
                if height not in best_by_height or tbr > (best_by_height[height].get("tbr") or 0):
                    best_by_height[height] = f

        formats = []
        for height, f in best_by_height.items():
            formats.append({
                "id": f["format_id"],
                "label": f"{height}p",
                "height": height,
            })
        formats.sort(key=lambda x: x["height"], reverse=True)

        return jsonify({
            "title": info.get("title", ""),
            "thumbnail": info.get("thumbnail", ""),
            "duration": info.get("duration"),
            "uploader": info.get("uploader", ""),
            "formats": formats,
        })
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Timed out fetching video info"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/download", methods=["POST"])
def start_download():
    data = request.json
    url = data.get("url", "").strip()
    format_choice = data.get("format", "video")
    format_id = data.get("format_id")
    title = data.get("title", "")

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    job_id = uuid.uuid4().hex[:10]
    jobs[job_id] = {"status": "downloading", "url": url, "title": title}

    thread = threading.Thread(target=run_download, args=(job_id, url, format_choice, format_id))
    thread.daemon = True
    thread.start()

    return jsonify({"job_id": job_id})


@app.route("/api/status/<job_id>")
def check_status(job_id):
    job = jobs.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    return jsonify({
        "status": job["status"],
        "error": job.get("error"),
        "filename": job.get("filename"),
        "progress": job.get("progress", {}),
    })


@app.route("/api/file/<job_id>")
def download_file(job_id):
    job = jobs.get(job_id)
    if not job or job["status"] != "done":
        return jsonify({"error": "File not ready"}), 404
    return send_file(job["file"], as_attachment=True, download_name=job["filename"])


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8899))
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, port=port)
