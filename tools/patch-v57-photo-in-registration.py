"""v57 — the referral photo is taken inside the registration form (22/12/2026).

Dr. asked: «انقل زر التصوير مع قائمه التسجيل في شاشه السكرتيره».

* Secretary: «📷 صوّري الإرسالية» / «🖼 من الصور» sit in the registration form, under the
  referring doctor. Pages wait in memory (thumbnails, ✕ removes one) and are uploaded to the
  new patient's record when she presses register.
* The 📷 icon leaves the patient cards. 📄 stays on a card that already has a photo, and
  «✎ تعديل» gets a photo button (patient registered without one, WhatsApp bookings).
* All screens: a photo that has not arrived yet is no longer remembered as "no photo".
usage: python3 tools/patch-v57-photo-in-registration.py file.html [...]
"""
import sys, pathlib, time

def sub(s, a, b, f):
    assert s.count(a) == 1, (f, s.count(a), a[:60])
    return s.replace(a, b)

BLOCK = r"""<style id="v57css">
#patientForm .formgrid>#regRef{order:7;grid-column:1/-1!important;border:1px dashed #2f80ed88;border-radius:12px;padding:10px 12px}
#regRef .rr-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
#regRef .rr-row button{min-height:44px;border-radius:12px;padding:0 14px;font-weight:700}
#regRef .rr-cam{background:#2f80ed;color:#fff;border-color:#2f80ed}
#regRef .rr-th{display:flex;flex-wrap:wrap;gap:10px}
#regRef .rr-th:not(:empty){margin-top:10px}
#regRef .rr-p{position:relative;width:64px;height:80px;border-radius:8px;background:#0d1520;display:flex;align-items:center;justify-content:center}
#regRef .rr-p img{width:100%;height:100%;object-fit:cover;border-radius:8px}
#regRef .rr-p button{position:absolute;top:-8px;left:-8px;width:30px;height:30px;min-height:0;padding:0;border-radius:50%;background:#c0392b;color:#fff;border:0;font-size:14px;line-height:1}
#editDlg .ed-ref{width:100%;min-height:44px;margin-top:10px;border-radius:12px;font-weight:700;color:#2f80ed}
</style>
<script id="v57js">
(function(){
 if(role()!=='secretary')return;
 const form=$('patientForm'),grid=form&&form.querySelector('.formgrid');if(!grid)return;
 const MAXP=8;let pend=[],job=null;
 const box=el('div');box.id='regRef';
 box.innerHTML='<div class="rr-row"><button type="button" class="rr-cam">📷 صوّري الإرسالية</button><button type="button" class="rr-gal">🖼 من الصور</button></div><div class="rr-th"></div>'+
  '<input type="file" class="rr-ci" accept="image/*" capture="environment" hidden><input type="file" class="rr-gi" accept="image/*" multiple hidden>';
 const q=s=>box.querySelector(s),ref=grid.querySelector(':scope>label:has(#referrer)');ref?ref.after(box):grid.append(box);
 // the file inputs are not form data: keep their events away from the form's own listeners
 q('.rr-cam').onclick=()=>q('.rr-ci').click();q('.rr-gal').onclick=()=>q('.rr-gi').click();
 function draw(){q('.rr-th').replaceChildren(...pend.map((x,i)=>{const d=el('div',x.img?undefined:'⏳','rr-p');if(x.img){const im=el('img');im.src=x.img;im.alt='صفحة '+(i+1);d.append(im)}
   const r=el('button','✕');r.type='button';r.setAttribute('aria-label','حذف الصفحة '+(i+1));r.onclick=()=>{pend=pend.filter(y=>y!==x);draw()};d.append(r);return d}));
  q('.rr-cam').textContent=pend.length?'📷 صفحة ثانية':'📷 صوّري الإرسالية';q('.rr-cam').disabled=q('.rr-gal').disabled=pend.length>=MAXP}
 function take(e){e.stopPropagation();const fs=[...e.target.files];e.target.value='';
  fs.slice(0,MAXP-pend.length).forEach(f=>{const x={img:''};x.ready=__refShrink(f).then(img=>{x.img=img;draw()}).catch(err=>{console.error('v57',err);pend=pend.filter(y=>y!==x);draw();toast('⚠ الصورة ما انفتحت؛ صوّريها مرة ثانية')});pend.push(x)});draw()}
 q('.rr-ci').onchange=take;q('.rr-gi').onchange=take;
 window.__refPending=()=>pend.length>0;
 form.addEventListener('reset',()=>{pend=[];draw()});
 // __regExtra runs only when the form is valid: the pages are tied to this patient's id right there
 const _x=window.__regExtra;
 window.__regExtra=function(){const b=_x?_x():{};if(!pend.length)return b;const id=b.id||uid();job={id,day:b.day||day(),pages:pend};pend=[];return Object.assign({},b,{id})};
 const _sub=form.onsubmit;
 form.onsubmit=function(e){job=null;const r=_sub?_sub.call(this,e):undefined;const j=job;job=null;if(j){draw();upload(j)}return r};
 async function upload(j){const name=((S.patients||[]).find(p=>p.id===j.id)||{}).name||'';
  try{await Promise.all(j.pages.map(x=>x.ready));const imgs=j.pages.map(x=>x.img).filter(Boolean);if(!imgs.length)return;
   const t=Date.now(),inline=[];
   await Promise.all(imgs.map((img,i)=>Promise.race([
     FB.setDoc(FB.doc(cloud.db,'clinics',CLINIC_ID,'referrals',j.id+'_'+t.toString(36)+i),{pid:j.id,day:j.day,clinic:CLINIC_ID,img,page:t+i,at:stamp(),by:roleName()}),
     new Promise(r=>setTimeout(r,12000))]).catch(e=>{if(!/permission/.test(e&&e.code||''))throw e;inline.push(img)})));
   refreshSharedState();const p=(S.patients||[]).find(x=>x.id===j.id);
   if(p){p.refN=(Number(p.refN)||0)+imgs.length;p.refAt=stamp();if(inline.length)p.refImgs=(p.refImgs||[]).concat(inline);audit('📄 تصوير إرسالية — '+p.name+' ('+imgs.length+')');save();render()}
   else await Promise.race([FB.setDoc(FB.doc(cloud.db,'clinics',CLINIC_ID,'patients',j.id),Object.assign({refN:imgs.length,refAt:stamp()},inline.length?{refImgs:inline}:{}),{merge:true}),new Promise(r=>setTimeout(r,12000))]);
  }catch(e){console.error('v57',e);toast('⚠ صورة الإرسالية ما انحفظت'+(name?' — '+name:'')+'. صوّريها من «✎ تعديل»')}}
 const _e=editPatient;editPatient=function(p){const r=_e.apply(this,arguments),d=$('editDlg');
  if(d&&!d.querySelector('.ed-ref')){const n=Number(p.refN)||0,b=el('button',n?'📄 الإرسالية ('+n+')':'📷 صوّري الإرسالية','ed-ref');b.type='button';b.onclick=()=>{d.close();openReferral(p)};const h=d.querySelector('h2');h?h.after(b):d.prepend(b)}return r};
 draw();
})();
</script>
"""
files = sys.argv[1:]
for f in files:
    s = open(f, encoding='utf-8').read()
    if 'v57' in s: print('skip', f); continue
    s = sub(s, "  cache.set(key,out);return out}", "  if(out.length>=nOf(p))cache.set(key,out);/*v57*/return out}", f)
    if 'secretary' in pathlib.Path(f).name:
        s = sub(s, " window.openReferral=open;", " window.openReferral=open;window.__refShrink=shrink;", f)
        s = sub(s, "if(SEC){if(p.status==='ملغي'&&!nOf(p))return;td.append(refBtn(p))}", "if(SEC){if(nOf(p))td.append(refBtn(p))}", f)
        s = sub(s, "const busy=($('name')&&$('name').value.trim())||", "const busy=($('name')&&$('name').value.trim())||(window.__refPending&&__refPending())||", f)
        i = s.rfind('</body>'); s = s[:i] + BLOCK + s[i:]
    open(f, 'w', encoding='utf-8').write(s); print('ok', f)
v = pathlib.Path(files[0]).resolve().parent / 'version.txt'
v.write_text(time.strftime('%Y%m%d%H%M%S') + '\n'); print('version', v.read_text().strip())
