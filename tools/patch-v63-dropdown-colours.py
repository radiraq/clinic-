"""v63: dropdown lists were white text on a white list, because the box has a see-through background.
Give the list items their own solid colours, taken from the screen's theme."""
import pathlib,sys,datetime
T=pathlib.Path(__file__).resolve().parent.parent/'test'
CSS='<style id="v63css">select option,select optgroup{background-color:var(--paper);color:var(--ink)}</style>\n'
import re
V=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).strftime('%Y%m%d%H%M%S')
for r in('doctor','secretary','writer'):
    for k in('','-karma'):
        f=T/f'{r}{k}-test.html';b=f.read_bytes().decode('utf-8')
        assert 'v63css' not in b and b.count('</head>')==1,f
        b,n=re.subn(r"var BUILD='\d*';",f"var BUILD='{V}';",b);assert n==1,f
        f.write_bytes(b.replace('</head>',CSS+'</head>').encode('utf-8'))
(T/'version.txt').write_text(V+'\n')
