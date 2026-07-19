#!/usr/bin/env python3
import re
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import sounddevice as sd
from kokoro import KPipeline

def clean_markdown(text):
    # Strip headers, bold/italics, lists, and backticks so the AI doesn't read them
    return re.sub(r'(#+\s+|\*+|- \s+|`+|>\s+)', '', text)

class KokoroTTSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kokoro TTS Reader")
        self.root.geometry("600x500")
        
        # Thread control flag
        self.stop_requested = False
        self.playback_thread = None

        self.setup_ui()

    def setup_ui(self):
        # --- Top Options Frame ---
        options_frame = ttk.LabelFrame(self.root, text=" Settings ", padding=10)
        options_frame.pack(fill="x", padx=10, pady=5)

        # Language dropdown
        ttk.Label(options_frame, text="Language:").grid(row=0, column=0, sticky="w", padx=5)
        self.lang_var = tk.StringVar(value="a")
        self.lang_combo = ttk.Combobox(options_frame, textvariable=self.lang_var, width=12, state="readonly")
        self.lang_combo['values'] = ('a (US English)', 'b (UK English)')
        self.lang_combo.current(0)
        self.lang_combo.grid(row=0, column=1, padx=5, pady=5)

        # Voice entry
        ttk.Label(options_frame, text="Voice:").grid(row=0, column=2, sticky="w", padx=5)
        self.voice_var = tk.StringVar(value="af_heart")
        self.voice_entry = ttk.Entry(options_frame, textvariable=self.voice_var, width=12)
        self.voice_entry.grid(row=0, column=3, padx=5, pady=5)

        # Speed slider
        ttk.Label(options_frame, text="Speed:").grid(row=0, column=4, sticky="w", padx=5)
        self.speed_scale = ttk.Scale(options_frame, from_=0.5, to=2.0, value=1.0, orient="horizontal", length=120)
        self.speed_scale.grid(row=0, column=5, padx=5, pady=5)

        # --- Text Input Frame ---
        text_frame = ttk.Frame(self.root, padding=10)
        text_frame.pack(fill="both", expand=True)

        ttk.Label(text_frame, text="Enter text or paste Markdown below:").pack(anchor="w", pady=2)
        
        self.text_area = tk.Text(text_frame, wrap="word", undo=True)
        self.text_area.pack(fill="both", expand=True)

        # --- Button Toolbar ---
        btn_frame = ttk.Frame(self.root, padding=10)
        btn_frame.pack(fill="x")

        self.btn_load = ttk.Button(btn_frame, text="Open File", command=self.load_file)
        self.btn_load.pack(side="left", padx=5)

        self.btn_clear = ttk.Button(btn_frame, text="Clear text", command=lambda: self.text_area.delete("1.0", tk.END))
        self.btn_clear.pack(side="left", padx=5)

        self.btn_stop = ttk.Button(btn_frame, text="Stop", command=self.stop_playback, state="disabled")
        self.btn_stop.pack(side="right", padx=5)

        self.btn_speak = ttk.Button(btn_frame, text="Speak", command=self.start_playback, style="Accent.TButton")
        self.btn_speak.pack(side="right", padx=5)

        # --- Status Bar ---
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w", padding=5)
        status_bar.pack(fill="x", side="bottom")

    def load_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Markdown files", "*.md"), ("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    self.text_area.delete("1.0", tk.END)
                    self.text_area.insert("1.0", f.read())
                self.status_var.set(f"Loaded {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file:\n{e}")

    def start_playback(self):
        raw_text = self.text_area.get("1.0", tk.END).strip()
        if not raw_text:
            messagebox.showwarning("Warning", "Please enter or load some text first.")
            return

        self.stop_requested = False
        self.btn_speak.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.btn_load.config(state="disabled")
        
        # Run the TTS generation in a separate thread so the GUI doesn't hang
        self.playback_thread = threading.Thread(target=self.tts_worker, args=(raw_text,))
        self.playback_thread.daemon = True
        self.playback_thread.start()

    def tts_worker(self, raw_text):
        clean_text = clean_markdown(raw_text)
        lang_code = self.lang_var.get().split()[0] # Grabs just 'a' or 'b'
        voice = self.voice_var.get().strip()
        speed = float(self.speed_scale.get())

        self.status_var.set("Initializing Kokoro pipeline...")
        try:
            pipeline = KPipeline(lang_code=lang_code)
            self.status_var.set("Generating and playing audio...")
            
            generator = pipeline(clean_text, voice=voice, speed=speed)
            
            for _, _, audio in generator:
                if self.stop_requested:
                    break
                sd.play(audio, samplerate=24000)
                sd.wait()
                
            self.status_var.set("Playback finished.")
        except Exception as e:
            self.status_var.set("Error during playback.")
            # Trigger popups safely from background thread using root.after
            self.root.after(0, lambda: messagebox.showerror("TTS Error", str(e)))
        finally:
            # Reset UI buttons safely
            self.root.after(0, self.reset_ui_state)

    def stop_playback(self):
        self.stop_requested = True
        sd.stop()
        self.status_var.set("Playback stopped by user.")

    def reset_ui_state(self):
        self.btn_speak.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.btn_load.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = KokoroTTSApp(root)
    root.mainloop()
