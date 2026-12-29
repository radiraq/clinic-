(function(){
 const W='بانتظار الدخول',IN='داخل الفحص',me=()=>roleName(),isDocScreen=()=>roleName()==='الطبيب';
 const live=()=>list().filter(p=>p.status!=='ملغي'&&!(p.wa&&!p.arrivedAt&&p.status==='مؤجل'));
 const nameKey=s=>String(s||'').replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim();

 /* 1. Repeated turn number: the patient registered later gets the next free number, and the staff are told. */
 const MK=()=>'v62mine.'+CLINIC_ID+'.'+day();
 const mine=()=>{try{return new Set(JSON.parse(localStorage.getItem(MK())||'[]'))}catch(e){return new Set()}};
 const addMine=ids=>{const m=mine();ids.forEach(i=>m.add(i));try{Object.keys(localStorage).filter(k=>k.startsWith('v62mine.')&&k!==MK()).forEach(k=>localStorage.removeItem(k));localStorage.setItem(MK(),JSON.stringify([...m]))}catch(e){}};
 const seenDup=new Map();
 function fixTurns(){
  if(!cloud||!cloud.user||!cloud.loaded||!cloud.loaded.patients||!navigator.onLine)return;
  const g=new Map();live().forEach(p=>{if(!g.has(p.no))g.set(p.no,[]);g.get(p.no).push(p)});
  const rank=p=>(p.status===W?'1':'0')+String(p.regAt||'')+p.id,dups=[...g.values()].filter(a=>a.length>1);
  if(!dups.length){seenDup.clear();return}
  const own=mine(),now=Date.now(),changed=[];
  dups.forEach(a=>a.sort((x,y)=>rank(x)<rank(y)?-1:1).slice(1).forEach(p=>{
   if(!seenDup.has(p.id))seenDup.set(p.id,now);
   const wait=own.has(p.id)?0:me()==='السكرتارية'?25000:60000;
   if(now-seenDup.get(p.id)<wait)return;
   const old=p.no;p.no=Math.max(0,...live().map(x=>Number(x.no)||0))+1;p.oldNo=old;seenDup.delete(p.id);changed.push(p);
   audit('تصحيح دور مكرر — '+p.name+': '+old+' ← '+p.no)}));
  if(changed.length){save();render();note('🔢 تغيّر الدور','بلّغوا المريض برقمه الجديد: '+changed.map(p=>p.name+' — الدور '+p.no+' (كان '+p.oldNo+')').join(' • '))}
 }

 /* 2. Same patient registered twice today: ask first, never block. */
 let passForm=false;
 document.addEventListener('submit',async e=>{
  if(!e.target||e.target.id!=='patientForm')return;
  if(!passForm){
   const n=nameKey($('name').value),ph=normPhone(toAsciiDigits($('phone')?$('phone').value:''))||'';
   const hit=n&&list().find(p=>p.status!=='ملغي'&&nameKey(p.name)===n&&(!ph||!p.phone||p.phone===ph));
   if(hit){e.preventDefault();e.stopImmediatePropagation();
    const ok=await askDialog('⚠ '+hit.name+' مسجل اليوم: الدور '+hit.no+' — '+hit.exam+(hit.paid?' — مدفوع':'')+'. تسجله مرة ثانية؟',{ok:'نعم، مريض أو فحص ثاني'});
    if(ok){passForm=true;try{e.target.requestSubmit()}finally{passForm=false}}return}
  }
  const before=new Set(S.patients.map(p=>p.id));
  setTimeout(()=>{const ids=S.patients.filter(p=>!before.has(p.id)&&p.regBy===me()).map(p=>p.id);if(ids.length)addMine(ids)},0);
 },true);

 /* 3a. Lowering a paid price needs a reason. */
 let editId=null,passEdit=false;const ed0=window.editPatient;
 window.editPatient=function(p){editId=p&&p.id;return ed0.apply(this,arguments)};
 document.addEventListener('click',async e=>{
  const b=e.target.closest&&e.target.closest('#editDlg button.primary');if(!b||passEdit)return;
  const p=list().find(x=>x.id===editId);if(!p||p.status==='ملغي'||!(p.paid>0))return;
  const val=t=>{const l=[...document.querySelectorAll('#editDlg label')].find(x=>x.textContent.includes(t)),i=l&&l.querySelector('input');return i?Math.round(Number(toAsciiDigits(i.value||'0'))*1000):NaN};
  const pr=val('السعر (ألف)'),dc=val('الخصم (ألف)');if(!Number.isFinite(pr)||!Number.isFinite(dc))return;
  const back=(p.paid||0)-Math.max(0,pr-dc-(p.refunded||0));if(back<=0)return;
  e.preventDefault();e.stopImmediatePropagation();
  const why=await askDialog('راح يرجع '+money(back)+' للمريض. شنو السبب؟',{input:true,placeholder:'مثال: انسجل الفحص غلط',ok:'تأكيد الإرجاع'});
  if(!why)return;passEdit=true;window.__edWhy=why;try{b.click()}finally{passEdit=false;window.__edWhy=''}
 },true);

 /* 3b + 4. Every save: money given back is reported to the doctor; money after the close is marked. */
 const save0=save;let telling=false;
 const dayOf=t=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Baghdad',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(t));
 const lastClose=()=>(S.closes||[]).filter(c=>c.at&&(!c.clinic||c.clinic===clinic())&&dayOf(c.at)===day()).sort((a,b)=>a.at<b.at?-1:1).pop();
 /* The close remembers which movements it counted, so one that was made offline earlier and arrives later still shows. */
 const missed=(l,c)=>Array.isArray(c.counted_ids)?!c.counted_ids.includes(itemKey(l)):l.at>c.at;
 save=function(){
  let back=[],late=0;
  try{const kc=cloud.synced&&cloud.synced.closes;if(kc)(S.closes||[]).forEach(c=>{if(!kc.has(itemKey(c))&&!c.counted_ids)c.counted_ids=S.ledger.filter(l=>l.clinic===clinic()).map(itemKey)})}catch(e){console.warn('v62 close',e)}
  try{const known=cloud.synced&&cloud.synced.ledger,lc=lastClose();
   if(known)S.ledger.forEach(l=>{if(known.has(itemKey(l)))return;
    if(lc&&l.at>lc.at&&!l.afterClose){l.afterClose=true;late++}
    if(l.amount<0&&l.patientId&&!isDocScreen())back.push(l)})}catch(e){console.warn('v62 save',e)}
  const r=save0.apply(this,arguments);
  if(r&&back.length&&!telling){telling=true;const t=back.map(l=>'↩ إرجاع '+money(-l.amount)+' — '+l.reason).join(' • ');setTimeout(()=>{try{send(t)}finally{telling=false}},0)}
  if(r&&late)setTimeout(()=>toast('الصندوق مغلق: انسجلت الحركة بعد الإغلاق، ويحتاج الطبيب يغلق مرة ثانية'),300);
  return r};

 /* Notices shown on top of any screen until they are read or solved. */
 function box(id){let d=$(id);if(!d){d=el('div');d.id=id;d.className='v62n';d.setAttribute('role','alert');document.body.append(d)}return d}
 function note(h,t){const d=box('v62note');d.replaceChildren(el('b',h),el('p',t));const x=btn('فهمت',()=>d.remove());x.type='button';d.append(x)}
 function watch(){
  if(!cloud||!cloud.user)return;
  try{fixTurns()}catch(e){console.warn('v62 turns',e)}
  const ins=list().filter(p=>p.status===IN);let sig=ins.length>1?ins.map(p=>p.id).sort().join():'';
  const o=$('v62two');if(!sig){if(o)o.remove()}
  else if(!o||o.dataset.sig!==sig){const d=box('v62two');d.dataset.sig=sig;d.replaceChildren(el('b','⚠ أكثر من مريض داخل الفحص'),el('p','جهازين دخّلوا بنفس الوقت. منو اللي ما دخل فعلاً؟'));
   ins.forEach(p=>{const x=btn('رجّع '+p.name+' ('+p.no+') للانتظار',()=>backToWaiting(p.id));x.type='button';d.append(x)})}
  const c=$('cash');if(c&&isDocScreen()){const lc=lastClose(),L=lc?S.ledger.filter(l=>l.clinic===clinic()&&missed(l,lc)):[];let w=$('v62late');
   if(!L.length){if(w)w.remove()}else{const t='⚠ ما محسوبة بآخر إغلاق: '+L.length+' حركة، صافيها '+money(L.reduce((a,l)=>a+l.amount,0))+'. أغلق الصندوق مرة ثانية.';if(!w){w=el('div');w.id='v62late';w.setAttribute('role','alert');w.style.setProperty('display','block','important');c.prepend(w)}if(w.textContent!==t)w.textContent=t}}
 }
 setInterval(watch,1500);

 /* 7. Logout: never with records still waiting to upload; then remove the copy kept on this device. */
 window.__safeLogout=async function(){
  const n=Object.values(cloud.pending||{}).reduce((a,b)=>a+(Number(b)||0),0);
  if(!navigator.onLine||n){await askDialog('ما ينفع الخروج هسه: '+(n?n+' تسجيل بعده ما انرفع.':'ماكو إنترنت.')+' انتظر لحد ما يرتفع كل شي.',{ok:'تمام'});return false}
  try{await FB.signOut(cloud.auth)}catch(e){toast('تعذر الخروج، حاول مرة ثانية');return false}
  try{(cloud.unsubs||[]).forEach(u=>u());cloud.unsubs=[];await FB.deleteApp(cloud.app)}catch(e){console.warn('v62 app',e)}
  try{let names=['firestore/[DEFAULT]/'+FB_CONFIG.projectId+'/main'];if(indexedDB.databases)names=names.concat((await indexedDB.databases()).map(d=>d.name).filter(x=>x&&x.startsWith('firestore/')));
   await Promise.all([...new Set(names)].map(x=>new Promise(r=>{const q=indexedDB.deleteDatabase(x);q.onsuccess=q.onerror=q.onblocked=()=>r();setTimeout(r,3000)})))}catch(e){console.warn('v62 wipe',e)}
  location.reload();return true};

 const st=el('style');st.textContent='.v62n{position:fixed;top:calc(8px + env(safe-area-inset-top));right:8px;left:8px;max-width:560px;margin:auto;z-index:9999;background:#3a2a10;color:#ffe9bd;border:1px solid #d9a441;border-radius:16px;padding:14px;font-size:16px;line-height:1.6;box-shadow:0 10px 30px #0008}.v62n b{font-size:18px}.v62n p{margin:4px 0 10px}.v62n button{min-height:46px;margin:0 0 6px 8px;padding:8px 16px;font-size:16px;border-radius:12px}#v62late{background:#3a2a10;color:#ffe9bd;border:1px solid #d9a441;border-radius:14px;padding:12px 14px;margin:0 0 12px;font-size:16px}#v62two{top:auto;bottom:calc(84px + env(safe-area-inset-bottom))}';document.head.append(st);
})();
