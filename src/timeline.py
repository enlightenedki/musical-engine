"""Resolve the edit list into absolute times, word timings and caption cues."""
import difflib
import importlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.environ.get("SBROS_EP", "1")  # which episode to build: its edit list is script.py / script2.py
_script = importlib.import_module("script" if EP == "1" else "script" + EP)
SEQ = _script.SEQ
AD_PAUSE = getattr(_script, "AD_PAUSE", None)  # (item id, offset): where the ad break freezes the film
BUILD = os.path.join(ROOT, "build" if EP == "1" else "build" + EP)
FPS = 60
ENV_FPS = 30  # rate of the speech envelope used for lip sync
BEEP_LEN = 0.17


def norm(w):
    return re.sub(r"[^0-9a-zа-я]", "", w.lower().replace("ё", "е"))


def parse_chunks(text):
    """-> list of chunks, each a list of (word, color)."""
    chunks = []
    color = None
    for raw in text.split("|"):
        words = []
        for tok in raw.split():
            if tok.startswith("*"):
                color, tok = "y", tok[1:]
            elif tok.startswith("{"):
                color, tok = "r", tok[1:]
            c = color
            m = re.search(r"[*}]", tok)
            if m:
                tok = tok[:m.start()] + tok[m.start() + 1:]
                color = None
            words.append((tok, c))
        chunks.append(words)
    return chunks


def align(tokens, wh, s, e):
    """Start time (clip-relative) for each caption token, from whisper word times.

    A token written `28.~двадцать~восемь` is shown as «28.» and matched against the words after the tildes,
    for when the recogniser spells a number differently from the caption.
    """
    keys, owner = [], []
    for i, tok in enumerate(tokens):
        for k in (tok.split("~")[1:] or [tok]):
            keys.append(norm(k))
            owner.append(i)
    b = [norm(w[2]) for w in wh]
    times = [None] * len(tokens)
    for blk in difflib.SequenceMatcher(None, keys, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            i = owner[blk.a + k]
            if keys[blk.a + k] and times[i] is None:
                times[i] = min(max(wh[blk.b + k][0], s), e)
    known = [(i, t) for i, t in enumerate(times) if t is not None]
    for i in range(len(times)):
        if times[i] is None:
            lo = max([k for k in known if k[0] < i], default=(-1, s))
            hi = min([k for k in known if k[0] > i], default=(len(times), e))
            times[i] = lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / (hi[0] - lo[0])
    for i in range(1, len(times)):
        times[i] = max(times[i], times[i - 1])
    return times


class Timeline:
    def __init__(self):
        tr = json.load(open(os.path.join(BUILD, "transcripts.json")))
        self.items, self.beeps, self.marks, self.caps = {}, {}, {}, []
        self.order = []  # voice items, in playback order
        t = 0.0
        for it in SEQ:
            if it["kind"] == "gap":
                t += it["d"]
            elif it["kind"] == "mark":
                self.marks[it["id"]] = t
            elif it["kind"] == "beep":
                self.beeps[it["id"]] = [t + p for p in it["pattern"]]
                t += it["pattern"][-1] + BEEP_LEN
            else:
                chunks = parse_chunks(it["text"])
                tokens = [w for ch in chunks for w, _ in ch]
                chunks = [[(w.split("~")[0], colr) for w, colr in ch] for ch in chunks]
                if it["kind"] == "text":  # a caption with no recording behind it: words spread evenly
                    s, e = 0.0, it["d"]
                    wt = [e * 0.92 * i / len(tokens) for i in range(len(tokens))]
                else:
                    clip = tr[it["clip"]]
                    s = it["s"]
                    e = it["e"] if it["e"] is not None else min(clip["dur"], clip["words"][-1][1] + 0.3)
                    wh = [w for w in clip["words"] if s - 0.05 <= (w[0] + w[1]) / 2 <= e + 0.05]
                    wt = align(tokens, wh, s, e)
                    self.order.append(it["id"])
                words = [(norm(tok.split("~")[0]), t + (x - s)) for tok, x in zip(tokens, wt)]
                item = dict(it, s=s, e=e, t0=t, t1=t + (e - s), words=words)
                self.items[it["id"]] = item
                k = 0
                starts, offs = [], []
                for ch in chunks:
                    starts.append(max(t, words[k][1] - 0.06))
                    offs.append(k)
                    k += len(ch)
                for i, ch in enumerate(chunks):
                    c1 = starts[i + 1] if i + 1 < len(chunks) else item["t1"] + 0.12
                    wt = [w[1] for w in words[offs[i]:offs[i] + len(ch)]]  # when each word is spoken
                    self.caps.append({"t0": starts[i], "t1": c1, "words": ch, "who": it["who"], "wt": wt})
                t = item["t1"]
        self.total = t

    def at(self, id, word=None, n=1, off=0.0):
        """Absolute time of an item start, a beep, a mark, or the n-th word starting with `word`."""
        if id in self.beeps:
            return self.beeps[id][n - 1] + off
        if id in self.marks:
            return self.marks[id] + off
        it = self.items[id]
        if word is None:
            return it["t0"] + off
        p = norm(word)
        hits = [t for w, t in it["words"] if w == p] or [t for w, t in it["words"] if w.startswith(p)]
        if len(hits) < n:
            raise KeyError(f"no word «{word}» (n={n}) in {id}: {' '.join(w for w, _ in it['words'])}")
        return hits[n - 1] + off

    def end(self, id, off=0.0):
        return self.items[id]["t1"] + off


TL = Timeline()

if __name__ == "__main__":
    print(f"total {TL.total:.2f}s, {len(TL.caps)} captions")
    for i in TL.items:
        it = TL.items[i]
        print(f"{i} {it['t0']:7.2f}-{it['t1']:7.2f} {it['who'][:1]}")
    print({k: [round(x, 2) for x in v] for k, v in TL.beeps.items()})
    print({k: round(v, 2) for k, v in TL.marks.items()})
