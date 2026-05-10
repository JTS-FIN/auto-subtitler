#!/bin/bash

# Check if input file is provided
if [ -z "$1" ]; then
    echo "Usage: ./process_video.sh video_file.mp4"
    exit 1
fi

INPUT_VIDEO="$1"
FILENAME=$(basename -- "$INPUT_VIDEO")
BASENAME="${FILENAME%.*}"
CACHE_DIR="./cache"
FINAL_OUTPUT="${BASENAME}_with_subtitles.mp4"

# 1. Dependency check function
check_dependency() {
    if ! command -v "$1" &> /dev/null; then
        echo "Error: '$1' is not installed."
        case "$1" in
            whisper) echo "Install OpenAI Whisper: 'pip install openai-whisper'" ;;
            python3) echo "Install Python 3: https://www.python.org/" ;;
            ffmpeg)  echo "Install FFmpeg: 'brew install ffmpeg' (Mac) or 'sudo apt install ffmpeg' (Linux)" ;;
        esac
        exit 1
    fi
}

check_dependency "whisper"
check_dependency "python3"
check_dependency "ffmpeg"

# 2. Create cache directory if it doesn't exist
mkdir -p "$CACHE_DIR"

echo "--- Step 1: Starting Whisper transcription ---"
whisper "$INPUT_VIDEO" --model large-v3 --language fi --device cuda --word_timestamps True --output_format json --output_dir "$CACHE_DIR"

# Ensure JSON was created
JSON_FILE="$CACHE_DIR/${BASENAME}.json"
if [ ! -f "$JSON_FILE" ]; then
    echo "Error: Whisper failed to create JSON file."
    exit 1
fi

echo "--- Step 2: Converting JSON to SRT with highlights ---"
python3 convert_json_to_srt.py "$JSON_FILE" 3

# The Python script saves the file with the suffix _highlight.srt
HIGHLIGHT_SRT="$CACHE_DIR/${BASENAME}_highlight.srt"

echo "--- Step 3: Burning subtitles into video with FFmpeg ---"
ffmpeg -i "$INPUT_VIDEO" -vf "subtitles=${HIGHLIGHT_SRT}:force_style='Alignment=2,MarginV=40,FontSize=14,Bold=1,OutlineColour=&H000000,BorderStyle=1,Outline=1,Shadow=0'" -crf 28 -c:a copy "$FINAL_OUTPUT" -y

echo "--- PROCESS COMPLETE! ---"
echo "Result: $FINAL_OUTPUT"
echo "Temporary files are located in: $CACHE_DIR"