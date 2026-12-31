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
 ['الثدي',/ثدي|breast/],
 ['الرقبة والغدد',/غد[هدة]|درقي|نكف|لعابي|لمفاوي|^\s*(سونار |فحص )?(ال)?رقبه|thyroid|parotid|neck/],
 ['الأنسجة السطحية والخصية',/خصي|صفن|اربي|رخو|(^|\s)(ال)?عين|ing?[uq]u?inal|inquinal|soft|scrot|testi/],
 ['دوبلر — شرايين وأوردة وAVF',/avf|(شريان|شرايين|arter).*(وريد|اورده|vein)|(وريد|اورده|vein).*(شريان|شرايين|arter)/],
 ['دوبلر — الشرايين',/شريان|شرايين|carotid|arter/],
 ['دوبلر — الأوردة وDVT والدوالي',/وريد|اورده|دوالي|dvt|vein|venous/],
 ['دوبلر — أخرى',/دوبلر|doppler/],
 ['المفاصل والعضلات',/مفصل|مفاصل|عضل|وتر|اوتار|كتف|ركبه|ورك|msk/],
 ['البطن والحوض',/بطن|حوض|كلي|كلوي|مثان|مسالك|بروستات|مبيض|مبايض|رحم|كبد|مرار|طحال|بنكرياس|زائده|فتق|abdom|pelvi|renal|kub|hernia/]];
function examSection(n){const t=String(n).toLowerCase().replace(/[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي');const r=EXAM_SECTIONS.find(s=>s[1].test(t));return r?r[0]:'أخرى'}
const EXAM_SECTION_ORDER=['البطن والحوض','الرقبة والغدد','الثدي','الأنسجة السطحية والخصية','دوبلر — الشرايين','دوبلر — الأوردة وDVT والدوالي','دوبلر — شرايين وأوردة وAVF','دوبلر — أخرى','الحمل والجنين','الأطفال','المفاصل والعضلات','الخزع','الأشعة والرنين والمفراس','أخرى'];
function examNodes(names){const m=new Map(EXAM_SECTION_ORDER.map(k=>[k,[]]));names.forEach(n=>m.get(examSection(n)).push(n));
 return [...m].filter(([,L])=>L.length).map(([k,L])=>{const g=document.createElement('optgroup');g.label=k;L.forEach(n=>{const o=el('option',n);o.value=n;if(n===names[0])o.defaultSelected=true;g.append(o)});return g})}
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
        if r!='secretary':  # the doctor's settings list: same sections, and a delete button on each line
            b=one(b,"root.replaceChildren();examCatalog.forEach((x,index)=>{const tr=el('tr');","root.replaceChildren();let sec='';examCatalog.map((x,index)=>[x,index,EXAM_SECTION_ORDER.indexOf(examSection(x.name))]).sort((p,q)=>p[2]-q[2]||p[1]-q[1]).forEach(([x,index,o])=>{const k=EXAM_SECTION_ORDER[o];if(k!==sec){sec=k;const h=el('tr',undefined,'cat-sec'),c=el('td',k);c.colSpan=4;h.append(c);root.append(h)}const tr=el('tr');")
            b=one(b,"ed.title='تعديل';sum.append(ed);","ed.title='تعديل';const del=b('🗑',()=>tr.querySelector('td:last-child button:last-of-type').click());del.title='حذف';del.setAttribute('aria-label','حذف '+name);sum.append(ed,del);")
            b=one(b,"!tr.dataset.n.toLowerCase().includes(s)))}","!tr.dataset.n.toLowerCase().includes(s)));document.querySelectorAll('#catalogRows tr.cat-sec').forEach(h=>h.classList.toggle('cat-off',!!s))}")
            b=one(b,'<style id="v63css">','<style id="v64css">#catalogRows tr.cat-sec{display:block!important;background:transparent!important;border:0!important;box-shadow:none!important;margin:14px 0 2px!important;padding:0!important}#catalogRows tr.cat-sec>td{display:block!important;color:var(--brand);font-weight:800;font-size:15px;padding:0 4px!important;border:0!important}#catalogRows tr.cat-sec.cat-off{display:none!important}</style><style id="v63css">')
        b,n=re.subn(r"var BUILD='\d*';",f"var BUILD='{V}';",b);assert n==1
        f.write_bytes(b.encode('utf-8'))
(T/'version.txt').write_text(V+'\n')
