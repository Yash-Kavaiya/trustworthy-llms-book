import re, glob
for f in glob.glob("/workspace/books/trustworthy-llms/transcripts/*.txt"):
    if f.endswith(".c.txt"): continue
    out=[]
    for l in open(f):
        m=re.match(r"(\[[^\]]+\]) (.*)", l)
        if not m: continue
        s=m.group(2)
        s=re.sub(r"\[(snorts|music|laughter|applause|__)\]","",s,flags=re.I)
        s=re.sub(r"\b([Uu]h+|[Uu]m+|[Uu]hm)\b,? ?","",s)
        s=re.sub(r",? you know,? "," ",s); s=re.sub(r",? right\?","",s); s=re.sub(r"\b(\w+) \1\b",r"\1",s)
        s=re.sub(r"\b(So|Okay|And),? (so|okay),? ",r"\1 ",s); s=re.sub(r"  +"," ",s)
        out.append(m.group(1).split("|")[1].rstrip("]")+" "+s.strip())
    open(f.replace(".txt",".c.txt"),"w").write("\n".join(out)+"\n")
