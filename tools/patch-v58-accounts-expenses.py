#!/usr/bin/env python3
"""v58: accounts accuracy fixes (all six screens) + the new expenses page (doctor + secretary).
Usage: python3 tools/patch-v58-accounts-expenses.py   (patches test/*-test.html, bumps BUILD and version.txt)"""
import pathlib, re, time
T = pathlib.Path(__file__).resolve().parent.parent / 'test'
FILES = ['doctor-test', 'doctor-karma-test', 'secretary-test', 'secretary-karma-test', 'writer-test', 'writer-karma-test']
UI = (pathlib.Path(__file__).resolve().parent / 'v58-expenses.html').read_text(encoding='utf-8')
BUILD = time.strftime('%Y%m%d%H%M%S', time.gmtime(time.time() + 3 * 3600))

def sub(s, a, b, f, n=1):
    assert s.count(a) == n, (f, s.count(a), a[:90])
    return s.replace(a, b)

for name in FILES:
    p = T / (name + '.html'); s = p.read_text(encoding='utf-8'); f = name
    assert 'v58' not in s, f + ' already patched'
    sec = name.startswith('secretary')
    # 1) the backup never ran since 22 Nov: the declaration was swallowed by the comment before it
    s = sub(s, "(saves n8n executions)let lastBody='';", "(saves n8n executions)\n let lastBody='';/*v58*/", f)
    # 2) box close: the drawer holds whole thousands (expenses are 3, 4, 7…), not only multiples of 5; money the doctor paid himself is not in the drawer
    s = sub(s, "n<0||n%5000!==0)return toast('أدخل المبلغ بالألف ومن مضاعفات 5 (مثال: 335)')", "n<0||n%1000!==0)return toast('أدخل المبلغ بالألف، رقم صحيح (مثال: 537)')", f)
    s = sub(s, "expected:net()", "expected:drawerNet()", f)
    s = sub(s, "money(n-net())", "money(n-drawerNet())", f)
    s = sub(s, "$('close').onclick=", "function drawerNet(){return S.ledger.filter(l=>l.clinic===clinic()&&l.src!=='doctor').reduce((n,l)=>n+l.amount,0)}\n$('close').onclick=", f)
    s = sub(s, '<input id="counted" type="number" min="0" step="5"><small>بالألف — من مضاعفات 5 فقط (مثال: 15 = خمسة عشر ألف)</small>', '<input id="counted" type="number" min="0" step="1"><small>بالألف — أي رقم صحيح (مثال: 537)</small>', f)
    # 3) wrong label: this number already has the expenses taken off
    if not sec:
        s = sub(s, "صافي المقبوضات (بدون المصاريف)", "الصافي بعد المصاريف", f)
        s = sub(s, "/* Calm accounts page", "/*v58*//* Calm accounts page", f) if '/* Calm accounts page' in s else s
        for a, b in [("'مجموع دخل الشهر (بالألف)'", "'صافي الشهر بعد المصاريف (بالألف)'"), ("'مجموع دخل الفترة (بالألف)'", "'صافي الفترة بعد المصاريف (بالألف)'"), ("'دخل اليوم'", "'صافي اليوم'"), ("'دخل هذا الشهر (بالألف) — يوم بيوم'", "'صافي هذا الشهر (بالألف) — يوم بيوم'")]:
            if s.count(a): s = sub(s, a, b, f)
            else: assert name.startswith('writer'), (f, a)
    # 4) cash in the secretary's hand: skip what the doctor paid himself; what the writer gave back comes off the writer's cash first
    a = "S.ledger.filter(l=>l.clinic===clinic()&&Number(l.amount)!==0&&"
    s = sub(s, a, a + "l.src!=='doctor'&&", f)
    if sec:
        s = sub(s, "else if(/استرد|استرج|إرجاع|ارجاع/.test(l.label||'')){ref-=l.amount;refL.push(l)}else exp-=l.amount});", "else if(/استرد|استرج|إرجاع|ارجاع/.test(l.label||'')){if(l.by==='الكاتبة')wRef-=l.amount;else ref-=l.amount;refL.push(l)}else exp-=l.amount});{const u=Math.min(wRef,wGot);wGot-=u;ref+=wRef-u}", f)
    else:
        s = sub(s, "else if(/استرد|استرج|إرجاع|ارجاع/.test(l.label||''))ref-=l.amount;else exp-=l.amount});", "else if(/استرد|استرج|إرجاع|ارجاع/.test(l.label||'')){if(l.by==='الكاتبة')wRef-=l.amount;else ref-=l.amount}else exp-=l.amount});{const u=Math.min(wRef,wGot);wGot-=u;ref+=wRef-u}", f)
    m = re.findall(r"wGot=0,\s*wN=0", s); assert len(m) == 1, (f, m)
    s = s.replace(m[0], m[0] + ",wRef=0")
    # 5) two screens at once: send only the patient fields that changed, so an old copy never puts back an old payment
    s = sub(s, "b.set(F.doc(cloud.db,'clinics',CLINIC_ID,col,k),x);cloud.synced[col].set(k,j);n++",
      "const was=col==='patients'&&cloud.synced[col].get(k),ref=F.doc(cloud.db,'clinics',CLINIC_ID,col,k);if(was){const o=JSON.parse(was),w={};Object.keys(x).forEach(q=>{if(x[q]!==undefined&&stable(x[q])!==stable(o[q]))w[q]=x[q]});Object.keys(o).forEach(q=>{if(x[q]===undefined&&o[q]!==null)w[q]=null});const fs=Object.keys(w);if(fs.length)b.set(ref,w,{mergeFields:fs})}else b.set(ref,x);cloud.synced[col].set(k,j);n++", f)
    # 6) the daily report is written only by a screen that has the whole day from the server
    s = sub(s, "if(rj!==cloud.reportSynced){", "if(rj!==cloud.reportSynced&&dayLoaded()){", f)
    s = sub(s, "function scheduleReconcile(){", "function dayLoaded(){const L=cloud.loaded||{};return !!(L.patients&&L.ledger&&L.closes)}\nfunction scheduleReconcile(){", f)
    s = sub(s, "reconT=setTimeout(()=>{if(!cloud.user)return;", "reconT=setTimeout(()=>{if(!cloud.user||!dayLoaded())return;", f)
    s = sub(s, "function subscribe(){cloud.unsubs.forEach(u=>u());", "function subscribe(){cloud.loaded={};cloud.unsubs.forEach(u=>u());", f)
    a = "cloud.pending[col]=snap.docs.filter("
    s = sub(s, a, "cloud.loaded[col]=!(snap.metadata&&snap.metadata.fromCache);" + a, f)
    # 7) the same cancel / price edit pressed on two screens is one movement, not two
    s = sub(s, "S.ledger.push({at:stamp(),clinic:clinic(),patientId:p.id,amount:-amt,label:'استرداد — إلغاء'", "S.ledger.push({_id:'rf-'+p.id+'-'+S.ledger.filter(l=>l.patientId===p.id).length,at:stamp(),clinic:clinic(),patientId:p.id,amount:-amt,label:'استرداد — إلغاء'", f)
    s = sub(s, "S.ledger.push({id:uid(),at,clinic:clinic(),patientId:p.id,amount:diff", "S.ledger.push({id:'ed-'+p.id+'-'+S.ledger.filter(l=>l.patientId===p.id).length,at,clinic:clinic(),patientId:p.id,amount:diff", f)
    # 8) never reload the page in the middle of an expense (coming back from the camera used to do it)
    s = sub(s, "const busy=($('name')&&$('name').value.trim())||", "const busy=(window.__expBusy&&__expBusy())||($('name')&&$('name').value.trim())||", f)
    m = re.findall(r"BUILD='\d{14}'", s); assert len(m) == 1, (f, m)
    s = s.replace(m[0], "BUILD='" + BUILD + "'")
    if not name.startswith('writer'):
        i = s.rfind('</body>'); s = s[:i] + UI + s[i:]
    p.write_text(s, encoding='utf-8'); print('ok', f)
(T / 'version.txt').write_text(BUILD + '\n'); print(BUILD)
