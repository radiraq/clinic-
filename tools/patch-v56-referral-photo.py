"""v56 — photo of the referral letter (الإرسالية) from the referring doctor (21/12/2026).

Dr. asked: «زر تصوير بحيث الارسالية من طبيب المحول تصورها السكرتيره وتطلع عندي على
الشاشه انا والكاتبه».

* Secretary: every patient card gets a small 📷 icon. Tap → a window with the patient's
  name (so the photo goes to the right patient) and «📷 صوّري الإرسالية» (camera) or
  «🖼 من الصور» (gallery / a picture that came on WhatsApp). More than one page is fine.
  After a photo the icon becomes 📄 with the number of pages. A page can be deleted.
* Doctor + writer: a 📄 «إرسالية» button shows on the patient's card only when there is
  one; the «داخل غرفة الفحص» box also shows it for the patient inside. Tap → full view,
  tap the picture to zoom, ⟳ turns it, ‹ › between pages.
* Storage: each page is one small JPEG (≈150–300 KB) in clinics/<clinic>/referrals/<id>
  (pid, day, img). The patient doc only carries refN (page count), so the lists stay light.
  If the cloud refuses that collection, the page is kept inside the patient doc instead
  (refImgs) so the feature still works.
usage: python3 tools/patch-v56-referral-photo.py file.html [...]
"""
import sys, pathlib, time

