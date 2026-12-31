"""v64: the exam list is shown in sections inside the same box (registration, extra exams, edit window).
Names, prices and saved values are untouched; an exam that fits no section goes under «أخرى»."""
import pathlib,re,datetime
T=pathlib.Path(__file__).resolve().parent.parent/'test'
HELP=r"""// v64: exam list in sections. First match wins; the clinic's own order is kept inside each section.
const EXAM_SECTIONS=[
 ['الخزع',/خزع|biops|fna/],
 ['الأشعة والرنين والمفراس',/اشع|رنين|مفراس|x-?ray|\bmri\b|\bct\b/],
 ['الحمل والجنين',/حامل|حمل|جنين|اجنه|fetal|obstet/],
 ['الأطفال',/طفال|طفل|رضيع|وليد/],
 ['الغدة والأنسجة السطحية',/غد[هدة]|درقي|خصي|كيس الصفن|اربي|رخو|ثدي|لمفاوي|لعابي|(^|\s)(ال)?عين|inguinal|soft|thyroid|scrot|testi|breast/],
 ['الدوبلر والأوعية',/دوبلر|شريان|شرايين|وريد|اورده|دوالي|dvt|avf|carotid|doppler/],
 ['المفاصل والعضلات',/مفصل|مفاصل|عضل|وتر|اوتار|كتف|ركبه|msk/],
 ['الغدة والأنسجة السطحية',/رقبه|neck/],
 ['البطن والحوض',/بطن|حوض|كلي|كلوي|مثان|مسالك|بروستات|مبيض|مبايض|رحم|كبد|مرار|طحال|بنكرياس|زائده|abdom|pelvi|renal|kub/]];
function examSection(n){const t=String(n).toLowerCase().replace(/[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي');const r=EXAM_SECTIONS.find(s=>s[1].test(t));return r?r[0]:'أخرى'}
function examNodes(names){const m=new Map();names.forEach(n=>{const k=examSection(n);if(!m.has(k))m.set(k,[]);m.get(k).push(n)});const rest=m.get('أخرى');if(rest){m.delete('أخرى');m.set('أخرى',rest)}
 return [...m].map(([k,L])=>{const g=document.createElement('optgroup');g.label=k;L.forEach(n=>{const o=el('option',n);o.value=n;if(n===names[0])o.defaultSelected=true;g.append(o)});return g})}
"""
def one(b,a,c,n=1):
    assert b.count(a)==n,(b.count(a),a[:90]);return b.replace(a,c)
V=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).strftime('%Y%m%d%H%M%S')
for r in('doctor','secretary','writer'):
    for k in('','-karma'):
        f=T/f'{r}{k}-test.html';b=f.read_bytes().decode('utf-8');assert 'EXAM_SECTIONS' not in b
        b=one(b,"function refreshExamOptions(){",HELP+"function refreshExamOptions(){")
        b=one(b,"$(id).replaceChildren(...examCatalog.map(x=>{const o=el('option',x.name);o.value=x.name;return o}))","$(id).replaceChildren(...examNodes(examCatalog.map(x=>x.name)))")
        # edit windows
        b,n=re.subn(r"names\.forEach\(n=>\{const o=el\('option',n\);o\.value=n;s\.append\(o\)\}\)","s.append(...examNodes(names))",b);assert n==2,(f,n)
        # third exam and later
        b=one(b,"const opts=()=>[...$('exam').options].filter(o=>o.value&&o.value!=='__newexam__').map(o=>{const n=el('option',o.textContent);n.value=o.value;return n});","const opts=()=>examNodes(examCatalog.map(x=>x.name));")
        b=one(b,"select option,select optgroup{background-color:var(--paper);color:var(--ink)}","select option,select optgroup{background-color:var(--paper);color:var(--ink)}select optgroup{color:var(--brand);font-weight:800}select optgroup option{font-weight:400}")
        b,n=re.subn(r"var BUILD='\d*';",f"var BUILD='{V}';",b);assert n==1
        f.write_bytes(b.encode('utf-8'))
(T/'version.txt').write_text(V+'\n')
