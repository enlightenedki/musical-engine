"""Word timings for the voice clips of the current episode (SBROS_EP) -> <build dir>/transcripts.json."""
import glob
import json
import os
import subprocess

import numpy as np
from faster_whisper import WhisperModel

EP = os.environ.get("SBROS_EP", "1")
B = "build" if EP == "1" else "build" + EP
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
dst = f"{B}/transcripts.json"
out = json.load(open(dst)) if os.path.exists(dst) else {}  # resume: clips already done are kept
for f in sorted(glob.glob(f"{B}/[vw]??.wav")):
    if os.path.basename(f)[:3] in out:
        continue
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
    json.dump(out, open(dst, "w"), ensure_ascii=False)
print("DONE")
