#!/usr/bin/env python3
"""v61: the name of an «أخرى» expense shows on the folded box and in its details; internet and phone are two kinds."""
import pathlib, re, time
T = pathlib.Path(__file__).resolve().parent.parent / 'test'
BUILD = time.strftime('%Y%m%d%H%M%S', time.gmtime(time.time() + 3 * 3600))
def sub(s, a, b, f):
    assert s.count(a) == 1, (f, s.count(a), a[:90]); return s.replace(a, b)
for f in ['doctor-test', 'doctor-karma-test', 'secretary-test', 'secretary-karma-test', 'writer-test', 'writer-karma-test']:
    p = T / (f + '.html'); s = p.read_text(encoding='utf-8')
    if not f.startswith('writer'):
        s = sub(s, "'كهرباء ومولدة','إنترنت وهاتف','إيجار'", "'كهرباء ومولدة','إنترنت','هاتف','إيجار'", f)
        s = sub(s, "[SAL,'إيجار','إنترنت وهاتف']", "[SAL,'إيجار','إنترنت','هاتف','إنترنت وهاتف']", f)
        s = sub(s, "el('h4',ing?(x.note?x.note+' — ':'')+dl(x.day)", "el('h4',ing?(x.note?x.note+' — ':x.category==='أخرى'?'بدون اسم — ':'')+dl(x.day)", f)
        s = sub(s, "bd.append(el('p',[ing?'':x.note,", "if(x.note||x.category==='أخرى')bd.append(el('p',(x.category===SAL?'الموظف: ':x.category==='أخرى'?'المصروف: ':'التفاصيل: ')+(x.note||'ما مكتوب — اضغط تعديل واكتب شنو هو'),'x-nt'));bd.append(el('p',[", f)
        s = sub(s, "h.append(el('span',cn(c)),el('i',", "const ti=el('span',cn(c));if(c==='أخرى'){const nm=[...new Set(I.filter(alive).map(x=>x.note).filter(Boolean))];if(nm.length)ti.append(el('small',nm.join('، ')))}h.append(ti,el('i',", f)
        s = sub(s, "<style id=\"v60css\">/*v60*/", "<style id=\"v60css\">/*v60 v61*/\n.g-box>summary small{display:block;font-size:14px;font-weight:400;color:var(--muted);line-height:1.6;overflow-wrap:anywhere}.g-box>summary i,.g-box>summary b{white-space:nowrap}.x-b p.x-nt{color:var(--ink);font-size:16px;overflow-wrap:anywhere}", f)
    m = re.findall(r"BUILD='\d{14}'", s); assert len(m) == 1, f
    s = s.replace(m[0], "BUILD='" + BUILD + "'"); p.write_text(s, encoding='utf-8'); print('ok', f)
(T / 'version.txt').write_text(BUILD + '\n')
