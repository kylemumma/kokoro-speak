import os
import re
import sounddevice as sd
from kokoro import KPipeline

# 1. Read and clean the Markdown file
file_path = "document.md"
if not os.path.exists(file_path):
    print(f"Error: {file_path} not found. Please create it first.")
    exit()

with open(file_path, "r", encoding="utf-8") as f:
    raw_text = f.read()

# Strip basic MD symbols (#, *, `, etc.) so the AI doesn't try to read them
clean_text = re.sub(r'(#+\s+|\*+|- \s+|`+)', '', raw_text)

# 2. Initialize the Kokoro Pipeline ('a' = American English)
pipeline = KPipeline(lang_code='a')

# 3. Stream the audio chunk-by-chunk to the speakers
print("Starting playback... (Streaming)")
generator = pipeline(clean_text, voice='af_heart', speed=1.0)

for _, _, audio in generator:
    # Play the chunk immediately. blocking=True keeps chunks from overlapping.
    sd.play(audio, samplerate=24000)
    sd.wait() 

print("Finished reading.")
