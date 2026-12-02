"""Verify manifest: files exist + decode, one line per role, list missing required roles; also writes CREDITS.md."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from sfxlib import decode, db

D = "/tmp/hoplite/workspace/assets/sfx/"
REQUIRED = ["amb_office", "amb_night_city", "amb_room_quiet", "amb_stairwell", "keyboard_typing", "mouse_click", "clock_tick", "heartbeat",
            "breath_fast", "breath_gasp", "siren_police", "car_pass", "car_idle", "elevator_ding", "elevator_hum", "elevator_door",
            "doorbell_1", "doorbell_2", "door_open", "door_close", "lock_turn", "footsteps_hard", "footsteps_stairs", "radio_static",
            "phone_line_noise", "light_switch", "cloth_rustle", "swing_creak", "stamp_thud"] + \
           [f"whoosh_{i}" for i in range(1, 5)] + [f"impact_low_{i}" for i in range(1, 4)] + [f"riser_{i}" for i in (1, 2)] + \
           [f"ui_blip_{i}" for i in range(1, 7)] + [f"music_{i}" for i in range(1, 4)]

man = json.load(open(D + "manifest.json"))
have = set()
bad = 0
total = 0
for e in man:
    p = D + e["file"]
    total += os.path.getsize(p) if os.path.exists(p) else 0
    if not os.path.exists(p):
        print("MISSING FILE", e["file"])
        bad += 1
        continue
    try:
        a = decode(p)
    except Exception as ex:
        print("DECODE FAIL", e["file"], ex)
        bad += 1
        continue
    have.add(e["role"])
    print(f"{e['role']:24s} {len(a) / 48000:7.2f}s  ch{e['channels']}  peak {db(np.abs(a).max()):6.1f}  rms {db(np.sqrt((a ** 2).mean())):6.1f}  {e['license'][:22]:22s} {e['confidence']}")
    lic = e["license"].lower()
    if not (lic.startswith("cc0") or lic.startswith("public domain") or lic.startswith("creative commons zero")):
        print("   !! LICENCE CHECK", e["license"])
print("\nmissing required roles:", [r for r in REQUIRED if r not in have] or "none")
print("files:", len(man), "problems:", bad, "dir size MB:", round(sum(os.path.getsize(D + f) for f in os.listdir(D)) / 1e6, 1))

with open(D + "CREDITS.md", "w", encoding="utf8") as f:
    f.write("# Sound credits\n\nAll files below are CC0 / Public Domain as stated by the source page. Processing: 48 kHz, trimmed, 10 ms edge fades (loop beds: crossfade-closed instead), peak-normalised to -3 dBFS.\n\n")
    f.write("| file | title | author | licence (as stated by source) | source |\n|---|---|---|---|---|\n")
    for e in man:
        f.write(f"| {e['file']} | {e['title']} | {e['author']} | {e['license']} | {e['source_page']} |\n")
