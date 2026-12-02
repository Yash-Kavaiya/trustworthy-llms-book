"""qa.py [pdf-name]: QA sweep over the assembled book (log, refs, timestamps, visuals, sparse pages)."""
import json, re, subprocess, sys
from pathlib import Path
B = Path("/workspace/books/trustworthy-llms"); name = sys.argv[1] if len(sys.argv) > 1 else "Trustworthy-LLMs-The-Complete-Course"
log = (B/f"book/{name}.log").read_text(errors="replace")
rep = {"errors": len(re.findall(r"^!", log, re.M)),
       "undefined_refs": sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", log))),
       "missing_files": re.findall(r"File `([^']+)' not found", log),
       "overfull": len(re.findall(r"^Overfull \\hbox", log, re.M)),
       "overfull_big": [float(x) for x in re.findall(r"^Overfull \\hbox \(([\d.]+)pt", log, re.M) if float(x) > 10]}
ch = json.loads((B/"chapters.json").read_text()); ts_bad, vl_bad, vis = [], [], {}
tot = dict(figures=0, tikz=0, tables=0, slides=0, infographics=0)
for k, c in sorted(ch.items(), key=lambda kv: int(kv[0])):
    t = (B/f"src/ch{int(k):02d}.tex").read_text()
    starts = {int(l.split()[0]) for l in (B/f"transcripts/{c['video_id']}.c.txt").read_text().splitlines() if l.strip()}
    secs = re.findall(r"^\\section\{((?:[^{}]|\{[^{}]*\})*)\}", t, re.M)
    if len(secs) != len(c["ts"]): ts_bad.append((k, "count", len(secs), len(c["ts"])))
    bad = [x for x in c["ts"] if x not in starts]
    if bad: ts_bad.append((k, "not-line-start", bad))
    if c["ts"] != sorted(c["ts"]): ts_bad.append((k, "unsorted"))
    for v in re.findall(r"\\vlink\{(\d+)\}", t):
        if int(v) > c["duration_s"]: vl_bad.append((k, v))
    for v, lab in re.findall(r"\\vlink\{(\d+)\}\{([\d:]+)\}", t):
        p = [int(x) for x in lab.split(":")]; s = p[0]*60+p[1] if len(p) == 2 else p[0]*3600+p[1]*60+p[2]
        if s != int(v): vl_bad.append((k, v, lab))
    v = dict(figures=t.count("\\begin{figure}"), tikz=t.count("\\begin{tikzpicture}"), tables=t.count("\\begin{table}"),
             slides=len(re.findall(r"FIGDIR/slide_", t)), infographics=len(re.findall(r"FIGDIR/info_", t)))
    vis[k] = v; [tot.__setitem__(a, tot[a]+v[a]) for a in v]
rep.update(ts_problems=ts_bad, vlink_problems=vl_bad, visuals_total=tot,
           chapters_without_infographic=[k for k, v in vis.items() if v["infographics"] != 1],
           chapters_without_tikz=[k for k, v in vis.items() if v["tikz"] == 0])
# sparse pages: fraction of page height with ink; skip pages followed by a chapter/part opener
pdf = B/f"{name}.pdf"
info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
npages = int(re.search(r"Pages:\s+(\d+)", info).group(1)); rep["pages"] = npages
txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.split("\f")
import tempfile, glob
from PIL import Image
d = tempfile.mkdtemp(); subprocess.run(["pdftoppm", "-r", "20", "-gray", str(pdf), f"{d}/p"], check=True)
sparse = []
files = sorted(glob.glob(f"{d}/p-*.pgm"))
for i, f in enumerate(files):
    im = Image.open(f); w, h = im.size; px = im.load()
    rows = [y for y in range(int(h*0.08), int(h*0.92)) if any(px[x, y] < 200 for x in range(int(w*0.1), int(w*0.9)))]
    if not rows: continue
    fill = (rows[-1] - h*0.08) / (h*0.84)
    nxt = txt[i+1] if i+1 < len(txt) else ""
    opener = bool(re.search(r"^\s*(Part [IVX]+|PART|\d+\s+\S)", nxt.strip()[:40])) or "In the lecture" in nxt[:3000] or i+1 >= len(files)
    if fill < 0.5 and not opener and i > 25: sparse.append((i+1, round(fill, 2)))
rep["sparse_pages"] = sparse
print(json.dumps(rep, indent=1)); (B/"logs/qa_report.json").write_text(json.dumps(dict(rep, visuals=vis), indent=1))
