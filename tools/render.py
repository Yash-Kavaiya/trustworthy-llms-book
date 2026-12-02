"""render.py N : src/chNN.tex -> book/chapters/NN_slug/chapter.tex (+figures/ from src/figNN/)
src markers: %%VIDEOBOX%% (lecture box from chapters.json ts + \\section titles); FIGDIR -> chapter figure dir."""
import sys, re, json, shutil
from pathlib import Path
B = Path("/workspace/books/trustworthy-llms")
def fmt(t): return f"{t//3600}:{t%3600//60:02d}:{t%60:02d}" if t >= 3600 else f"{t//60}:{t%60:02d}"
def render(n):
    meta = json.loads((B/"chapters.json").read_text())[str(n)]
    txt = (B/f"src/ch{n:02d}.tex").read_text()
    slug = meta["slug"]; vid = meta["video_id"]; dur = meta["duration_s"]
    d = B/"book/chapters"/f"{n:02d}_{slug}"; fd = d/"figures"; fd.mkdir(parents=True, exist_ok=True)
    sf = B/f"src/fig{n:02d}"
    if sf.exists():
        for f in sf.iterdir(): shutil.copy(f, fd/f.name)
    secs = re.findall(r"^\\section\{((?:[^{}]|\{[^{}]*\})*)\}", txt, re.M)
    ts = meta.get("ts", [])
    if len(ts) != len(secs): raise SystemExit(f"ch{n}: {len(secs)} sections but {len(ts)} timestamps")
    if ts != sorted(ts) or (ts and ts[-1] >= dur): raise SystemExit(f"ch{n}: timestamps not ascending / beyond duration")
    rows = "\n".join(f"\\href{{https://youtu.be/{vid}?t={t}}}{{\\texttt{{{fmt(t)}}}}} & {i+1}.\\ {ttl}\\\\" for i, (t, ttl) in enumerate(zip(ts, secs)))
    yt = meta["yt_title"].replace("#", "\\#").replace("&", "\\&").replace("|", "---")
    vb = ("\\begin{videobox}{" + yt + "}\nSource lecture: \\href{https://youtu.be/" + vid + "}{\\texttt{youtu.be/" + vid.replace("_", "\\_") + "}} (" + fmt(dur) +
          "). Each time opens the lecture where the section's material begins.\\par\\smallskip\n\\begin{tabularx}{\\linewidth}{@{}p{1.5cm}L@{}}\n" + rows + "\n\\end{tabularx}\n\\end{videobox}")
    txt = txt.replace("%%VIDEOBOX%%", vb).replace("FIGDIR", f"chapters/{d.name}/figures")
    txt = "\\renewcommand{\\BFvid}{" + vid + "}\n" + txt
    missing = [m for m in re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", txt) if not (B/"book"/m).exists()]
    if missing: raise SystemExit(f"ch{n}: missing figures {missing}")
    (d/"chapter.tex").write_text(txt)
    print(f"ch{n}: sections={len(secs)} figs={txt.count('begin{figure}')} tikz={txt.count('begin{tikzpicture}')} tables={txt.count('begin{table}')} words~{len(txt.split())}")
if __name__ == "__main__":
    for a in sys.argv[1:]: render(int(a))
