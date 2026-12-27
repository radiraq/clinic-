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
        # «＋ شي جديد»: a kind typed by the clinic itself; kept in config/main.expenseKinds once an expense is saved under it
        s = sub(s, "TOP=DOC?[SAL,'ماء','جل السونار','ضيافة','قرطاسية']:['ماء','جل السونار','ضيافة','تنظيف','قرطاسية']", "TOP=DOC?[SAL,'ماء','جل السونار','ضيافة']:['ماء','جل السونار','ضيافة','تنظيف']", f)
        s = sub(s, "CATS.filter(c=>DOC||!SEC_HIDE.includes(c)).concat(x&&!CATS.includes(x.category)?[x.category]:[]).forEach(c=>{const b=btn(cn(c),", "const kinds=new Map(),addKind=(c,vis)=>{const b=btn(cn(c),", f)
        s = sub(s, "if(!TOP.includes(c)&&c!==F.cat)b.hidden=true;chips.append(b)});const mo=btn('غيرها ▾',()=>{[...chips.children].forEach(y=>y.hidden=false);mo.remove()});mo.type='button';chips.append(mo);d.append(chips);",
          "if(!vis&&!TOP.includes(c)&&c!==F.cat)b.hidden=true;kinds.set(normText(cn(c)),b);if(nk.parentNode===chips)chips.insertBefore(b,nk);else chips.append(b);return b};\n  const nk=btn('＋ شي جديد',async()=>{const f0=F,v=await askDialog('شنو اسم المصروف الجديد؟',{input:true,placeholder:'مثال: مولدة أهلية',ok:'إضافة'});if(!v||F!==f0||!d.open)return;const c=v.replace(/\\s+/g,' ').trim().slice(0,40),old=kinds.get(normText(c));if(!old&&!DOC&&SEC_HIDE.some(h=>normText(h)===normText(c)))return void(er.textContent='هذا النوع يسجله الدكتور من شاشته.');const b=old||addKind(c,true);b.hidden=false;b.click()});nk.type='button';nk.className='x-nk';\n  const mo=btn('غيرها ▾',()=>{[...chips.children].forEach(y=>y.hidden=false);mo.remove()});mo.type='button';\n  CATS.filter(c=>DOC||!SEC_HIDE.includes(c)).concat(x&&!CATS.includes(x.category)?[x.category]:[]).forEach(c=>addKind(c));chips.append(nk,mo);d.append(chips);\n  {const f0=F,put=()=>{if(F===f0)myKinds.forEach(c=>{if(!kinds.has(normText(c)))addKind(c,true)})};put();loadKinds().then(put)}", f)
        s = sub(s, " async function view(x){let d=$('xView');", " let myKinds=[];\n const cfgMain=()=>FB.doc(cloud.db,'clinics',CLINIC_ID,'config','main');\n async function loadKinds(){try{const q=await FB.getDoc(cfgMain()),L=q.exists()&&q.data().expenseKinds;if(Array.isArray(L))myKinds=L.filter(c=>typeof c==='string'&&c)}catch(e){console.warn('v61',e)}return myKinds}\n async function keepKind(c){if(CATS.includes(c)||c==='إنترنت وهاتف')return;await loadKinds();if(myKinds.some(y=>normText(y)===normText(c)))return;myKinds=myKinds.concat(c).slice(-40);await FB.setDoc(cfgMain(),{expenseKinds:myKinds},{merge:true})}\n async function view(x){let d=$('xView');", f)
        s = sub(s, "d.close();openG.add(G.cat);", "keepKind(G.cat).catch(e=>console.warn('v61',e));d.close();openG.add(G.cat);", f)
        s = sub(s, "/*v60 v61*/\n", "/*v60 v61*/\n.x-chips .x-nk{border-style:dashed;border-color:var(--brand);color:var(--brand)}\n", f)
    m = re.findall(r"BUILD='\d{14}'", s); assert len(m) == 1, f
    s = s.replace(m[0], "BUILD='" + BUILD + "'"); p.write_text(s, encoding='utf-8'); print('ok', f)
(T / 'version.txt').write_text(BUILD + '\n')
