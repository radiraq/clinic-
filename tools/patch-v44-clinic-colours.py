"""v44 — each clinic has its own colour so the secretary can't mix them up.

Fallujah = blue, Al-Karma = green: a sticky bar with the clinic name at the top,
a coloured frame round the whole screen, and the register button says which
clinic the patient goes to («تسجيل بالفلوجة» / «تسجيل بالكرمة»).
usage: python3 tools/patch-v44-clinic-colours.py file.html [...]
"""
import sys
JS = r"""<style id="v44css">
#clinicBar{position:sticky;top:0;z-index:9999;color:#fff;font-weight:800;font-size:17px;text-align:center;padding:7px 10px;letter-spacing:.3px;box-shadow:0 2px 8px #0004}
body.v44{box-shadow:inset 0 0 0 5px var(--v44c)}
body.v44 #patientForm .actions button.primary{background:var(--v44c)!important;border-color:var(--v44c)!important;color:#fff!important}
body.v44 #patientForm .actions button.primary::after{content:var(--v44n);font-weight:800}
</style>
<script id="v44js">
(function(){
 var k=(typeof CLINIC_ID!=='undefined'&&CLINIC_ID==='karma')?'karma':'fallujah';
 var C={fallujah:{c:'#2563c9',n:'الفلوجة'},karma:{c:'#16935a',n:'الكرمة'}}[k];
 document.body.classList.add('v44');document.body.style.setProperty('--v44c',C.c);
 var b=document.createElement('div');b.id='clinicBar';b.style.background=C.c;b.textContent='🏥 عيادة '+C.n;document.body.prepend(b);
 document.body.style.setProperty('--v44n','" — ب'+C.n+'"');
})();
</script>
"""
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    if 'v44js' in s: print('already', p); continue
    i = s.rfind('</body>'); s = s[:i] + JS + s[i:]
    open(p, 'w', encoding='utf-8').write(s); print('patched', p)
