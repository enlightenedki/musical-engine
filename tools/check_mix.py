"""Transcribe the final mix and print it, to verify the voice edit reads as one coherent story."""
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
segs, _ = m.transcribe(audio, language="ru", beam_size=5, vad_filter=True, condition_on_previous_text=False)
for s in segs:
    print(f"{s.start:6.1f} {s.text.strip()}")
