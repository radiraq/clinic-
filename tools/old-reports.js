/* Old reports. Doctor and writer read oldReports (with findings); the secretary reads oldVisits (date, exam, referrer) only.
   Plain REST on purpose: the main database keeps an offline copy on the device, and old reports must not be kept there.
   A name match is only a candidate until the doctor or the writer confirms it. */
(function(){
const SEC=role()!=='doctor'&&roleName()!=='الكاتبة',COL=SEC?'oldVisits':'oldReports';
const ROOT='projects/'+FB_CONFIG.projectId+'/databases/(default)/documents',API='https://firestore.googleapis.com/v1/';
const WORD='https://d.docs.live.net/4ddb5eadfb22c2a2/patient clinic/';
const st=document.createElement('style');st.textContent=`
#orBox{border:2px solid #2f9e7c;border-radius:14px;padding:12px 14px;margin:10px 0;background:var(--paper);color:var(--ink);display:grid;gap:8px}#orBox.cand{border-color:#d39a2c}#orBox[hidden]{display:none}
.or-h{font-weight:800}.or-m{color:var(--muted);font-size:14px}.or-r{direction:ltr;text-align:left;white-space:pre-wrap;line-height:1.55;overflow-wrap:anywhere}
.or-a{display:flex;flex-wrap:wrap;gap:8px}.or-a>*{min-height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:10px;padding:0 14px;font:inherit;font-weight:700;border:1px solid var(--line);background:transparent;color:var(--ink);text-decoration:none;cursor:pointer}.or-a .y{background:#1f7a5e;border-color:#1f7a5e;color:#fff}
.or-t{font-size:13px;font-weight:800;border-radius:8px;padding:2px 8px;display:inline-block}.or-t.g{background:#1f7a5e;color:#fff}.or-t.w{background:#f3cf7a;color:#3a2800}.or-t.b{background:#b3372f;color:#fff}
#orDlg{width:min(680px,94vw);max-height:88vh;overflow:auto;border:1px solid var(--line);border-radius:16px;padding:16px;background:var(--paper);color:var(--ink)}#orDlg::backdrop{background:#0009}#orDlg header{display:flex!important;flex-direction:row!important;justify-content:space-between;align-items:center;gap:10px;position:sticky;top:-16px;background:var(--paper);padding:8px 0;font-weight:800}
.or-c{border-top:1px solid var(--line);padding:12px 0;display:grid;gap:8px}.or-tags{display:flex;gap:6px;flex-wrap:wrap}.or-btn{white-space:nowrap}`;document.head.append(st);
const key=s=>String(s||'').replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim();
const k3=s=>key(s).split(' ').slice(0,3).join(' ');
const ident=p=>key(p.name)+'|'+(p.phone||p.id),memo=new Map();let dlg,open=null;
const dec=v=>'integerValue'in v?+v.integerValue:'doubleValue'in v?v.doubleValue:'stringValue'in v?v.stringValue:null;
async function http(path,body){const t=await cloud.user.getIdToken(),r=await fetch(API+ROOT+path,{method:'POST',cache:'no-store',headers:{Authorization:'Bearer '+t,'Content-Type':'application/json'},body:JSON.stringify(body)});if(!r.ok)throw Error('old-reports '+r.status);return r.json()}
async function query(col,f,v){const a=await http(':runQuery',{structuredQuery:{from:[{collectionId:col}],where:{fieldFilter:{field:{fieldPath:f},op:'EQUAL',value:{stringValue:v}}},limit:60}});return a.filter(x=>x.document).map(x=>{const o={id:x.document.name.split('/').pop()};for(const[k,y]of Object.entries(x.document.fields||{}))o[k]=dec(y);return o})}
const sha=async s=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)))].slice(0,16).map(b=>b.toString(16).padStart(2,'0')).join('');
function ageOf(p,r){const y=/يوم|شهر|أسبوع/.test(p.ageLabel||'')?0:Number(p.age);if(!Number.isFinite(y)||p.age===''||p.age==null||typeof r.age!=='number')return'?';return Math.abs(r.age+Number(day().slice(0,4))-Number(String(r.day).slice(0,4))-y)<=2?'ok':'bad'}
async function load(p){const id=ident(p);if(key(p.name).split(' ').length<2)return;const m={state:'wait',items:[]};memo.set(id,m);
 try{const[R,L]=await Promise.all([query(COL,'k3',k3(p.name)),SEC?[]:query('oldLinks','pk',await sha(id))]),d=new Map(L.map(x=>[x.r,x.v]));
  m.items=R.map(r=>({...r,v:d.get(r.id)||'',same:key(r.name)===key(p.name),a:ageOf(p,r)})).sort((a,b)=>String(b.day).localeCompare(String(a.day)));m.state='ok'}
 catch(e){m.state='err';m.at=Date.now()}
 paint()}
const live=m=>m.items.filter(r=>r.v!=='no'),sure=m=>m.items.filter(r=>r.v==='yes');
async function decide(p,r,v){if(!navigator.onLine)return toast('يحتاج إنترنت');const pk=await sha(ident(p)),f={pk,r:r.id,v,by:roleName(),uid:cloud.user.uid,at:stamp()};
 try{await http(':commit',{writes:[{update:{name:ROOT+'/oldLinks/'+pk+'_'+r.id,fields:Object.fromEntries(Object.entries(f).map(([k,x])=>[k,{stringValue:x}]))}}]});r.v=v;audit('📂 '+(v==='yes'?'تأكيد تقرير سابق':v==='no'?'استبعاد تقرير سابق':'إلغاء قرار تقرير سابق')+' — '+p.name+' — '+r.day);render()}catch(e){toast('ما انحفظ، جرّب مرة ثانية')}}
