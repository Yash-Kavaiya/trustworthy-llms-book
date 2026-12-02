"""frames.py [ids...] : per video, download 1080p/720p video-only, sample 1 frame / 5 s, keep the last frame of each
stable slide run (>=15 s), write frames/<id>/uniq/s_<sec>.jpg + contact sheets frames/<id>/sheet_NN.jpg; delete video+raw."""
import sys, json, subprocess, shutil, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
B = Path("/workspace/books/trustworthy-llms")
ids = sys.argv[1:] or [e["id"] for e in json.load(open(B/"meta/playlist.json"))["entries"]]
STEP = 5
def h(im):
    return np.asarray(im.convert("L").resize((48, 27)), dtype=float)
for vid in ids:
    D = B/f"frames/{vid}"; U = D/"uniq"
    if (D/"done").exists(): continue
    mp4 = B/f"media/{vid}.mp4"
    for k in range(6):
        if mp4.exists(): break
        r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "299/298/136/22/best[height<=1080]", "-o", str(mp4), f"https://youtu.be/{vid}"], capture_output=True, text=True)
        if mp4.exists(): break
        print(vid, "download retry", k, r.stderr[-200:], flush=True); time.sleep(60 * (k + 1))
    if not mp4.exists(): print(vid, "FAILED download"); continue
    R = D/"raw"; R.mkdir(parents=True, exist_ok=True); U.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-skip_frame", "nokey", "-i", str(mp4), "-vf", f"fps=1/{STEP}", "-q:v", "3", str(R/"t_%05d.jpg")], check=True)
    files = sorted(R.glob("*.jpg"))
    runs, cur = [], [0]
    prev = h(Image.open(files[0]))
    for i in range(1, len(files)):
        x = h(Image.open(files[i]))
        if np.abs(x - prev).mean() > 3.5: runs.append(cur); cur = [i]
        else: cur.append(i)
        prev = x
    runs.append(cur)
    kept = []
    for r in runs:
        if len(r) * STEP < 15: continue
        i = r[-1]; t = i * STEP
        # skip near-duplicates of an earlier kept slide
        x = h(Image.open(files[i]))
        if kept and min(np.abs(x - k2).mean() for _, k2 in kept[-8:]) < 2.5: continue
        shutil.copy(files[i], U/f"s_{t:05d}.jpg"); kept.append((t, x))
    # contact sheets 4x4
    th = sorted(U.glob("*.jpg"))
    for s in range(0, len(th), 16):
        sheet = Image.new("RGB", (4*400, 4*250), "white"); d = ImageDraw.Draw(sheet)
        for j, f in enumerate(th[s:s+16]):
            im = Image.open(f).convert("RGB"); im.thumbnail((396, 224))
            x0, y0 = (j % 4)*400, (j//4)*250
            sheet.paste(im, (x0+2, y0+2)); t = int(f.stem[2:])
            d.rectangle([x0+2, y0+226, x0+200, y0+248], fill="black"); d.text((x0+6, y0+230), f"{f.stem}  {t//60}:{t%60:02d}", fill="yellow")
        sheet.save(D/f"sheet_{s//16+1:02d}.jpg", quality=80)
    shutil.rmtree(R); mp4.unlink()
    (D/"done").write_text(str(len(th)))
    print(vid, "frames", len(files), "runs", len(runs), "kept", len(th), flush=True)
print("FRAMES_DONE")
