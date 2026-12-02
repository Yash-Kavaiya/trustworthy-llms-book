"""preview.py pdf first last out.png : contact sheet of pages (5 per row)"""
import sys, subprocess, glob, os
from PIL import Image
pdf, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
for f in glob.glob("/tmp/pvq-*.png"): os.remove(f)
subprocess.run(["pdftoppm", "-png", "-r", "40", "-f", str(a), "-l", str(b), pdf, "/tmp/pvq"], check=True)
fs = sorted(glob.glob("/tmp/pvq-*.png")); ims = [Image.open(f) for f in fs]; w, h = ims[0].size
cols = 6; rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (w*cols, h*rows), "white")
for i, im in enumerate(ims): S.paste(im, ((i % cols)*w, (i//cols)*h))
S.save(out); print(len(ims), "pages")
