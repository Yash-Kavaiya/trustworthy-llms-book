import sys, io, pikepdf
from pikepdf import PdfImage, Name
from PIL import Image
src, dst, cap, q = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
pdf = pikepdf.open(src); seen=set(); n=skip=0; before=after=0
for page in pdf.pages:
    for key, raw in page.images.items():
        og = raw.objgen
        if og in seen: continue
        seen.add(og)
        try:
            if raw.get("/ImageMask") or int(raw.get("/BitsPerComponent", 8)) != 8: skip+=1; continue
            im = PdfImage(raw).as_pil_image()
        except Exception: skip+=1; continue
        old = len(raw.read_raw_bytes())
        if im.mode not in ("RGB", "L"): im = im.convert("RGB")
        w, h = im.size
        if max(w, h) > cap:
            s = cap / max(w, h); im = im.resize((max(1, int(w*s)), max(1, int(h*s))), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True); data = buf.getvalue()
        if len(data) >= old and im.size == (w, h): skip+=1; continue
        raw.write(data, filter=Name.DCTDecode)
        raw.Width, raw.Height = im.size
        raw.ColorSpace = Name.DeviceGray if im.mode == "L" else Name.DeviceRGB
        raw.BitsPerComponent = 8
        for k in ("/DecodeParms", "/Decode"):
            if k in raw: del raw[k]
        if "/SMask" in raw:
            sm = raw.SMask
            try:
                m = PdfImage(sm).as_pil_image().convert("L").resize(im.size, Image.LANCZOS)
                sm.write(__import__("zlib").compress(m.tobytes()), filter=Name.FlateDecode)
                sm.Width, sm.Height = im.size
                if "/DecodeParms" in sm: del sm["/DecodeParms"]
            except Exception: pass
        n+=1; before+=old; after+=len(data)
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print(f"recompressed {n}, skipped {skip}, image bytes {before/1e6:.1f}MB -> {after/1e6:.1f}MB")
