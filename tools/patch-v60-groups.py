#!/usr/bin/env python3
"""v60: doctor's expenses month = one folding box per kind (salaries first). No calculation is changed."""
import pathlib, re, time
T = pathlib.Path(__file__).resolve().parent.parent / 'test'
BUILD = time.strftime('%Y%m%d%H%M%S', time.gmtime(time.time() + 3 * 3600))
CSS = """<style id="v60css">/*v60*/
.g-box{border:1px solid var(--line);border-radius:14px;margin:0 0 10px;overflow:hidden}
.g-box>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;min-height:62px;padding:8px 14px;font-size:18px}
.g-box>summary::-webkit-details-marker{display:none}
.g-box>summary span{flex:1;font-weight:600}.g-box>summary i{font-style:normal;font-size:14px;color:var(--muted)}
.g-box>summary b{font-size:20px;font-variant-numeric:tabular-nums}
.g-box>summary::after{content:'▾';color:var(--muted);font-size:16px;transition:transform .15s}.g-box[open]>summary::after{transform:rotate(180deg)}
.g-box[open]>summary{background:var(--soft)}.g-box .x-row{padding:0 14px}.g-box .x-h h4{font-size:16px;font-weight:500;line-height:1.5}.g-box .x-h strong{font-size:17px}
body[data-page=expenses] .overview-bar{display:none}
.x-warn{width:100%;color:#e0a43a;font-size:15px;margin:0 0 12px}button.x-warn{min-height:46px;border-radius:12px}
.x-act{gap:6px}.x-act button{padding:6px 10px}
#xDlg{padding-bottom:0}#xDlg .x-l{margin:10px 0 5px}#xDlg .x-err{margin:6px 0 0}
#xDlg .x-end{position:sticky;bottom:0;margin:6px -18px 0;padding:10px 18px calc(12px + env(safe-area-inset-bottom));background:var(--paper);border-top:1px solid var(--line)}
</style>
"""
def sub(s, a, b, f):
    assert s.count(a) == 1, (f, s.count(a), a[:90]); return s.replace(a, b)
