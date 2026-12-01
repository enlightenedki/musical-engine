import json, glob, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
out = {}
for f in sorted(glob.glob("build/v??.wav")):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    segs, info = m.transcribe(audio, language="ru", word_timestamps=True, beam_size=5,
                              vad_filter=False, condition_on_previous_text=False)
    words = []
    for s in segs:
        for w in s.words:
            words.append([round(w.start, 2), round(w.end, 2), w.word.strip()])
    k = os.path.basename(f)[:3]
    out[k] = {"dur": len(audio) / 16000, "words": words}
    print(k, "::", " ".join(w[2] for w in words), flush=True)
    json.dump(out, open("build/transcripts.json", "w"), ensure_ascii=False)
print("DONE")
