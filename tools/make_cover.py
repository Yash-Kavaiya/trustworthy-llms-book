from PIL import Image, ImageDraw, ImageFont
import os
os.chdir("/workspace/books/trustworthy-llms")
W,H=1700,2210; navy=(14,22,44); teal=(64,200,200); amber=(245,180,80)
c=Image.new("RGB",(W,H),navy); d=ImageDraw.Draw(c)
art=Image.open("cover_art.jpg").convert("RGB").resize((1240,1240),Image.LANCZOS)
c.paste(art,(230,790))
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def ctr(t,y,f,col):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=col)
d.rectangle([150,150,W-150,158],fill=teal)
ctr("TRUSTWORTHY LLMs",215,ImageFont.truetype(B,132),(255,255,255))
ctr("THE COMPLETE COURSE",380,ImageFont.truetype(B,84),teal)
ctr("Privacy, security, fairness, watermarking, uncertainty,",530,ImageFont.truetype(R,48),amber)
ctr("hallucination and interpretability of large language models",600,ImageFont.truetype(R,46),(200,215,235))
d.rectangle([150,720,W-150,728],fill=teal)
ctr("YASH KAVAIYA",2085,ImageFont.truetype(B,90),(255,255,255))
c.save("cover.png"); print("ok")
