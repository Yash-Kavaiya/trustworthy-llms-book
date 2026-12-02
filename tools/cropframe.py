"""cropframe.py <ch> <vid> <sec> [name] : clean slide figure -> src/figNN/<name>.jpg
Drops the logo footer bar and paints out the lecturer webcam inset (bottom-right)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
B = Path("/workspace/books/trustworthy-llms")
ch, vid, sec = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); name = sys.argv[4] if len(sys.argv) > 4 else f"slide_{sec}"
im = Image.open(B/f"frames/{vid}/uniq/s_{sec:05d}.jpg").convert("RGB"); W, H = im.size
d = ImageDraw.Draw(im); cx, cy, r = 0.911*W, 0.858*H, 0.088*W
d.ellipse([cx-r, cy-r, cx+r, cy+r], fill="white")
im = im.crop((0, 0, W, int(0.885*H)))
out = B/f"src/fig{ch:02d}"; out.mkdir(parents=True, exist_ok=True)
im.save(out/f"{name}.jpg", quality=88); print(out/f"{name}.jpg")