BLOCK = r"""<style id="v56css">
#rows td:last-child button.ref-btn{position:relative;width:40px;min-width:40px!important;max-width:40px;height:40px;min-height:40px;padding:0!important;display:inline-flex;flex-direction:column;align-items:center;justify-content:center;background:transparent!important;border:1px solid #5e7fa655!important;border-radius:10px;font-size:18px!important;line-height:1;flex:0 0 40px!important;color:inherit}
#rows td:last-child button.ref-btn.has{border-color:#2f80ed!important;background:#2f80ed14!important}
#rows td:last-child button.ref-btn.doc-view{width:auto;max-width:none;min-width:64px!important;flex:0 0 auto!important;flex-direction:row;gap:4px;padding:0 8px!important;font-size:15px!important;font-weight:800;color:#2f80ed}
body.dark #rows td:last-child button.ref-btn.doc-view{color:#8fc1ff}
#rows td:last-child button.ref-btn .ref-n{position:absolute;bottom:-5px;left:-5px;min-width:17px;height:17px;border-radius:9px;background:#2f80ed;color:#fff;font-size:10px;line-height:17px;font-weight:800;text-align:center;padding:0 3px}
#rows td:last-child button.ref-btn.doc-view .ref-n{position:static;display:inline-block}
.current .ref-cur{margin-top:8px;background:#fff;color:#1f5fb8;border:0;border-radius:10px;padding:7px 12px;font-weight:800}
dialog#refDlg{width:min(1000px,98vw);height:94vh;max-height:94vh;padding:10px!important;overflow:hidden!important}
dialog#refDlg[open]{display:flex;flex-direction:column;gap:8px}
#refDlg .rf-head{display:flex;align-items:center;gap:8px}
#refDlg .rf-head h3{margin:0;font-size:17px;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#refDlg .rf-head small{display:block;font-weight:400;color:var(--muted);font-size:13px}
#refDlg .rf-x{width:42px;height:42px;border-radius:12px;font-size:20px;padding:0}
#refDlg .rf-view{flex:1;min-height:0;overflow:auto;background:#0d1520;border-radius:12px;display:flex;align-items:center;justify-content:center;touch-action:pan-x pan-y pinch-zoom}
#refDlg .rf-view img{max-width:100%;max-height:100%;object-fit:contain;cursor:zoom-in;transition:transform .15s}
#refDlg .rf-view.zoom{display:block}
#refDlg .rf-view.zoom img{max-width:none;max-height:none;width:200%;cursor:zoom-out}
#refDlg .rf-empty{color:#a3b3c8;text-align:center;padding:20px;line-height:1.8}
#refDlg .rf-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center}
#refDlg .rf-bar button{min-height:44px;border-radius:12px;padding:0 14px;font-weight:700}
#refDlg .rf-bar .rf-cam{background:#2f80ed;color:#fff;border-color:#2f80ed;font-size:16px}
#refDlg .rf-bar .rf-del{color:#c0392b}
#refDlg .rf-pg{min-width:60px;text-align:center;font-weight:800}
#refDlg .rf-msg{text-align:center;font-weight:700;min-height:1.2em;margin:0}
#nowCard .nc-in .ref-cur{display:inline-block;background:#2f80ed;color:#fff;margin-top:6px}
@media(max-width:760px){#rows tr[data-id]>td:last-child>button.ref-btn.doc-view{flex:0 0 52px!important;width:52px;min-width:52px!important;max-width:52px;height:44px;min-height:44px;flex-direction:column;gap:0;padding:0!important;font-size:16px!important}
 #rows tr[data-id]>td:last-child>button.ref-btn.doc-view .ref-w{font-size:10px;font-weight:700}
 #rows tr[data-id]>td:last-child>button.ref-btn.doc-view .ref-n{position:absolute;bottom:-5px;left:-5px}}
#refDlg .rf-pg{min-width:90px}
</style>
<script id="v56js">
(function(){
 const SEC=role()==='secretary',COL='referrals',MAXP=8;
 const col=()=>FB.collection(cloud.db,'clinics',CLINIC_ID,COL);
 const nOf=p=>Math.max(0,Number(p&&p.refN)||0);
 const cache=new Map();
 // ---------- picture → small JPEG ----------
 // (the screens' CSP allows data: pictures only, not blob:, so no object URLs)
 function decode(file){if(window.createImageBitmap)return createImageBitmap(file,{imageOrientation:'from-image'}).catch(()=>viaReader(file));return viaReader(file)}
 function viaReader(file){return new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>{const im=new Image();im.onload=()=>res(im);im.onerror=()=>rej(Error('الصورة ما انفتحت'));im.src=r.result};r.onerror=()=>rej(Error('الصورة ما انقرت'));r.readAsDataURL(file)})}
 async function shrink(file){const im=await decode(file),W=im.naturalWidth||im.width,H=im.naturalHeight||im.height;if(!W||!H)throw Error('الصورة ما انفتحت');
  let side=1600,q=.72,out='';
  for(let t=0;t<6;t++){const k=Math.min(1,side/Math.max(W,H)),c=document.createElement('canvas');c.width=Math.round(W*k);c.height=Math.round(H*k);
   const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,0,0,c.width,c.height);out=c.toDataURL('image/jpeg',q);
   if(out.length<420000)break;side=Math.round(side*.82);q=Math.max(.5,q-.06)}
  try{im.close&&im.close()}catch{}return out}
 // ---------- read pages ----------
 async function pagesOf(p){const key=p.id+':'+nOf(p)+':'+(p.refImgs||[]).length;if(cache.has(key))return cache.get(key);let out=[];
  if(cloud.db&&cloud.user){try{const s=await FB.getDocs(FB.query(col(),FB.where('pid','==',p.id),FB.limit(30)));
   out=s.docs.map(d=>Object.assign({id:d.id},d.data())).filter(x=>!x.deleted&&x.img).sort((a,b)=>(a.page||0)-(b.page||0))}catch(e){console.warn('v56 read',e)}}
  (p.refImgs||[]).forEach((img,i)=>img&&out.push({inline:i,img}));
  cache.set(key,out);return out}
 // ---------- dialog ----------
 let dlg,cur=null,pgs=[],at=0,rot=0,busy=false;
 function mk(){if(dlg)return dlg;dlg=el('dialog');dlg.id='refDlg';dlg.setAttribute('dir','rtl');
  dlg.innerHTML='<div class="rf-head"><h3 id="rfTitle"></h3><button type="button" class="rf-x" aria-label="إغلاق">✕</button></div>'+
   '<div class="rf-view" id="rfView"></div><p class="rf-msg" id="rfMsg"></p>'+
   '<div class="rf-bar"><button type="button" id="rfPrev" aria-label="الصفحة السابقة">›</button><span class="rf-pg" id="rfPg"></span><button type="button" id="rfNext" aria-label="الصفحة التالية">‹</button><button type="button" id="rfRot" title="تدوير الصورة">⟳ تدوير</button></div>'+
   (SEC?'<div class="rf-bar"><button type="button" class="rf-cam" id="rfCam">📷 صوّري الإرسالية</button><button type="button" id="rfGal">🖼 من الصور</button><button type="button" class="rf-del" id="rfDel">🗑 حذف هذه الصفحة</button></div>'+
   '<input type="file" id="rfCamIn" accept="image/*" capture="environment" hidden><input type="file" id="rfGalIn" accept="image/*" multiple hidden>':'');
  document.body.append(dlg);const q=s=>dlg.querySelector(s);
  q('.rf-x').onclick=()=>dlg.close();
  dlg.addEventListener('click',e=>{if(e.target===dlg)dlg.close()});
  q('#rfPrev').onclick=()=>{if(at>0){at--;rot=0;show()}};q('#rfNext').onclick=()=>{if(at<pgs.length-1){at++;rot=0;show()}};
  q('#rfRot').onclick=()=>{rot=(rot+90)%360;show()};
  dlg.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')q('#rfNext').click();if(e.key==='ArrowRight')q('#rfPrev').click()});
  if(SEC){q('#rfCam').onclick=()=>q('#rfCamIn').click();q('#rfGal').onclick=()=>q('#rfGalIn').click();
   const take=async inp=>{const fs=[...inp.files];inp.value='';for(const f of fs)await add(f)};
   q('#rfCamIn').onchange=e=>take(e.target);q('#rfGalIn').onchange=e=>take(e.target);q('#rfDel').onclick=del}
  return dlg}
 function msg(t){if(dlg)dlg.querySelector('#rfMsg').textContent=t||''}
 function show(){const q=s=>dlg.querySelector(s),v=q('#rfView');v.classList.remove('zoom');v.replaceChildren();
  q('#rfTitle').replaceChildren(document.createTextNode('📄 إرسالية — '+cur.name),el('small',(cur.exam||'')+(pgs.length>1?' • '+pgs.length+' صفحات':'')));
  if(!pgs.length){v.append(el('div',SEC?'ما مصوّرة بعد. اضغطي «📷 صوّري الإرسالية» وصوّري الورقة كاملة وواضحة.':'ما اكو إرسالية لهذا المريض.','rf-empty'))}
  else{const im=el('img');im.alt='إرسالية '+cur.name;im.src=pgs[at].img;if(rot)im.style.transform='rotate('+rot+'deg)';im.onclick=()=>v.classList.toggle('zoom');v.append(im)}
  q('#rfPg').textContent=pgs.length?'صفحة '+(at+1)+' من '+pgs.length:'';
  q('#rfPrev').disabled=at<=0;q('#rfNext').disabled=at>=pgs.length-1;q('#rfRot').disabled=!pgs.length;
  ['#rfPrev','#rfNext','#rfPg'].forEach(s=>q(s).style.visibility=pgs.length>1?'':'hidden');
  if(SEC){q('#rfDel').disabled=!pgs.length||busy;q('#rfCam').disabled=busy||pgs.length>=MAXP;q('#rfGal').disabled=busy||pgs.length>=MAXP;
   q('#rfCam').textContent=pgs.length?'📷 صفحة ثانية':'📷 صوّري الإرسالية'}}
 async function open(p0){refreshSharedState();const p=(S.patients||[]).find(x=>x.id===p0.id)||p0;cur=p;pgs=[];at=0;rot=0;mk();msg(nOf(p)?'⏳ جاري التحميل…':'');show();if(!dlg.open)dlg.showModal();
  if(nOf(p)||(p.refImgs||[]).length){pgs=await pagesOf(p);if(cur!==p)return;msg(pgs.length?'':(nOf(p)?'⚠ ما وصلت الصورة بعد — تأكد من الإنترنت':''));show()}}
 window.openReferral=open;
 // ---------- secretary: add / delete ----------
 function patch(fn){refreshSharedState();const p=(S.patients||[]).find(x=>x.id===cur.id);if(!p)return null;fn(p);cur=p;save();render();return p}
 async function add(file){if(busy)return;if(!cloud.db||!cloud.user){msg('سجّلي الدخول أولاً');return}busy=true;show();msg('⏳ جاري تجهيز الصورة…');
  try{const img=await shrink(file),pid=cur.id,id=pid+'_'+Date.now().toString(36),d={pid,day:cur.day||day(),clinic:CLINIC_ID,img,page:Date.now(),at:stamp(),by:roleName()};
   msg('⏳ جاري الرفع…');let inline=false;
   try{await Promise.race([FB.setDoc(FB.doc(cloud.db,'clinics',CLINIC_ID,COL,id),d),new Promise(r=>setTimeout(r,12000))])}
   catch(e){if(!/permission/.test(e&&e.code||''))throw e;inline=true;console.warn('v56: referrals collection refused, keeping the page in the patient doc')}
   const p=patch(x=>{if(inline)x.refImgs=(x.refImgs||[]).concat(img);x.refN=nOf(x)+1;x.refAt=stamp()});if(!p)throw Error('المريض ما موجود');
   pgs=pgs.concat({id:inline?undefined:id,inline:inline?(p.refImgs.length-1):undefined,img});at=pgs.length-1;rot=0;
   cache.set(p.id+':'+nOf(p)+':'+(p.refImgs||[]).length,pgs.slice());
   audit('📄 تصوير إرسالية — '+p.name+' (صفحة '+pgs.length+')');msg('✓ انحفظت — تطلع هسه عند الدكتور والكاتبة')}
  catch(e){console.error('v56',e);msg('⚠ ما انحفظت: '+(e&&(e.code||e.message)||e))}
  busy=false;show()}
 async function del(){const x=pgs[at];if(!x||busy)return;if(!confirm('حذف هذه الصفحة من إرسالية '+cur.name+'؟'))return;busy=true;show();
  try{if(x.id)await Promise.race([FB.setDoc(FB.doc(cloud.db,'clinics',CLINIC_ID,COL,x.id),{deleted:true,img:'',at:stamp(),by:roleName()},{merge:true}),new Promise(r=>setTimeout(r,12000))]);
   const p=patch(q=>{if(x.inline!==undefined&&q.refImgs){q.refImgs=q.refImgs.filter((_,i)=>i!==x.inline)}q.refN=Math.max(0,nOf(q)-1)});
   pgs=pgs.filter(y=>y!==x);let k=0;pgs.forEach(y=>{if(y.inline!==undefined)y.inline=k++});at=Math.max(0,Math.min(at,pgs.length-1));
   if(p)cache.set(p.id+':'+nOf(p)+':'+(p.refImgs||[]).length,pgs.slice());audit('🗑 حذف صفحة إرسالية — '+cur.name);msg('تم الحذف')}
  catch(e){console.error('v56',e);msg('⚠ ما انحذفت: '+(e&&(e.code||e.message)||e))}
  busy=false;show()}
 // ---------- buttons on the lists ----------
 function refBtn(p){const n=nOf(p),b=el('button',undefined,'ref-btn'+(n?' has':'')+(SEC?'':' doc-view'));b.type='button';
  const t=SEC?(n?'الإرسالية ('+n+') — اضغطي للعرض أو لإضافة صفحة':'صوّري إرسالية الطبيب المحوِّل'):'عرض إرسالية الطبيب المحوِّل';b.title=t;b.setAttribute('aria-label',t);
  if(SEC){b.append(document.createTextNode(n?'📄':'📷'));if(n)b.append(el('span',String(n),'ref-n'))}
  else{b.append(el('span','📄','ref-i'),el('span','إرسالية','ref-w'));if(n>1)b.append(el('span',String(n),'ref-n'))}
  b.onclick=e=>{e.stopPropagation();open(p)};return b}
 function tidy(){document.querySelectorAll('#rows tr[data-id]').forEach(tr=>{const p=(S.patients||[]).find(x=>x.id===tr.dataset.id);if(!p)return;
   const td=tr.querySelector(':scope>td:last-child');if(!td||td.colSpan>1||td.querySelector('.ref-btn'))return;
   if(SEC){if(p.status==='ملغي'&&!nOf(p))return;td.append(refBtn(p))}else if(nOf(p))td.prepend(refBtn(p))});
  if(!SEC){[document.querySelector('#nowCard .nc-in'),document.getElementById('current')].forEach(c=>{if(c&&!c.querySelector('.ref-cur')){const inside=(S.patients||[]).find(p=>p.clinic===clinic()&&p.status==='داخل الفحص');
   if(inside&&nOf(inside)){const b=btn('📄 الإرسالية'+(nOf(inside)>1?' ('+nOf(inside)+')':''),()=>open(inside));b.className='ref-cur';b.type='button';c.append(b)}}})}
  if(dlg&&dlg.open&&cur&&!busy){const p=(S.patients||[]).find(x=>x.id===cur.id);if(p&&nOf(p)!==nOf(cur)){open(p)}}}
 const _r=render;render=function(){const r=_r.apply(this,arguments);try{tidy()}catch(e){console.error('v56',e)}return r};
 try{tidy()}catch(e){}
})();
</script>
"""

files = sys.argv[1:]
for f in files:
    s = open(f, encoding='utf-8').read()
    if 'id="v56js"' in s:
        print('skip', f); continue
    if "const role=()=>" not in s or 'id="rows"' not in s:
        print('not a clinic screen, skip', f); continue
    i = s.rfind('</body>')
    assert i > 0, f
    s = s[:i] + BLOCK + s[i:]
    open(f, 'w', encoding='utf-8').write(s)
    print('ok', f)

if files:
    v = pathlib.Path(files[0]).resolve().parent / 'version.txt'
    if v.exists():
        v.write_text(time.strftime('%Y%m%d%H%M%S') + '\n'); print('version', v.read_text().strip())
