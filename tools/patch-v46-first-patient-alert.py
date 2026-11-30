"""v46 — Telegram alert to the doctor when the FIRST patient of the day is registered.

Any open clinic screen (doctor, secretary, writer) watches today's list. When the
first real patient appears (not cancelled, not a phone booking that hasn't arrived),
one screen marks config/main.firstAlertDay = today and calls the n8n webhook, which
sends the Telegram message. The mark keeps it to one message per clinic per day.
usage: python3 tools/patch-v46-first-patient-alert.py file.html [...]
"""
import sys

HOOK = 'https://radiraq.app.n8n.cloud/webhook/first-patient-alert-h4n8q2'

JS = r"""<script id="v46js">
(function(){
 const HOOK='__HOOK__',NAMES={fallujah:'الفلوجة',karma:'الكرمة'};
 let busy=false,waitUntil=0;
 const real=p=>p&&p.status!=='ملغي'&&!((p.tel||p.wa)&&!p.arrivedAt&&p.status==='مؤجل');
 async function check(){
  if(busy||!navigator.onLine||Date.now()<waitUntil)return;
  try{if(!cloud||!cloud.db||!cloud.user||typeof S==='undefined'||!S||cloud.day!==day())return}catch(e){return}
  const d=day(),lk='v46-first-'+CLINIC_ID+'-'+d;
  try{if(localStorage.getItem(lk))return}catch(e){}
  const first=(S.patients||[]).filter(real).sort((a,b)=>String(a.regAt||'').localeCompare(String(b.regAt||'')))[0];
  if(!first)return;
  busy=true;
  try{
   const F=FB,ref=F.doc(cloud.db,'clinics',CLINIC_ID,'config','main');
   const snap=await F.getDoc(ref);
   if((snap.data()||{}).firstAlertDay===d){try{localStorage.setItem(lk,'1')}catch(e){}return}
   await F.setDoc(ref,{firstAlertDay:d},{merge:true});
   try{localStorage.setItem(lk,'1')}catch(e){}
   const t=new Intl.DateTimeFormat('ar-IQ',{timeZone:'Asia/Baghdad',hour:'numeric',minute:'2-digit'}).format(new Date(first.regAt||Date.now()));
   fetch(HOOK,{method:'POST',mode:'no-cors',keepalive:true,headers:{'Content-Type':'text/plain'},
    body:JSON.stringify({clinic:CLINIC_ID,clinicName:NAMES[CLINIC_ID]||CLINIC_ID,day:d,time:t,exam:first.exam||''})}).catch(()=>{});
  }catch(e){console.warn('v46',e);waitUntil=Date.now()+60000}finally{busy=false}
 }
 setInterval(check,5000);
})();
</script>
""".replace('__HOOK__', HOOK)

for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read()
    if 'id="v46js"' in s:
        print('skip', f); continue
    i = s.rfind('</body>')
    assert i > 0, f
    s = s[:i] + JS + s[i:]
    open(f, 'w', encoding='utf-8').write(s)
    print('ok', f)
