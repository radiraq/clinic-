/* v59 — the accounts page in one glance: one number, one line, one list. Everything older stays behind «تفاصيل أكثر». Doctor only. */
(function(){
 const sec=$('cash');if(!sec||role()!=='doctor'||!window.__v58)return;
 const t=n=>new Intl.NumberFormat('en-US',{maximumFractionDigits:3}).format((n||0)/1000);
 const wd=d=>new Intl.DateTimeFormat('ar-IQ-u-nu-latn',{weekday:'long',timeZone:'UTC'}).format(new Date(d+'T12:00:00Z'));
 const box=el('div');box.id='lz';const back=btn('→ رجوع للشاشة المختصرة',()=>{document.body.classList.add('lz');draw()});back.id='lzBack';back.type='button';
 const inn=el('div',undefined,'lz-in card');box.append(back,inn);sec.prepend(box);document.body.classList.add('lz');
 const seg=el('div',undefined,'lz-seg'),lab=el('p','','lz-lab'),big=el('p','','lz-big'),eq=el('p','','lz-eq'),list=el('div',undefined,'lz-list');
 let tab='today',month=null,tok=0,at=0,last='';
 const B={};[['today','اليوم'],['month','الشهر'],['year','السنة']].forEach(([k,n])=>{const b=btn(n,()=>{tab=k;month=null;draw()});b.type='button';B[k]=b;seg.append(b)});
 const more=btn('تفاصيل أكثر',()=>{document.body.classList.remove('lz');const q=document.querySelector('.acc-tabs [data-acc='+tab+']');if(month&&tab==='month')accMonthKey=month;if(q)q.click()});more.type='button';more.className='lz-more';
 inn.append(seg,lab,big,eq,list,more);
 const sum=R=>R.reduce((s,x)=>{s.net+=x.net||0;s.inn+=(x.collected||0)-(x.refunds||0);s.exp+=x.expenses||0;return s},{net:0,inn:0,exp:0});
 function show(title,s,rows){lab.textContent=title;big.replaceChildren(document.createTextNode(s?t(s.net):'…'));if(s)big.append(el('small','ألف'));
  eq.textContent=s?'دخل '+t(s.inn)+'  −  صرف '+t(s.exp):'';
  list.replaceChildren(...(rows||[]).map(([n,v,fn])=>{const r=fn?btn('',fn):el('div');if(fn)r.type='button';r.className='lz-r';r.replaceChildren(el('span',n),el('b',t(v)));return r}))}
 async function draw(){if(page!=='cash'||!document.body.classList.contains('lz'))return;const my=++tok;
  Object.keys(B).forEach(k=>B[k].classList.toggle('on',k===tab));
  if(tab==='today'){last='today';const s=sum([dayReport()]),dn=drawerNet();show('الصافي اليوم',s,dn!==s.net?[['لازم يكون بالصندوق',dn]]:[]);return}
  const key=tab+(month||''),m=month||day().slice(0,7);at=Date.now();if(last!==key)show(tab==='month'?monthName(m):'سنة '+day().slice(0,4),null);last=key;
  try{if(tab==='month'){const [a,b]=monthBounds(m),I=(await fetchReports(a,b)).filter(x=>x.net||x.collected||x.expenses);if(my!==tok)return;
    show('صافي '+monthName(m),sum(I),I.sort((p,q)=>String(q.day).localeCompare(String(p.day))).map(x=>[wd(x.day)+' '+Number(x.day.slice(8)),x.net]))}
   else{const y=Number(day().slice(0,4)),R=(await window.__v58.year(y)).filter(x=>x.n);if(my!==tok)return;
    show('صافي سنة '+y,sum(R),R.slice().reverse().map(x=>[monthName(x.m).replace(/ \d+$/,''),x.net,()=>{tab='month';month=x.m;draw()}]))}
  }catch(e){console.error('v59',e);if(my===tok){lab.textContent='ماكو إنترنت؛ جرّب بعد شوية';big.textContent='—'}}}
 const _r=render;render=function(){const r=_r.apply(this,arguments);if(page==='cash'&&(tab==='today'||Date.now()-at>60000))draw();return r};
 document.querySelectorAll('#nav [data-page=cash]').forEach(b=>b.addEventListener('click',()=>setTimeout(()=>{document.body.classList.add('lz');draw()},0)));
})();
