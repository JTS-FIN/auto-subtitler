# Auto-Subtitle Highlighter 🎬

An automated workflow to generate high-engagement subtitles for videos, featuring a "karaoke-style" highlighting effect where the active word changes color as it's spoken.

## How it Works
1. **OpenAI Whisper**: Transcribes the audio and generates precise word-level timestamps.
2. **Python Script**: Processes the JSON data to group words and apply HTML-based color highlighting to the active word.
3. **FFmpeg**: Burns the generated SRT file directly into the video with custom styling.

## Prerequisites

Ensure you have the following installed on your system:

* **Python 3.8+**
* **FFmpeg**
* **OpenAI Whisper**

### Installation (Ubuntu/Debian)
```bash
sudo apt install ffmpeg python3 pip
pip install openai-whisper
```

## Attribution

This readme and code is mostly made with Google Gemini (thinking model that was live at 2026-05-09).