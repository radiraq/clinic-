"""v50 — registration screen fixes (Dec 7 2026).

1) More than two exams for the same patient: after the second exam, «＋ فحص آخر»
   adds as many extra exams as needed (each with ✕). Price adds up by itself.
   The edit dialog (✎) also keeps and edits the 3rd+ exams.
2) Price list gets «⏳ بعد ما دفع» (red) before «مجاني»: the patient takes a normal
   turn but nothing is collected; the amount goes into the cash box only when
   someone presses «💵 قبض». Uses the same path as an arrived WhatsApp booking
   (wa:true + arrivedAt), so no screen auto-collects it — old versions included.
   Every patient who has not paid shows his name in red on all screens.
3) Phone booking («📞 حجز تلفون — ما دفع») gets a day picker: today up to 6 days
   ahead (one week). A booking for a later day is written straight to that day
   on the server; it appears in that day's bookings box and in «حجوزات الأسبوع».
usage: python3 tools/patch-v50-registration.py file.html [...]
"""
import sys

HEAD = r"""<script id="v50head">
function allExamList(){const g=id=>document.getElementById(id);const L=[g('exam').value];if(g('twoExams')&&g('twoExams').checked){L.push(g('exam2').value);document.querySelectorAll('#examXBox select.exam-x').forEach(s=>L.push(s.value))}return L.filter(v=>v&&v!=='__newexam__')}
function allExams(){return allExamList().join(' + ')}
</script>
"""

REPL = [
    # registration: exam text = all chosen exams
    ("exam=$('exam').value+($('twoExams').checked?' + '+$('exam2').value:'')",
     "exam=allExams()"),
    # suggested price = sum of all chosen exams
    ("function suggestedPrice(){return examPrice($('exam').value)+($('twoExams').checked?examPrice($('exam2').value):0)}",
     "function suggestedPrice(){return allExamList().reduce((n,x)=>n+examPrice(x),0)}"),
    # previous-visit check looks at all exams
    ("const ex=$('exam').value+($('twoExams')&&$('twoExams').checked?' + '+$('exam2').value:'');",
     "const ex=allExams();"),
    # week view: a 'pay later' patient is not a booking
    ("filter(p=>p&&p.wa&&p.status!=='ملغي')",
     "filter(p=>p&&p.wa&&!p.later&&p.status!=='ملغي')"),
    # «بعد ما دفع» before «مجاني»
    ('<option value="0">مجاني</option>',
     '<option value="later" style="color:#ff4d4f;font-weight:800">⏳ بعد ما دفع</option><option value="0">مجاني</option>'),
    # edit dialog: 3rd+ exams
    ("const ex1=field('🩺 الفحص',sel(parts[0])),ex2=field('＋ فحص ثاني (اختياري)',sel(parts[1]||'',true));",
     "const ex1=field('🩺 الفحص',sel(parts[0])),ex2=field('＋ فحص ثاني (اختياري)',sel(parts[1]||'',true));"
     "const exX=[],xBox=el('div');d.append(xBox);const addX=v=>{const s=sel(v||'',true);s.style.flex='1';s.onchange=()=>autoPrice();const r=el('div');r.style.cssText='display:flex;gap:6px;margin-top:6px';const rm=btn('✕',()=>{r.remove();exX.splice(exX.indexOf(s),1);autoPrice()});rm.type='button';r.append(s,rm);xBox.append(r);exX.push(s)};parts.slice(2).forEach(v=>addX(v));{const ab=btn('＋ فحص آخر',()=>addX(''));ab.type='button';ab.style.cssText='margin-top:6px;font-size:12px;padding:6px 10px';d.append(ab)}"),
    ("price.value=K(priceOf(ex1.value,a)+(ex2.value&&ex2.value!==ex1.value?priceOf(ex2.value,a):0));",
     "price.value=K(priceOf(ex1.value,a)+(ex2.value&&ex2.value!==ex1.value?priceOf(ex2.value,a):0)+exX.reduce((n,s)=>n+(s.value?priceOf(s.value,a):0),0));"),
    ("const exam=ex1.value+(ex2.value&&ex2.value!==ex1.value?' + '+ex2.value:'');",
     "const exam=[ex1.value,ex2.value,...exX.map(s=>s.value)].filter((v,i,A)=>v&&A.indexOf(v)===i).join(' + ');"),
]

