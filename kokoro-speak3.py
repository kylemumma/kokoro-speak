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
        description="Stream text or a Markdown file directly to your speakers using Kokoro TTS."
    )
    parser.add_argument(
        "file", 
        nargs="?", 
        default=None, 
        help="Path to the Markdown file. If omitted, reads from standard input (stdin)."
    )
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

    # Determine data source: File vs Stdin
    if args.file:
        if not os.path.exists(args.file):
            print(f"Error: File '{args.file}' does not exist.", file=sys.stderr)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            raw_text = f.read()
    else:
        # Check if stdin is just an empty terminal interactive prompt
        if sys.stdin.isatty():
            print("Reading from terminal. Type your text, then press Ctrl+D (Ctrl+Z on Windows) to start speaking...", file=sys.stderr)
        raw_text = sys.stdin.read()

    if not raw_text.strip():
        print("Error: No text provided.", file=sys.stderr)
        sys.exit(1)

    clean_text = clean_markdown(raw_text)

    print("Initializing Kokoro pipeline...", file=sys.stderr)
    pipeline = KPipeline(lang_code=args.lang)

    print(f"Streaming playback using voice '{args.voice}'...", file=sys.stderr)
    
    try:
        generator = pipeline(clean_text, voice=args.voice, speed=args.speed)
        for _, _, audio in generator:
            sd.play(audio, samplerate=24000)
            sd.wait() 
    except KeyboardInterrupt:
        print("\nPlayback stopped by user.", file=sys.stderr)
        sd.stop()
        sys.exit(0)

if __name__ == "__main__":
    main()
