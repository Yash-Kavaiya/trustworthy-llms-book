"""Scan pgfplots axes for tick pitfalls: labels without explicit ticks, bars without explicit ticks, missing explicit ticks, big numbers w/o scaled ticks=false."""
import re
from pathlib import Path
B=Path('/workspace/books/trustworthy-llms/src'); issues=[]; n=0
for f in sorted(B.glob('ch*.tex')):
    t=f.read_text()
    for m in re.finditer(r'\\begin\{(axis|semilogyaxis|semilogxaxis|loglogaxis)\}\[(.*?)\]\s*\n', t, re.S):
        n+=1; o=m.group(2); line=t[:m.start()].count('\n')+1; body=t[m.end():t.find('\\end{'+m.group(1)+'}',m.end())]
        has=lambda k: re.search(r'(^|[,\s\[])'+k+r'\s*=',o) is not None
        for ax in 'xy':
            if has(ax+'ticklabels') and not (has(ax+'tick') or 'symbolic '+ax+' coords' in o): issues.append((f.name,line,ax+'ticklabels without '+ax+'tick'))
            if not (has(ax+'tick') or 'symbolic '+ax+' coords' in o or ax+'tick=data' in o.replace(' ','') or 'hide '+ax+' axis' in o or 'axis lines=none' in o):
                issues.append((f.name,line,'no explicit '+ax+'tick'))
        if ('ybar' in o or 'xbar' in o) and 'symbolic' not in o and not (has('xtick') and has('ytick')): issues.append((f.name,line,'bar plot without explicit ticks'))
        nums=[float(x) for x in re.findall(r'[-\d.]+(?=[,)\s])', ' '.join(re.findall(r'coordinates\s*\{([^}]*)\}',body))) if re.fullmatch(r'-?\d+(\.\d+)?',x)]
        if nums and max(abs(x) for x in nums)>=10000 and 'scaled' not in o: issues.append((f.name,line,'large values without scaled ticks=false'))
print(n,'axes scanned'); [print(i) for i in issues]
