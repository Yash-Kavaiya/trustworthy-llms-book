"""transcript.py : subs/<id>.en-orig.json3 -> transcripts/<id>.txt  ('[mm:ss|sec] text' lines, ~20 s groups)"""
import json, sys, re
from pathlib import Path
B = Path("/workspace/books/trustworthy-llms")
ids = [e["id"] for e in json.load(open(B/"meta/playlist.json"))["entries"]]
def fmt(t): return f"{t//3600}:{t%3600//60:02d}:{t%60:02d}" if t >= 3600 else f"{t//60}:{t%60:02d}"
for vid in ids:
    f = B/f"subs/{vid}.en-orig.json3"
    if not f.exists(): continue
    ev = json.load(open(f))["events"]
    words = []
    for e in ev:
        if "segs" not in e: continue
        t0 = e.get("tStartMs", 0)
        for s in e["segs"]:
            w = s.get("utf8", "").replace("\n", " ")
            if w.strip(): words.append((int((t0 + s.get("tOffsetMs", 0)) / 1000), w))
    lines, cur, start = [], [], None
    for t, w in words:
        if start is None: start = t
        if cur and not cur[-1].endswith(" ") and not w.startswith(" "): cur.append(" ")
        cur.append(w)
        if t - start >= 20 and w.endswith((" ", ".", "?")) or t - start >= 30:
            lines.append((start, "".join(cur).strip())); cur, start = [], None
    if cur: lines.append((start, "".join(cur).strip()))
    txt = "\n".join(f"[{fmt(t)}|{t}] {re.sub(r'  +', ' ', s)}" for t, s in lines)
    (B/f"transcripts/{vid}.txt").write_text(txt + "\n")
    print(vid, len(lines), "lines", len(txt.split()), "words")
