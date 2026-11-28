"""v44 — each clinic has its own colour so the secretary can't mix them up.

Fallujah = blue, Al-Karma = green: a sticky bar with the clinic name at the top,
a coloured frame round the whole screen, and the register button says which
clinic the patient goes to («تسجيل بالفلوجة» / «تسجيل بالكرمة»).
usage: python3 tools/patch-v44-clinic-colours.py file.html [...]
"""
import sys
JS = r"""<style id="v44css">
#clinicBar{position:sticky;top:0;z-index:9999;font-weight:700;font-size:14px;text-align:center;padding:4px 10px;background:color-mix(in srgb,var(--v44c) 18%,#101a28);color:var(--v44c);border-bottom:2px solid var(--v44c)}
body.v44{box-shadow:inset 0 0 0 2px color-mix(in srgb,var(--v44c) 55%,transparent)}
body.v44 #patientForm .actions button.primary::after{content:var(--v44n);font-weight:800}
</style>
<script id="v44js">
(function(){
 var k=(typeof CLINIC_ID!=='undefined'&&CLINIC_ID==='karma')?'karma':'fallujah';
 var C={fallujah:{c:'#6f9be0',n:'الفلوجة'},karma:{c:'#5fbf8f',n:'الكرمة'}}[k];
 document.body.classList.add('v44');document.body.style.setProperty('--v44c',C.c);
 var b=document.createElement('div');b.id='clinicBar';b.textContent='🏥 عيادة '+C.n;document.body.prepend(b);
 document.body.style.setProperty('--v44n','" — ب'+C.n+'"');
})();
</script>
"""
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    if 'v44js' in s: print('already', p); continue
    i = s.rfind('</body>'); s = s[:i] + JS + s[i:]
    open(p, 'w', encoding='utf-8').write(s); print('patched', p)
