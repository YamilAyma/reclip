# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> [!NOTE]
> This repository is a fork of [`averygan/reclip`](https://github.com/averygan/reclip) maintained by [`YamilAyma/reclip`](https://github.com/YamilAyma/reclip).

## [1.1.0] - 2026-10-20

### Added
- **Real-time Download Progress:** Visual progress bar in the web UI showing live download percentage, transfer speed (MiB/s), estimated time remaining (ETA), and target file size.
- **Connection Retry Alerts:** Live detection and banner notification when yt-dlp triggers network fragment retries.
- **Technical Observability Accordion:** Collapsible drawer per card showing yt-dlp parameters (concurrency, format, timeout limits, active retries) and a real-time event log console.
- **Windows Desktop Control Panel (`reclip_app.pyw`):** Lightweight desktop GUI with one-click server start/stop, browser launcher, and System Tray minimization.
- **Official App Branding & Icons:** High-resolution multi-size icons (`static/icon.ico`, `static/icon.png`) applied to window headers, system tray, and Windows taskbar.
- **Shortcut Generator (`create_shortcut.ps1`):** PowerShell script to create Desktop and taskbar-ready shortcuts with official branding.
- **Extended Dependencies:** Added `pystray` and `pillow` to `requirements.txt`.

### Changed
- **Heavy Media & Movie Support:** Extended process timeout from 5 minutes (300s) to 2 hours (7200s), enabling downloads of large video files (>2 GB).
- **Accelerated Multi-fragment Downloads:** Added `-N 4` concurrent fragment downloading and automated retry resilience (`--retries 10 --fragment-retries 10`).
- **Human-readable File Naming:** Downloaded files on disk (`downloads/`) and browser saves are automatically named after the sanitized real media title instead of internal UUIDs.
- **Clean Git Tracking:** Updated `.gitignore` to exclude build artifacts, PyInstaller outputs, and OS shortcuts.

### Fixed
- **Large Download Aborts:** Fixed issue where downloads exceeding 5 minutes were killed with truncated `.part` files.
- **Windows Shell Compatibility:** Fixed virtual environment activation paths and Python command resolution for Windows environments.

## [1.0.0] - 2026-04-09

### Added
- Initial upstream release by `averygan/reclip`:
  - Flask-based web interface for yt-dlp media extraction.
  - Video (MP4) and audio (MP3) extraction with quality selector.
  - Multi-URL batch fetching and bulk download.
  - Docker container configuration.

[1.1.0]: https://github.com/YamilAyma/reclip/compare/1.0.0...v1.1.0
[1.0.0]: https://github.com/averygan/reclip/tree/37effdc

