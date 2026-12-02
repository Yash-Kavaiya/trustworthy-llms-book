"""slides.py <id> : classify frames/<id>/uniq as slide vs talking-head, write frames/<id>/slides.json + ssheet_NN.jpg (slides only)."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
B = Path("/workspace/books/trustworthy-llms")
def is_slide(im):
    a = np.asarray(im.convert("L").resize((192, 108)), dtype=float)[:96, :158]
    return (a > 225).mean() > 0.40
def run(vid):
    D = B/f"frames/{vid}"; fs = sorted((D/"uniq").glob("*.jpg"))
    sl = [f for f in fs if is_slide(Image.open(f))]
    (D/"slides.json").write_text(json.dumps([int(f.stem[2:]) for f in sl]))
    for f in D.glob("ssheet_*.jpg"): f.unlink()
    for s in range(0, len(sl), 12):
        sheet = Image.new("RGB", (3*520, 4*300), "white"); d = ImageDraw.Draw(sheet)
        for j, f in enumerate(sl[s:s+12]):
            im = Image.open(f).convert("RGB"); im = im.crop((0, 0, im.width, int(im.height*0.9))); im.thumbnail((516, 270))
            x0, y0 = (j % 3)*520, (j//3)*300
            sheet.paste(im, (x0+2, y0+2)); t = int(f.stem[2:])
            d.rectangle([x0+2, y0+272, x0+180, y0+296], fill="black"); d.text((x0+6, y0+277), f"{t}s  {t//60}:{t%60:02d}", fill="yellow")
        sheet.save(D/f"ssheet_{s//12+1:02d}.jpg", quality=75)
    print(vid, "uniq", len(fs), "slides", len(sl), "sheets", (len(sl)+11)//12)
for v in sys.argv[1:]: run(v)
