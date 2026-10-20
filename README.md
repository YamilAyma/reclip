# ReClip

> [!NOTE]
> Este es un **fork** del repositorio original de [`averygan/reclip`](https://github.com/averygan/reclip), mantenido por [`YamilAyma/reclip`](https://github.com/YamilAyma/reclip).
> Incluye mejoras sustanciales: barra de progreso en tiempo real con métricas (velocidad, ETA, peso), panel de observabilidad técnica (logs y detalles de yt-dlp), detección de reintentos de red, soporte para archivos pesados y películas (timeout ampliado a 2h, descargas concurrentes por fragmentos `-N 4`), guardado con nombres legibles en disco, y una app de escritorio nativa para Windows con System Tray y acceso directo para la barra de tareas.

A self-hosted, open-source video and audio downloader with a clean web UI. Paste links from YouTube, TikTok, Instagram, Twitter/X, and 1000+ other sites — download as MP4 or MP3.

![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

https://github.com/user-attachments/assets/419d3e50-c933-444b-8cab-a9724986ba05

![ReClip MP3 Mode](assets/preview-mp3.png)

## Features & Fork Enhancements

- **Descargas desde 1000+ sitios** compatibles a través de [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- **Extracción de video MP4 o audio MP3** con selector de calidad/resolución
- **Descargas masivas (Bulk)** con deduplicación automática de enlaces
- 🚀 **Progreso y métricas en vivo:** Barra visual de progreso, velocidad de transferencia (MiB/s), tiempo estimado (ETA) y tamaño total
- 🔍 **Observabilidad técnica:** Acordeón desplegable con parámetros de ejecución, concurrencia de fragmentos y buffer de logs de eventos en tiempo real
- 🔄 **Detección y alerta de reintentos:** Banner informativo en vivo cuando ocurren reconexiones o reintentos de fragmentos
- 🎬 **Soporte para archivos pesados y películas (2GB+):** Timeout extendido a 2 horas, concurrencia acelerada (`-N 4`) y tolerancia a microcortes de red (`--retries 10 --fragment-retries 10`)
- 🏷️ **Nombres limpios y legibles:** Renombrado automático en disco (`downloads/`) y navegador con el título real y sanitizado
- 🖥️ **Panel de control de escritorio (Windows):** Aplicación nativa (`reclip_app.pyw`) con control de inicio/apagado del servidor, minimización a la bandeja del sistema (System Tray) e icono oficial para la barra de tareas
- **Interfaz minimalista:** Vanilla HTML/CSS/JS sin dependencias de frameworks ni pasos de compilación

## Quick Start

### 1. Opción Web / Terminal:

```bash
brew install yt-dlp ffmpeg    # or: winget install yt-dlp Gyan.FFmpeg (Windows)
git clone https://github.com/YamilAyma/reclip.git
cd reclip
./reclip.sh                   # En Git Bash / Linux / macOS
```

Abre **http://localhost:8899**.

### 2. Opción Desktop (Windows App & Barra de Tareas):

1. Clona el repositorio e instala las dependencias:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Ejecuta el creador de acceso directo en PowerShell:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\create_shortcut.ps1
   ```
3. Se generará el acceso directo **ReClip** en tu Escritorio con el icono oficial, listo para anclar a la barra de tareas.

### 3. Docker:

```bash
docker build -t reclip . && docker run -p 8899:8899 reclip
```

## Supported Sites

Cualquier sitio compatible con [yt-dlp](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), incluyendo YouTube, TikTok, Instagram, Twitter/X, Reddit, Facebook, Vimeo, Twitch, Dailymotion, SoundCloud, Loom, Streamable, Pinterest, Tumblr, Threads, LinkedIn y más de 1000 plataformas adicionales.

## License

[MIT](LICENSE)
