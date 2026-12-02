"""Print analysis for files / globs.  usage: probe.py file_or_glob ..."""
import sys, glob
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sfxlib import *

for pat in sys.argv[1:]:
    for f in sorted(glob.glob(pat)):
        try:
            r = analyse(decode(f))
        except Exception as e:
            print(f, "ERR", e)
            continue
        print(f.split("/")[-1][:42].ljust(42), r["duration_s"], r["rms_dbfs"], r["centroid_hz"], "ons", r["onsets"], "per", r["period_s"])
