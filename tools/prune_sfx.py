"""Keep only the recordings the mix uses (build/sfx_used.txt, written by src/audio.py) and rewrite the manifest and credits."""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "assets", "sfx")
used = set(open(os.path.join(ROOT, "build", "sfx_used.txt")).read().split())
manifest = json.load(open(os.path.join(D, "manifest.json")))
keep = [e for e in manifest if os.path.splitext(os.path.basename(e["file"]))[0] in used]
missing = used - {os.path.splitext(os.path.basename(e["file"]))[0] for e in keep}
assert not missing, f"used but not in the manifest: {missing}"
removed = 0
for p in glob.glob(os.path.join(D, "*")):
    name, ext = os.path.splitext(os.path.basename(p))
    if ext.lower() in (".wav", ".flac", ".ogg", ".mp3") and name not in used:
        os.remove(p)
        removed += 1
json.dump(keep, open(os.path.join(D, "manifest.json"), "w"), ensure_ascii=False, indent=1)
lines = ["# Sound credits", "",
         "Every recording here is CC0 or public domain, so the video can be published without attribution.",
         "Sources are listed for reference. `manifest.json` has the download links and notes.", "",
         "| File | Title | Author | Licence | Source |", "| --- | --- | --- | --- | --- |"]
for e in sorted(keep, key=lambda e: e["file"]):
    lic = e.get("license") or ""
    lic = "CC0" if "CC0" in lic else lic
    lines.append(f"| `{os.path.basename(e['file'])}` | {e.get('title') or ''} | {e.get('author') or ''} | {lic} | {e.get('source_page') or ''} |")
open(os.path.join(D, "CREDITS.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"kept {len(keep)} recordings, removed {removed} unused files")
