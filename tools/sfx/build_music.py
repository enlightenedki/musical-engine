"""Build music_N.flac (48 kHz stereo, <=240 s, peak -3 dBFS) and merge into manifest.json."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from sfxlib import *
from music_probe import prof

OUT = "/tmp/hoplite/workspace/assets/sfx/"
R = "/tmp/sfx_raw/oga/"
META = json.load(open("/tmp/sfx_raw/oga_meta.json"))

# role, slug, file, start, end, fade_out_s, filename on OGA, notes
TRACKS = [
    ("music_1", "trepidation", "trepidation/trepidation.flac", 0, None, 3.0, "trepidation.flac",
     "Tags on page: tense, suspense, mysterious, loop. Steady dark bed with a soft ~1 Hz pulse of low events; no drums identified. Trailing digital silence trimmed."),
    ("music_2", "dark-ambient-drone", "dark-ambient-drone/dark_ambient_drone.flac", 0, 200, 4.0, "dark_ambient_drone.flac",
     "Tags on page: ambient, drone, dark, loop. 336 s source cut to first 200 s with 4 s fade-out. Very static low drone (74% of energy <200 Hz), almost no onsets. Channels near anti-correlated (stereo-corr -0.10): check mono compatibility."),
    ("music_3", "abandon-hope", "abandon-hope/abandon_hope_3.mp3", 0, None, 3.0, "abandon_hope_3.mp3",
     "Tags on page: drone, synth, dystopian, ambient (author cinameng / James Gargette). 120 s quiet pad (-35 dB RMS), practically no onsets, no pulse. Source is mp3 (page also offers abandon_hope_4.mp3)."),
    ("music_4", "nobodys-home", "nobodys-home/nobodys_home.wav", 0, None, 3.0, "nobodys_home.wav",
     "Tags on page: horror, mystery, suspense. 146 s; low-heavy (82% <200 Hz) with ~0.9 onsets/s; level rises from -23 to -17 dB RMS during the track. Extra candidate."),
]

man_path = OUT + "manifest.json"
man = json.load(open(man_path)) if os.path.exists(man_path) else []
man = [e for e in man if not e["role"].startswith("music_")]
for role, slug, rel, s, e, fo, fname, notes in TRACKS:
    a = decode(R + rel)
    a = a[int(s * SR):int(e * SR) if e else len(a)]
    m = np.abs(a).max(1)
    idx = np.where(m > m.max() * 10 ** (-60 / 20))[0]
    a = a[idx[0]: idx[-1] + 1]
    a = a[: 240 * SR]
    n = int(fo * SR)
    a = a.copy()
    a[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    k = int(0.01 * SR)
    a[:k] *= np.linspace(0, 1, k)[:, None]
    a = normalise(a)
    tmp = "/tmp/sfx_raw/_m.wav"
    wavfile.write(tmp, SR, (np.clip(a, -1, 1) * 32767).astype(np.int16))
    outp = OUT + role + ".flac"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-c:a", "flac", "-compression_level", "8", outp], check=True)
    d, steps, c, od, low, corr = prof(outp)
    mm = META[slug]
    man.append(dict(role=role, file=role + ".flac", duration_s=round(d, 1), channels=2, title=mm["title"], source_page=mm["url"],
                    download_url="https://opengameart.org/sites/default/files/" + fname, author=mm["author"], license=mm["license"], confidence="high",
                    analysis=dict(rms_dbfs_per_10s=steps, centroid_hz=round(c), onsets_per_s=round(od, 2), energy_below_200hz=round(low, 2),
                                  stereo_correlation=round(float(corr), 2), peak_dbfs=-3.0), notes=notes))
    print(role, round(d), "s", os.path.getsize(outp) // 1000, "KB", "cent", round(c), "ons/s", round(od, 2))
man.sort(key=lambda x: x["role"])
json.dump(man, open(man_path, "w"), indent=1, ensure_ascii=False)
