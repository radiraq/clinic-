#!/usr/bin/env python3
"""v62: safety fixes found in the Dec 29 2026 review.
1 repeated turn number  2 same patient registered twice  3 refund / price drop needs a reason and tells the doctor
4 money moved after the cash box was closed  5 day record saved field by field  6 two patients inside
7 logout removes the patient copy kept on the device."""
import pathlib, re, time
T = pathlib.Path(__file__).resolve().parent.parent / 'test'
JS = (pathlib.Path(__file__).resolve().parent / 'v62-safety.js').read_text(encoding='utf-8')
BUILD = time.strftime('%Y%m%d%H%M%S', time.gmtime(time.time() + 3 * 3600))
def sub(s, a, b, f):
    assert s.count(a) == 1, (f, s.count(a), a[:90]); return s.replace(a, b)
for f in ['doctor-test', 'doctor-karma-test', 'secretary-test', 'secretary-karma-test', 'writer-test', 'writer-karma-test']:
    p = T / (f + '.html'); s = p.read_text(encoding='utf-8'); assert 'v62js' not in s, f
    s = sub(s, "b.set(F.doc(cloud.db,'clinics',CLINIC_ID,'days',S.day),dd)",
      "{let o={};try{o=JSON.parse(cloud.daySynced||'{}')||{}}catch(e){}const ks=Object.keys(dd).filter(k=>stable(dd[k])!==stable(o[k])),w={};ks.forEach(k=>w[k]=dd[k]);if(ks.length)b.set(F.doc(cloud.db,'clinics',CLINIC_ID,'days',S.day),w,{mergeFields:ks})}", f)
    n = s.count("' — تعديل الفحص/السعر'"); assert n >= 1, f
    s = s.replace("' — تعديل الفحص/السعر'", "' — تعديل الفحص/السعر'+(window.__edWhy?' — '+window.__edWhy:'')")
    s, k = re.subn(r"(\$\('\w*[lL]ogout\w*'\)\.onclick=async\(\)=>\{if\(await askDialog\([^)]*\)\))FB\.signOut\(cloud\.auth\)", r"\1window.__safeLogout()", s)
    assert k == 1, (f, 'logout', k)
    i = s.rindex('</body>'); s = s[:i] + '<script id="v62js">\n' + JS + '\n</script>\n' + s[i:]
    m = re.findall(r"BUILD='\d{14}'", s); assert len(m) == 1, f
    s = s.replace(m[0], "BUILD='" + BUILD + "'"); p.write_text(s, encoding='utf-8'); print('ok', f)
(T / 'version.txt').write_text(BUILD + '\n')
