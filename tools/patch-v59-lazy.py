#!/usr/bin/env python3
"""v59: accounts in one glance (doctor) and a shorter expenses page and form (doctor + secretary). No calculation is changed."""
import pathlib, re, time
H = pathlib.Path(__file__).resolve().parent; T = H.parent / 'test'
CSS = (H / 'v59-lazy.html').read_text(encoding='utf-8'); JS = '<script id="v59js">\n' + (H / 'v59-lazy.js').read_text(encoding='utf-8') + '</script>\n'
BUILD = time.strftime('%Y%m%d%H%M%S', time.gmtime(time.time() + 3 * 3600))
def sub(s, a, b, f):
    assert s.count(a) == 1, (f, s.count(a), a[:90]); return s.replace(a, b)
for f in ['doctor-test', 'doctor-karma-test', 'secretary-test', 'secretary-karma-test', 'writer-test', 'writer-karma-test']:
    p = T / (f + '.html'); s = p.read_text(encoding='utf-8'); assert 'v59' not in s, f
    if not f.startswith('writer'):
        # a row: name + amount; a tap opens its details and buttons
        s = sub(s, "r.append(el('h4',x.category),el('strong',k(x.amount)));\n  r.append(el('p',", "const hd=btn('',()=>{openRow=openRow===x.id?'':x.id;draw()}),bd=el('div',undefined,'x-b');hd.type='button';hd.className='x-h';hd.setAttribute('aria-expanded',String(openRow===x.id));hd.replaceChildren(el('h4',x.category==='أخرى'&&x.note?x.note:x.category),el('em',x.void?'ملغي':recN(x)?'':'بدون وصل'),el('strong',k(x.amount)));r.append(hd);if(openRow!==x.id)return r;r.append(bd);\n  bd.append(el('p',", f)
        s = sub(s, "if(a.children.length)r.append(a);return r}", "if(a.children.length)bd.append(a);return r}", f)
        s = sub(s, " function row(x){const r=", " let openRow='',moreOpen=false;\n function row(x){const r=", f)
        # secretary's page
        s = sub(s, "card.append(el('p',[o?'دفعها الدكتور: '+k(o):'',miss?'بدون وصل: '+miss:''].filter(Boolean).join(' • '),'x-sub'),addB);", "if(o)card.append(el('p','دفعها الدكتور: '+k(o),'x-sub'));card.append(addB);", f)
        # doctor's page: total, button, list; the rest folded
        s = sub(s, "card.replaceChildren(nav,s,el('p','من الصندوق '+k(total(L)-dr)+' • من عندك '+k(dr),'x-sub'),addB);", "const fd=el('details',undefined,'x-fold');fd.open=moreOpen;fd.addEventListener('toggle',()=>moreOpen=fd.open);fd.append(el('summary','تفاصيل أكثر'),el('p','من الصندوق '+k(total(L)-dr)+' • من عندك '+k(dr),'x-sub'));\n  card.replaceChildren(nav,s,addB);", f)
        s = sub(s, "card.querySelector('.x-sub').after(ye);", "fd.append(ye);", f)
        s = sub(s, "if(E.length){card.append(el('h3','وين راحت'));", "if(E.length){fd.append(el('h3','وين راحت'));", f)
        s = sub(s, "el('b',k(n)),i);card.append(r)})}", "el('b',k(n)),i);fd.append(r)})}", f)
        s = sub(s, "fl.append(ex);card.append(fl);", "fl.append(ex);fd.append(fl);", f)
        s = sub(s, "h.append(el('span',dl(d)),el('span',k(total(V.filter(y=>y.day===d)))));card.append(h)}card.append(row(x))})}", "h.append(el('span',dl(d)));card.append(h)}card.append(row(x))});card.append(fd)}", f)
        # the form: amount, type, picture; the rest folded
        s = sub(s, "const lab=t=>d.append(el('span',t,'x-l'));", "const op=el('details',undefined,'x-fold'),os=el('summary',''),TOP=['ماء','جل السونار','ضيافة','تنظيف','قرطاسية'];op.append(os);const osum=()=>{os.textContent=(F.src==='doctor'?(DOC?'من عندي':'الدكتور دفعها'):'من صندوق العيادة')+(dt?(dt.value===day()?' • اليوم':' • '+dt.value):'')+' — تغيير'};let dt=null;\n  const lab=(t,w)=>(w||d).append(el('span',t,'x-l'));", f)
        s = sub(s, "note.placeholder=c==='أخرى'?'اكتب شنو المصروف (لازم)':'تفاصيل (اختياري)'});b.type='button';if(c===F.cat)b.className='on';chips.append(b)});d.append(chips);", "note.placeholder=c==='أخرى'?'اكتب شنو المصروف (لازم)':'تفاصيل (اختياري)';if(c==='أخرى'){op.open=true;note.focus()}});b.type='button';if(c===F.cat)b.className='on';if(!TOP.includes(c)&&c!==F.cat)b.hidden=true;chips.append(b)});const mo=btn('غيرها ▾',()=>{[...chips.children].forEach(y=>y.hidden=false);mo.remove()});mo.type='button';chips.append(mo);d.append(chips);", f)
        s = sub(s, "lab('منين اندفع؟');", "lab('منين اندفع؟',op);", f)
        s = sub(s, "y.classList.toggle('on',y===b))});b.type='button';if(v===F.src)b.className='on';src.append(b)});d.append(src);", "y.classList.toggle('on',y===b));osum()});b.type='button';if(v===F.src)b.className='on';src.append(b)});op.append(src);", f)
        s = sub(s, "let dt=null;if(DOC&&!x){lab('التاريخ');dt=el('input');", "if(DOC&&!x){lab('التاريخ',op);dt=el('input');dt.onchange=osum;", f)
        s = sub(s, "dt.setAttribute('aria-label','التاريخ');d.append(dt)}", "dt.setAttribute('aria-label','التاريخ');op.append(dt)}", f)
        s = sub(s, "lab('التفاصيل');const note=el('input');", "lab('التفاصيل',op);const note=el('input');", f)
        s = sub(s, "if(x)note.value=x.note||'';d.append(note);", "if(x)note.value=x.note||'';op.append(note);osum();if(x)op.open=true;", f)
        s = sub(s, "const er=el('p','','x-err');er.setAttribute('role','alert');d.append(er);", "d.append(op);const er=el('p','','x-err');er.setAttribute('role','alert');d.append(er);", f)
        if f.startswith('doctor'): s = sub(s, "window.__v58={truth,rebuild,fixes};", "window.__v58={truth,rebuild,fixes,year};", f)
        else: s = s.replace("window.__v58={truth,rebuild,fixes};", "window.__v58={truth,rebuild,fixes,year};")
        i = s.rfind('</body>'); s = s[:i] + CSS + (JS if f.startswith('doctor') else '') + s[i:]
    m = re.findall(r"BUILD='\d{14}'", s); assert len(m) == 1, f
    s = s.replace(m[0], "BUILD='" + BUILD + "'"); p.write_text(s, encoding='utf-8'); print('ok', f)
(T / 'version.txt').write_text(BUILD + '\n')
