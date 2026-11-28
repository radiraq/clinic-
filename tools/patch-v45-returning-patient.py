"""v45 — «🔍 مراجع قديم؟» at the top of patient registration.

Type a phone number (4+ digits) or the start of a name (3+ letters): the screen
shows earlier patients of this clinic (and of the other clinic when the account
may read it). Tapping one fills name, phone, age (grown by the time since that
visit), referring doctor and previous surgeries, and marks the previous visit.
Exam and price stay for the secretary to choose.
usage: python3 tools/patch-v45-returning-patient.py file.html [...]
"""
import sys

JS = r"""<style id="v45css">
#rpBox{border:1px dashed #5b8bd6;border-radius:12px;padding:10px;margin:0 0 12px}
#rpBox input{width:100%}
#rpList{display:grid;gap:6px;margin-top:8px}
#rpList button{text-align:right;padding:8px 10px;border-radius:10px;line-height:1.5;white-space:normal}
#rpList small{display:block;opacity:.75}
#rpMsg{margin-top:6px}
</style>
<script id="v45js">
(function(){
 const form=document.getElementById('patientForm');if(!form||!document.getElementById('name'))return;
 const OTHER={fallujah:'karma',karma:'fallujah'},NAMES={fallujah:'الفلوجة',karma:'الكرمة'};
 const box=document.createElement('div');box.id='rpBox';
 box.innerHTML='<label class="full">🔍 مراجع قديم؟ اكتب رقم الهاتف أو أول الاسم<input id="rpQ" autocomplete="off" placeholder="مثل 0770… أو محمد"></label><div id="rpList"></div><small id="rpMsg" class="muted"></small>';
 const h2=form.querySelector('h2');(h2&&h2.nextElementSibling&&h2.nextElementSibling.tagName==='P'?h2.nextElementSibling:h2||form.firstChild).after(box);
 const q=box.querySelector('#rpQ'),list=box.querySelector('#rpList'),msg=box.querySelector('#rpMsg');
 const digits=v=>(typeof toAsciiDigits==='function'?toAsciiDigits(v):v).replace(/\D/g,'');
 let seq=0;
 async function search(){const my=++seq;const raw=q.value.trim();list.replaceChildren();msg.textContent='';
  const d=digits(raw),isPhone=d.length>=4&&d.length>=raw.replace(/\s/g,'').length-1;
  if(!(isPhone||raw.length>=3))return;if(!cloud||!cloud.db||!cloud.user){msg.textContent='يحتاج دخول.';return}
  msg.textContent='…يدوّر';const F=FB,hits=[];
  for(const c of [CLINIC_ID,OTHER[CLINIC_ID]]){try{const col=F.collection(cloud.db,'clinics',c,'patients');
    const qq=isPhone?F.query(col,F.where('phone','>=',d),F.where('phone','<=',d+''),F.limit(60)):F.query(col,F.where('name','>=',raw),F.where('name','<=',raw+''),F.limit(60));
    const s=await F.getDocs(qq);s.docs.forEach(x=>{const p=x.data();if(p.status!=='ملغي'&&p.day!==day())hits.push(Object.assign({_c:c},p))})}catch(e){}
   try{const oc=F.collection(cloud.db,'clinics',c,'oldPatients');const oq=isPhone?F.query(oc,F.where('phone','>=',d),F.where('phone','<=',d+'\uf8ff'),F.limit(30)):F.query(oc,F.where('name','>=',raw),F.where('name','<=',raw+'\uf8ff'),F.limit(30));
    const s2=await F.getDocs(oq);s2.docs.forEach(x=>hits.push(Object.assign({_c:c,_old:true,day:''},x.data())))}catch(e){}}
  if(my!==seq)return;
  const by=new Map();hits.sort((a,b)=>String(b.day).localeCompare(String(a.day))).forEach(p=>{const k=(p.phone||'')+'|'+String(p.name||'').trim();const g=by.get(k);if(g)g.n++;else by.set(k,{p,n:1})});
  const groups=[...by.values()].slice(0,8);
  msg.textContent=groups.length?'اضغطي على المريض حتى تنملي بياناته:':'ما لگينا مراجع بهذا '+(isPhone?'الرقم':'الاسم')+'.';
  groups.forEach(({p,n})=>{const b=document.createElement('button');b.type='button';
   b.innerHTML='<b></b><small></small>';b.querySelector('b').textContent=p.name+(p.ageLabel?' • '+p.ageLabel:'');
   b.querySelector('small').textContent=(p.phone||'بدون هاتف')+(p._old?' • من البرنامج القديم':' • آخر زيارة '+p.day+' ('+(p.exam||'')+')')+(n>1?' • '+n+' زيارات':'')+(p._c!==CLINIC_ID?' • '+NAMES[p._c]:'');
   b.onclick=()=>fill(p);list.append(b)})}
 function set(id,v){const e=document.getElementById(id);if(!e)return;e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}
 function fill(p){
  set('name',p.name||'');
  // age grows by the time since that visit
  const yrs=Number(p.age);if(!Number.isNaN(yrs)&&p.day){const passed=(new Date(day())-new Date(p.day))/(365.25*864e5);const tot=Math.max(0,yrs+passed);
   if(tot<5){const Y=Math.floor(tot),rem=(tot-Y)*12,M=Math.floor(rem),D=Math.round((rem-M)*30.4);set('age',String(Y));set('ageMonths',M?String(M):'');set('ageDays',D?String(Math.min(D,30)):'')}
   else{set('age',String(Math.floor(tot)));set('ageMonths','');set('ageDays','')}}
  if(p.referrer){const r=document.getElementById('referrer');if(r&&[...r.options].some(o=>o.value===p.referrer))set('referrer',p.referrer)}
  const sg=[...form.querySelectorAll('.sg-add')].map(a=>a.parentElement).find(w=>w&&'value' in w);if(sg&&Array.isArray(p.surgeries)&&p.surgeries.length)try{sg.value=p.surgeries}catch(e){}
  set('phone',p.phone||''); // also finds the previous visits and marks «مراجعة سابقة»
  list.replaceChildren();q.value='';msg.textContent='✓ انملأت بيانات '+p.name+'. اختاري الفحص وتأكدي من العمر والسعر.';
  const ex=document.getElementById('exam');if(ex)ex.focus()}
 let t;q.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(search,400)});
 form.addEventListener('reset',()=>setTimeout(()=>{q.value='';list.replaceChildren();msg.textContent=''},0));
})();
</script>
"""

for path in sys.argv[1:]:
    s = open(path, encoding='utf-8').read()
    if 'v45js' in s:
        print('already', path); continue
    i = s.rfind('</body>')
    s = s[:i] + JS + s[i:]
    open(path, 'w', encoding='utf-8').write(s)
    print('patched', path)