JS = r"""<style id="v50css">
#pricePreset.later{color:#ff4d4f!important;border-color:#ff4d4f!important;font-weight:800}
#priceHint.later{color:#ff6b6b!important;font-weight:700}
.exam-x-row{display:flex;gap:6px;margin-top:8px;align-items:center}
.exam-x-row select{flex:1;width:100%}
.exam-x-row button{padding:6px 12px;flex:0 0 auto}
#addExamX{display:block;margin-top:8px;padding:6px 10px;font-size:12px;border-radius:8px;background:transparent!important;color:inherit!important;border:1px dashed var(--line)!important;font-weight:500}
#addExamX.hidden,#telDay.hidden{display:none!important}
#rows tr.unpaid-name>td:nth-child(2) b,#rows tr.unpaid-name>td:nth-child(2) strong,#rows tr.unpaid-name>td.m-name b,#rows tr.unpaid-name>td.m-name strong{color:#ff4d4f!important}
#rows .wa-tag.pl-tag{background:#e5484d22!important;color:#ff6b6b!important}
#telDay{width:100%;margin:6px 0;font-weight:700}
</style>
<script id="v50js">
(function(){
 const form=$('patientForm');if(!form)return;
 // ---------- 1) any number of exams ----------
 const two=$('twoExams'),ex2=$('exam2'),tgl=$('toggleSecondExam');
 if(two&&ex2&&tgl){
  const box=el('div');box.id='examXBox';ex2.after(box);
  const addB=el('button','＋ فحص آخر للمريض نفسه');addB.type='button';addB.id='addExamX';box.after(addB);
  const changed=()=>ex2.dispatchEvent(new Event('change'));
  const opts=()=>[...$('exam').options].filter(o=>o.value&&o.value!=='__newexam__').map(o=>{const n=el('option',o.textContent);n.value=o.value;return n});
  addB.onclick=()=>{const r=el('div',undefined,'exam-x-row');const s=el('select');s.className='exam-x';s.setAttribute('aria-label','فحص إضافي');s.append(...opts());s.onchange=changed;
   const rm=el('button','✕');rm.type='button';rm.title='شيلي هذا الفحص';rm.setAttribute('aria-label','حذف الفحص');rm.onclick=()=>{r.remove();changed()};r.append(s,rm);box.append(r);changed();s.focus()};
  const sync=()=>{const on=two.checked;addB.classList.toggle('hidden',!on);if(!on&&box.children.length){box.replaceChildren();changed()}};
  tgl.addEventListener('click',()=>setTimeout(sync,0));two.addEventListener('change',()=>setTimeout(sync,0));
  form.addEventListener('reset',()=>setTimeout(()=>{box.replaceChildren();sync()},0));sync();
 }
 // ---------- 2) «بعد ما دفع» ----------
 const pp=$('pricePreset');let later=false;
 function laterHint(){const n=suggestedPrice()/1000;$('visitPrice').value=n;pp.value='later';$('priceHint').textContent='⏳ بعد ما دفع — ياخذ دور بدون قبض • '+n+' ألف تنحسب بالصندوق بس لما يدفع (زر 💵 قبض)'}
 function setLater(on){later=on;pp.classList.toggle('later',on);$('priceHint').classList.toggle('later',on);if(on)laterHint()}
 if(pp){
  if(![...pp.options].some(o=>o.value==='later')){const o=el('option','⏳ بعد ما دفع');o.value='later';o.style.cssText='color:#ff4d4f;font-weight:800';pp.insertBefore(o,pp.firstChild)}
  const _oc=pp.onchange;pp.onchange=function(e){if(pp.value==='later'){setLater(true);return}setLater(false);return _oc?_oc.call(this,e):undefined};
  // exam / age changes re-price: keep «بعد ما دفع» chosen with the new amount
  const keep=()=>setTimeout(()=>{if(later)laterHint()},0);form.addEventListener('change',e=>{if(e.target!==pp)keep()});form.addEventListener('input',keep);
  form.addEventListener('reset',()=>setTimeout(()=>setLater(false),0));
 }
 const _x=window.__regExtra;
 window.__regExtra=function(){const b=_x?_x():{};if(!later||b.tel)return b;
  return Object.assign({},b,{id:'wa-pl-'+uid(),wa:true,later:true,arrivedAt:stamp(),statusReason:'',statusBy:roleName(),statusAt:stamp()})};
 // ---------- 3) phone booking up to one week ahead ----------
 const tw=$('telWhen');let ds=null;
 const WD=['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
 const ymd=t=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Baghdad',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(t));
 const dayLabel=s=>{const [y,m,d]=s.split('-').map(Number);return WD[new Date(Date.UTC(y,m-1,d)).getUTCDay()]+' '+d+'/'+m};
 function fillDays(){if(!ds)return;const keep=ds.value;ds.replaceChildren();for(let i=0;i<7;i++){const s=ymd(Date.now()+i*864e5);const o=el('option',i===0?'📅 اليوم — '+dayLabel(s):(i===1?'📅 باچر — ':'📅 ')+dayLabel(s));o.value=s;ds.append(o)}if([...ds.options].some(o=>o.value===keep))ds.value=keep}
 if(tw){
  ds=el('select');ds.id='telDay';ds.setAttribute('aria-label','يوم الحجز');tw.before(ds);fillDays();
  const vis=()=>ds.classList.toggle('hidden',tw.classList.contains('hidden'));new MutationObserver(vis).observe(tw,{attributes:true,attributeFilter:['class']});vis();
  ds.addEventListener('focus',fillDays);ds.addEventListener('mousedown',fillDays);
  const _y=window.__regExtra;
  window.__regExtra=function(){const b=_y?_y():{};if(!b.tel||!ds.value||ds.value===day())return b;
   return Object.assign({},b,{day:ds.value,_fut:true,statusReason:'📞 حجز تلفون • '+dayLabel(ds.value)})};
 }
 // A booking for another day never stays in today's list: it is written to its own day.
 let lastFut='';
 function writeFuture(p){delete p._fut;const lbl=dayLabel(p.day);
  lastFut='📅 انحجز '+p.name+' ليوم '+lbl+' • ما دافع — يطلع بمربع الحجوزات بذاك اليوم';
  FB.setDoc(FB.doc(cloud.db,'clinics',CLINIC_ID,'patients',p.id),p).catch(err=>{console.error(err);toast('⚠ تعذر حفظ حجز '+p.name+' ليوم '+lbl+': '+(err.code||err.message))});
  S.audit.unshift({at:stamp(),text:'📞 حجز تلفون ليوم '+lbl+' ('+p.day+') — '+p.name+' — '+p.exam+' — غير مدفوع',clinic:clinic(),role:roleName()})}
 const _save=save;save=function(){try{const fut=(S.patients||[]).filter(p=>p&&p._fut);if(fut.length&&cloud.db&&cloud.user){S.patients=S.patients.filter(p=>!p._fut);fut.forEach(writeFuture)}}catch(e){console.error('v50',e)}return _save.apply(this,arguments)};
 const _sub=form.onsubmit;
 form.onsubmit=function(e){const ids=new Set(S.patients.map(p=>p.id)),wasLater=later;lastFut='';
  const r=_sub?_sub.call(this,e):undefined;
  if(lastFut){toast(lastFut);lastFut='';form.reset();const bp=form.querySelector('.tel-pick [data-m="paid"]');if(bp)bp.click();if(tw)tw.value='';if(ds)ds.value=day();$('formError').textContent='';render();save()}
  else{const p=S.patients.find(x=>!ids.has(x.id));if(p&&p.later&&wasLater){audit('⏳ بعد ما دفع — '+p.name+' — الدور '+p.no+' — '+money(p.base-(p.discount||0))+' غير مقبوضة');toast('✓ انسجل '+p.name+' • الدور '+p.no+' • ⏳ بعد ما دفع')}}
  if(ds)ds.value=day();return r};
 // ---------- red name for anyone who has not paid + «⏳ بعد ما دفع» tag ----------
 function marks(){document.querySelectorAll('#rows tr[data-id]').forEach(tr=>{const p=S.patients.find(x=>x.id===tr.dataset.id);if(!p)return;const due=(p.base||0)-(p.discount||0);
   tr.classList.toggle('unpaid-name',due>0&&!p.paid&&!p.refunded&&p.status!=='ملغي');
   if(p.later){const t=tr.querySelector('.wa-tag');if(t&&t.textContent!=='⏳ بعد ما دفع'){t.textContent='⏳ بعد ما دفع';t.title='انسجل بدون قبض — يدفع بعدين';t.classList.add('pl-tag')}}})}
 const _r=render;render=function(){const r=_r.apply(this,arguments);try{marks()}catch(e){console.error(e)}return r};try{marks()}catch(e){}
})();
</script>
"""

for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read()
    if 'id="v50js"' in s:
        print('skip', f); continue
    for a, b in REPL:
        n = s.count(a)
        assert n == 1, (f, n, a[:60])
        s = s.replace(a, b)
    i = s.find('<script src="fb-bundle-test.js">')
    assert i > 0, f
    s = s[:i] + HEAD + s[i:]
    i = s.rfind('</body>')
    assert i > 0, f
    s = s[:i] + JS + s[i:]
    open(f, 'w', encoding='utf-8').write(s)
    print('ok', f)
