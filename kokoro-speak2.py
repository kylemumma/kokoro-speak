#!/usr/bin/env python3
import argparse
import sys
import os
import re
import sounddevice as sd
from kokoro import KPipeline

def clean_markdown(text):
    # Strip headers, bold/italics, lists, and backticks so the AI doesn't read them
    return re.sub(r'(#+\s+|\*+|- \s+|`+|>\s+)', '', text)

def main():
    parser = argparse.ArgumentParser(
        description="Stream a Markdown (.md) file directly to your speakers using Kokoro TTS."
    )
    parser.add_argument("file", help="Path to the Markdown file.")
    parser.add_argument(
        "-v", "--voice", 
        default="af_heart", 
        help="Voice to use (e.g., af_heart, am_adam, bf_emma). Default: af_heart"
    )
    parser.add_argument(
        "-s", "--speed", 
        type=float, 
        default=1.0, 
        help="Speaking speed multiplier (e.g., 1.0, 1.2). Default: 1.0"
    )
    parser.add_argument(
        "-l", "--lang", 
        default="a", 
        help="Language code ('a' for US English, 'b' for UK English). Default: a"
    )

    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' does not exist.", file=sys.stderr)
        sys.exit(1)

    print(f"Reading file text...")
    with open(args.file, "r", encoding="utf-8") as f:
        raw_text = f.read()

    clean_text = clean_markdown(raw_text)

    print("Initializing Kokoro pipeline...")
    pipeline = KPipeline(lang_code=args.lang)

    print(f"Streaming playback using voice '{args.voice}' (Speed: {args.speed}x)...")
    print("Press Ctrl+C to stop.")
    
    try:
        generator = pipeline(clean_text, voice=args.voice, speed=args.speed)
        for _, _, audio in generator:
            sd.play(audio, samplerate=24000)
            sd.wait()  # Keep chunks from overlapping
    except KeyboardInterrupt:
        print("\nPlayback stopped by user.")
        sd.stop()
        sys.exit(0)

    print("Finished reading.")

if __name__ == "__main__":
    main()
