#!/usr/bin/env python3
"""v66: old reports next to the patient (see old-reports.js). Needs tests/rules-old-reports.txt live first."""
import pathlib,re,time
H=pathlib.Path(__file__).resolve().parent;T=H.parent/'test';JS=(H/'old-reports.js').read_text(encoding='utf-8')
V=time.strftime('%Y%m%d%H%M%S',time.gmtime(time.time()+10800))
for r in('doctor','secretary','writer'):
    for k in('','-karma'):
        p=T/f'{r}{k}-test.html';s=p.read_bytes().decode('utf-8');s=re.sub(r'<script id="v66js">.*?</script>\n','',s,flags=re.S)
        i=s.rindex('</body>');s=s[:i]+'<script id="v66js">\n'+JS+'</script>\n'+s[i:]
        s,n=re.subn(r"BUILD='\d{14}'","BUILD='"+V+"'",s);assert n==1,(p,n);p.write_bytes(s.encode('utf-8'))
(T/'version.txt').write_text(V+'\n')