for f in ['doctor-test', 'doctor-karma-test', 'secretary-test', 'secretary-karma-test', 'writer-test', 'writer-karma-test']:
    p = T / (f + '.html'); s = p.read_text(encoding='utf-8'); assert 'v60' not in s, f
    if not f.startswith('writer'):
        s = sub(s, " function row(x){const r=", " const SAL='رواتب سكرتارية',cn=c=>c===SAL?'رواتب الموظفين':c,openG=new Set();\n function row(x,ing){const r=", f)
        s = sub(s, "el('h4',x.category==='أخرى'&&x.note?x.note:x.category)", "el('h4',ing?(x.note?x.note+' — ':'')+dl(x.day):x.category==='أخرى'&&x.note?x.note:cn(x.category))", f)
        # month list: one folding box per kind
        a = s.index("V.forEach(x=>{if(x.day!==d){d=x.day;"); b = s.index("card.append(fd)}", a)
        s = s[:a] + "const G=new Map();V.forEach(x=>{if(!G.has(x.category))G.set(x.category,[]);G.get(x.category).push(x)});\n  [...G].sort((p,q)=>(q[0]===SAL)-(p[0]===SAL)||(p[0]==='أخرى')-(q[0]==='أخرى')||total(q[1])-total(p[1])).forEach(([c,I])=>{const g=el('details',undefined,'g-box'),h=el('summary'),n=I.filter(alive).length;g.open=openG.has(c);g.addEventListener('toggle',()=>{g.open?openG.add(c):openG.delete(c)});h.append(el('span',cn(c)),el('i',n>1?'×'+n:''),el('b',k(total(I))));g.append(h,...I.map(x=>row(x,true)));card.append(g)});" + s[b:]
        # the bars repeated the same totals
        a = s.index("const by={};L.filter(alive)"); b = s.index("const fl=el('div',undefined,'x-fil')", a); s = s[:a] + s[b:]
        # form: salaries at hand for the doctor, and the employee's name is asked for
        s = sub(s, "TOP=['ماء','جل السونار','ضيافة','تنظيف','قرطاسية']", "TOP=DOC?[SAL,'ماء','جل السونار','ضيافة','قرطاسية']:['ماء','جل السونار','ضيافة','تنظيف','قرطاسية']", f)
        s = sub(s, "const b=btn(c,()=>{F.cat=c;", "const b=btn(cn(c),()=>{F.cat=c;", f)
        s = sub(s, "note.placeholder=c==='أخرى'?'اكتب شنو المصروف (لازم)':'تفاصيل (اختياري)';if(c==='أخرى'){", "note.placeholder=c==='أخرى'?'اكتب شنو المصروف (لازم)':c===SAL?'اسم الموظف':'تفاصيل (اختياري)';if(c==='أخرى'||c===SAL){", f)
        # ---- fixes from the independent review ----
        # an old copy on another screen can never bring back a cancelled expense
        s = sub(s, "async function patch(x0,fn,log){const cur=(S.expenses||[]).find(y=>y.id===x0.id)||(mon.items||[]).find(y=>y.id===x0.id)||x0,x=", "async function patch(x0,fn,log){let cur=(S.expenses||[]).find(y=>y.id===x0.id);if(!cur){if(!navigator.onLine)throw Error('مصروف يوم سابق يحتاج إنترنت');const q=await FB.getDoc(ref('expenses',x0.id));cur=q.exists()?q.data():x0}\n  if(cur.void){mon.key='';draw();throw Error('هذا المصروف ملغي من شاشة ثانية')}const x=", f)
        # older day: expense and its money movement are saved together or not at all
        s = sub(s, "await FB.setDoc(ref('expenses',x.id),x);await FB.setDoc(ref('ledger',x.id),ledgerOf(x));", "const wb=FB.writeBatch(cloud.db);wb.set(ref('expenses',x.id),x);wb.set(ref('ledger',x.id),ledgerOf(x));await wb.commit();", f)
        s = sub(s, "src:x?(x.src||'box'):(DOC?'doctor':'box'),pend:[]};", "src:x?(x.src||'box'):(DOC?'doctor':'box'),pend:[],id:uid()};", f)
        s = sub(s, "saved={id:uid(),at:stamp(),day:dd", "saved={id:G.id,at:stamp(),day:dd", f)
        # same salary / rent twice in a month
        s = sub(s, "if(!x&&!dup&&dd===day()&&S.expenses.some(y=>mine(y)&&alive(y)&&y.category===F.cat&&y.amount===n*1000)){dup=true;ok.textContent='✓ إي، مصروف ثاني';return void(er.textContent='نفس المصروف ونفس المبلغ مسجل اليوم. إذا هو مصروف ثاني، اضغط الزر مرة ثانية.')}",
          "if(F.cat===SAL&&!nt)return void(er.textContent='اكتب اسم الموظف.');\n   if(!x&&!dup){const mo1=[SAL,'إيجار','إنترنت وهاتف'].includes(F.cat),f0=F;let pool=S.expenses.map(y=>y.day?y:Object.assign({},y,{day:day()}));if(DOC&&(mo1||dd!==day())){busy=true;ok.disabled=true;try{const [a,b]=monthBounds(dd.slice(0,7));pool=pool.concat((await wait(range('expenses',a,b))||{items:[]}).items.filter(y=>y.day!==day()))}catch(e){console.warn('v60',e)}finally{busy=false;ok.disabled=false}if(F!==f0||!d.open)return}\n    const same=pool.find(y=>mine(y)&&alive(y)&&y.category===F.cat&&(mo1?y.day.slice(0,7)===dd.slice(0,7)&&(F.cat!==SAL||normText(y.note)===normText(nt)):y.day===dd&&y.amount===n*1000));\n    if(same){dup=true;ok.textContent='✓ إي، مصروف ثاني';return void(er.textContent='مسجل قبل: '+cn(F.cat)+(same.note?' ('+same.note+')':'')+' '+k(same.amount)+' يوم '+dl(same.day)+'. إذا هذا ثاني، اضغط الزر مرة ثانية.')}}", f)
        # changing the amount, name, kind or date asks the duplicate question afresh
        s = sub(s, "ok.type='button';ok.className='primary';const no=btn('تراجع',", "const again=()=>{if(dup){dup=false;ok.textContent='✓ حفظ'}er.textContent=''};d.oninput=again;chips.addEventListener('click',again);ok.type='button';ok.className='primary';const no=btn('تراجع',", f)
        # after saving: say which day, show that month, open its box; warn if that day's box was already closed
        s = sub(s, "d.close();toast('✓ انحفظ المصروف');if(dd!==day())mon.key='';draw();", "d.close();openG.add(G.cat);if(DOC&&mon.m!==dd.slice(0,7)){mon.m=dd.slice(0,7);mon.items=null;mon.key=''}if(dd!==day())mon.key='';toast('✓ انحفظ — '+dl(dd));draw();\n    if(G.src==='box'){(dd===day()?Promise.resolve({items:S.closes||[]}):range('closes',dd,dd)).then(r=>{if(r.items.some(mine))toast('⚠ صندوق '+dl(dd)+' چان مغلوق قبل هذا المصروف؛ عيدوا غلقه')}).catch(()=>{})}", f)
        # always-visible source; name right under the kind; only the date (and optional details) folded
        s = sub(s, "os.textContent=(F.src==='doctor'?(DOC?'من عندي':'الدكتور دفعها'):'من صندوق العيادة')+(dt?(dt.value===day()?' • اليوم':' • '+dt.value):'')+' — تغيير'}", "os.textContent=dt?(dt.value===day()?'اليوم':dl(dt.value||day()))+' — تغيير التاريخ':'تفاصيل (اختياري)'}", f)
        s = sub(s, "lab('منين اندفع؟',op);const src=", "const nw=el('div');d.append(nw);lab('منين اندفع؟');const src=", f)
        s = sub(s, "'من صندوق العيادة'],['doctor',DOC?'من عندي (مو من الصندوق)':'الدكتور دفعها']", "'من الصندوق'],['doctor',DOC?'من عندي':'الدكتور دفعها']", f)
        s = sub(s, "src.append(b)});op.append(src);", "src.append(b)});d.append(src);", f)
        s = sub(s, "lab('التفاصيل',op);const note=el('input');", "const note=el('input'),nl=el('span','','x-l'),place=()=>{const must=F.cat===SAL||F.cat==='أخرى';nl.textContent=F.cat===SAL?'اسم الموظف':F.cat==='أخرى'?'شنو المصروف؟':'التفاصيل';(must||x?nw:op).append(nl,note)};", f)
        s = sub(s, "op.append(note);osum();if(x)op.open=true;", "place();osum();if(!dt&&x)op.hidden=true;", f)
        s = sub(s, "if(c==='أخرى'||c===SAL){op.open=true;note.focus()}", "place();if(c==='أخرى'||c===SAL)note.focus()", f)
        s = sub(s, "if(x)amt.value=x.amount/1000;d.append(amt);", "if(x)amt.value=x.amount/1000;amt.onfocus=()=>setTimeout(()=>amt.select(),0);d.append(amt);", f)
        s = sub(s, "askDialog('ليش ينلغي مصروف '+x.category+' ('+k(x.amount)+')؟',{input:true,", "askDialog('ليش ينلغي مصروف '+cn(x.category)+' ('+k(x.amount)+')؟',{input:true,value:'غلط بالتسجيل',", f)
        # month change at midnight, offline and filtered totals say so
        s = sub(s, "const mon={key:'',", "const mon={d:day(),live:true,key:'',", f)
        s = sub(s, "function draw(){if(page!=='expenses')return;", "window.addEventListener('online',()=>{mon.key='';draw()});\n function draw(){if(mon.d!==day()){if(mon.m===mon.d.slice(0,7))mon.m=day().slice(0,7);mon.d=day();mon.key=''}if(page!=='expenses')return;", f)
        s = sub(s, "mon.items=r.items.filter(mine);mon.key=want}", "mon.items=r.items.filter(mine);mon.live=r.live;mon.key=want}", f)
        s = sub(s, "const V=(mon.fil==='miss'?miss:", "if(!mon.live)card.append(el('p','⚠ ماكو إنترنت — المجموع ممكن ناقص','x-warn'));\n  if(mon.fil!=='all'){const z=btn((mon.fil==='miss'?'تشوف بس اللي بدون وصل':'تشوف بس اللي ما مدقق')+' — رجّع الكل',()=>{mon.fil='all';draw()});z.type='button';z.className='x-warn';card.append(z)}\n  const V=(mon.fil==='miss'?miss:", f)
        s = sub(s, "x.category,x.amount/1000,x.src===", "cn(x.category),x.void?0:x.amount/1000,x.src===", f)
        s = sub(s, "n>1?'×'+n:''", "n===2?'دفعتين':n>2?n+(n<11?' دفعات':' دفعة'):''", f)
        s = sub(s, "bd.append(el('p',[x.note,", "bd.append(el('p',[ing?'':x.note,", f)
        s = sub(s, "x.by+' '+time(x.at)", "'سجلها '+x.by+' '+time(x.at)", f)
        i = s.rfind('</body>'); s = s[:i] + CSS + s[i:]
    m = re.findall(r"BUILD='\d{14}'", s); assert len(m) == 1, f
    s = s.replace(m[0], "BUILD='" + BUILD + "'") + ('' if 'v60' in s else '<!--v60-->'); p.write_text(s, encoding='utf-8'); print('ok', f)
(T / 'version.txt').write_text(BUILD + '\n')
