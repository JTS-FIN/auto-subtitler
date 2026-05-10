import json
import math
import argparse
import os

def format_timestamp(seconds):
    """Converts seconds to SRT format HH:MM:SS,mmm"""
    hours = math.floor(seconds / 3600)
    minutes = math.floor((seconds % 3600) / 60)
    secs = math.floor(seconds % 60)
    msecs = math.floor((seconds - math.floor(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{msecs:03d}"

def process_whisper_json(input_file, words_per_group):
    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    all_words = []
    for segment in data.get('segments', []):
        if 'words' in segment:
            all_words.extend(segment['words'])

    srt_output = []
    counter = 1

    # Group words (e.g., 3 words at a time)
    for i in range(0, len(all_words), words_per_group):
        group = all_words[i : i + words_per_group]
        
        # Create a separate frame for each word in the group to handle highlighting
        for j in range(len(group)):
            current_word_data = group[j]
            start_time = current_word_data['start']
            
            # End time is either the end of this word or the start of the next (prevents flickering)
            if j < len(group) - 1:
                end_time = group[j+1]['start']
            else:
                end_time = current_word_data['end']

            # Build text line where only the active word is yellow
            formatted_parts = []
            for k in range(len(group)):
                word_text = group[k]['word'].strip()
                if k == j:
                    # Active word in yellow
                    formatted_parts.append(f'<font color="#FFFF00">{word_text}</font>')
                else:
                    # Other words in white
                    formatted_parts.append(f'<font color="#FFFFFF">{word_text}</font>')
            
            line_text = " ".join(formatted_parts)

            srt_output.append(f"{counter}")
            srt_output.append(f"{format_timestamp(start_time)} --> {format_timestamp(end_time)}")
            srt_output.append(f"{line_text}\n")
            counter += 1

    output_filename = os.path.splitext(input_file)[0] + "_highlight.srt"
    with open(output_filename, 'w', encoding='utf-8') as f:
        f.write('\n'.join(srt_output))

    print(f"Done! Created highlighted SRT: {output_filename}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    parser.add_argument("word_count", type=int)
    args = parser.parse_args()
    process_whisper_json(args.input_file, args.word_count)