const say=(r)=>r.day+' • '+(r.exam||'');
function tags(r){const t=el('div',undefined,'or-tags');t.append(r.v==='yes'?el('span','✓ مؤكد','or-t g'):el('span',r.v==='no'?'مستبعد':r.same?'محتمل — نفس الاسم':'محتمل — اسم متشابه','or-t w'));
 if(r.v!=='yes')t.append(r.a==='ok'?el('span','العمر يطابق','or-t g'):r.a==='bad'?el('span','⚠ العمر ما يطابق','or-t b'):el('span','العمر غير معروف','or-t w'));return t}
function word(r){const a=el('a','ملف Word الأصلي');a.href='ms-word:ofv|u|'+WORD.replace(/ /g,'%20')+String(r.file).split('/').map(encodeURIComponent).join('/');return a}
function card(p,r){const c=el('div',undefined,'or-c');c.append(el('b',say(r)),el('div',r.name+(r.age!=null?' • العمر وقتها '+r.age:'')+(r.ref?' • '+r.ref:''),'or-m'));
 if(!SEC){c.append(tags(r));if(r.result&&r.v!=='no')c.append(el('div',r.result,'or-r'),el('div','مستخرجة من التقرير، والمرجع ملف Word','or-m'));
  const a=el('div',undefined,'or-a'),b=(t,v,k)=>{const x=btn(t,()=>decide(p,r,v));x.type='button';if(k)x.className=k;a.append(x)};
  if(!r.v||r.v==='none'){b('✓ هذا تقريره','yes','y');b('✕ مو إله','no')}else b('↩ تراجع','none');if(r.file)a.append(word(r));c.append(a)}
 else c.append(el('div',r.same?'نفس الاسم — اسأليه إذا زارنا قبل':'اسم متشابه — اسأليه إذا زارنا قبل','or-m'));return c}
function show(p){open=p;if(!dlg){dlg=el('dialog');dlg.id='orDlg';dlg.addEventListener('close',()=>open=null);document.body.append(dlg)}fill();if(!dlg.open)dlg.showModal()}
function fill(){const m=memo.get(ident(open));if(!m)return;const h=el('header'),x=btn('إغلاق',()=>dlg.close());x.type='button';h.append(el('span',(SEC?'🕘 زيارات سابقة — ':'📂 تقارير سابقة — ')+open.name),x);
 dlg.replaceChildren(h,...live(m).map(r=>card(open,r)));const no=m.items.filter(r=>r.v==='no');if(no.length){const d=el('details');d.append(el('summary','مستبعدة ('+no.length+')'),...no.map(r=>card(open,r)));dlg.append(d)}}
function box(){let b=$('orBox');const now=$('nowCard');if(SEC||!now)return;if(!b){b=el('div');b.id='orBox'}if(now.nextElementSibling!==b)now.after(b);b.style.order=getComputedStyle(now).order;
 const p=list().find(x=>x.status==='داخل الفحص'||(typeof OUT!=='undefined'&&x.status===OUT)),m=p&&memo.get(ident(p));b.hidden=!m||m.state!=='ok'||!live(m).length;if(b.hidden)return;
 const s=sure(m),n=live(m).length,a=el('div',undefined,'or-a'),all=btn('',()=>show(p));all.type='button';b.className=s.length?'':'cand';
 if(s.length){const r=s[0];b.replaceChildren(el('div','📂 '+p.name+' — آخر تقرير: '+say(r),'or-h'));if(r.result)b.append(el('div',r.result,'or-r'),el('div','مستخرجة من التقرير، والمرجع ملف Word','or-m'));if(r.file)a.append(word(r));all.textContent=n>1?'باقي التقارير ('+(n-1)+')':'التفاصيل'}
 else{const r=live(m)[0];b.replaceChildren(el('div','📂 '+p.name+' — '+(n===1?'تقرير سابق محتمل':n+' تقارير سابقة محتملة')+' — تأكد من المريض','or-h'),el('div',r.name+' • '+say(r),'or-m'),tags(r));all.textContent='راجع وأكّد';all.className='y'}
 a.append(all);b.append(a)}
function rows(){document.querySelectorAll('#rows tr[data-id]').forEach(tr=>{const p=(S.patients||[]).find(x=>x.id===tr.dataset.id),td=tr.querySelector(':scope>td:last-child'),old=tr.querySelector('.or-btn');if(!p||!td||td.colSpan>1)return;const m=memo.get(ident(p)),n=m&&m.state==='ok'?live(m).length:0;
 if(!n){if(old)old.remove();return}const t=(SEC?'🕘':'📂')+' '+n+(!SEC&&!sure(m).length?' ؟':'');if(old){old.textContent=t;return}const b=btn(t,e=>{show(p)});b.type='button';b.className='or-btn';b.title=SEC?'زيارات سابقة':'تقارير سابقة';b.setAttribute('aria-label',b.title);td.prepend(b)})}
function paint(){try{box();rows();if(dlg&&dlg.open&&open)fill()}catch(e){console.error('old-reports',e)}}
function scan(){if(!cloud.user||!cloud.user.getIdToken||!navigator.onLine)return;let busy=[...memo.values()].filter(m=>m.state==='wait').length;
 for(const p of list().filter(p=>p.status!=='ملغي').sort((a,b)=>(b.status==='داخل الفحص')-(a.status==='داخل الفحص'))){const m=memo.get(ident(p));if(m&&!(m.state==='err'&&Date.now()-m.at>300000))continue;if(busy++>=4)break;load(p)}}
const base=render;render=function(){const r=base.apply(this,arguments);if(!cloud.user)memo.clear();paint();scan();return r};setInterval(scan,3000);
})();
