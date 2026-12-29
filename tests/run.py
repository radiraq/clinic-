#!/usr/bin/env python3
"""Isolated tests for the clinic screens: invented patients, no network, no real database.
usage: python3 tests/run.py [folder-with-screens] [suffix: '' or '-karma']"""
import datetime, json, os, pathlib, sys
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent
OLD=None  # folder with the previous version, for the mixed-version tests
R=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else H.parent/'test'); SFX=sys.argv[2] if len(sys.argv)>2 else ''
OLD=pathlib.Path(sys.argv[3]) if len(sys.argv)>3 else None
MOCK=(H/'fake-firebase.js').read_text()
if SFX: MOCK=MOCK.replace('fallujah/','karma/').replace("clinic:'fallujah'","clinic:'karma'").replace("C='الفلوجة'","C='الكرمة'")
def route(r):
    u=r.request.url
    if not u.startswith('http://demo.localhost/'): return r.abort()
    n=u.split('demo.localhost/')[1].split('?')[0]
    if n=='fb-bundle-test.js': return r.fulfill(body=MOCK,content_type='application/javascript')
    base=R
    if n.startswith('old/'):n=n[4:];base=OLD
    if n=='fb-bundle-test.js': return r.fulfill(body=MOCK,content_type='application/javascript')
    try:b=(base/n).read_bytes()
    except Exception:return r.fulfill(status=404,body='')
    r.fulfill(body=b,content_type='text/html; charset=utf-8' if n.endswith('html') else 'text/plain')
class W:
    def __init__(s,p):
        s.b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);s.c=s.b.new_context(viewport={'width':390,'height':844},service_workers='block',timezone_id='Asia/Baghdad',locale='ar-IQ');s.c.route('**/*',route);s.pages=[]
    def open(s,name,u):
        g=s.c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)[:300]));g.add_init_script(f"window.__U='{u}'")
        g.clock.install(time=datetime.datetime(2026,12,28,15,30,tzinfo=datetime.timezone.utc));g.goto(f'http://demo.localhost/{name}{SFX}-test.html');s.pages.append(g);s.tick(4000);return g
    def tick(s,ms=3000):
        for _ in range(4):
            for g in s.pages:g.clock.run_for(ms//4);g.wait_for_timeout(50)
if os.environ.get('LAB'):
    sys.path.insert(0,str(H));import real_firebase;W=real_firebase.make(R,OLD,SFX)
REG="""a=>{document.querySelector('#nav [data-page=registration]').click();document.getElementById('name').value=a[0];document.getElementById('age').value=30;if(a[1])document.getElementById('phone').value=a[1];const f=document.getElementById('patientForm');for(let i=0;i<(a[2]||1);i++)f.requestSubmit()}"""
ED="""a=>{editPatient(S.patients.find(p=>p.no===a[0]));const d=document.getElementById('editDlg');[...d.querySelectorAll('label')].find(l=>l.textContent.includes('السعر (ألف)')).querySelector('input').value=a[1];[...d.querySelectorAll('button')].find(b=>b.textContent.includes('حفظ')).click()}"""
ASK="""v=>{const d=document.getElementById('askDlg');if(!d||!d.open)return null;const t=d.querySelector('h2').textContent,i=d.querySelector('input');if(v===false){[...d.querySelectorAll('button')].pop().click();return t}if(i)i.value=v;d.querySelector('button.primary').click();return t}"""
find=lambda g,n:g.evaluate("n=>S.patients.filter(p=>p.name.includes(n)).map(p=>[p.no,p.status,p.paid])",n)
led=lambda g,i:g.evaluate("i=>S.ledger.filter(l=>l.patientId===i).map(l=>[l.amount,l.reason,!!l.afterClose])",i)
INS="()=>S.patients.filter(p=>p.status==='داخل الفحص').map(p=>p.no)"
TESTS={}
def test(t):
    def d(f):TESTS[t]=f;return f
    return d
@test('جهازين يسجلون سوا: دور مختلف')
def a(w):
    s=w.open('secretary','u1');k=w.open('writer','u2');s.evaluate(REG,['جهاز أول']);k.evaluate(REG,['جهاز ثاني']);w.tick(12000)
    x=find(s,'جهاز');y=find(k,'جهاز');v=[g.evaluate("()=>{const e=document.getElementById('v62note');return !!e&&e.checkVisibility()&&e.getBoundingClientRect().height>40&&e.getBoundingClientRect().top>=0}") for g in(s,k)];return len({q[0] for q in x})==2 and sorted(x)==sorted(y) and (any(v) or not any(g.evaluate("()=>S.patients.some(p=>p.oldNo)") for g in(s,k))),[x,v]
@test('تسجيل بدون نت ثم رجوعه: دور مختلف وما ضاع أحد')
def b(w):
    s=w.open('secretary','u1');k=w.open('writer','u2');s.evaluate("window.__off=true");s.evaluate(REG,['نت مقطوع']);w.tick();k.evaluate(REG,['نت شغال']);w.tick();s.evaluate("__online()");w.tick(12000);x=find(k,'نت');return len(x)==2 and len({q[0] for q in x})==2 and any(q.evaluate("()=>{const e=document.getElementById('v62note');return !!e&&e.checkVisibility()&&e.getBoundingClientRect().height>40&&e.getBoundingClientRect().top>=0}") for q in(s,k)),x
@test('ثلاث أجهزة و30 تسجيل: كل الأدوار مختلفة')
def c(w):
    g=[w.open('secretary','u1'),w.open('writer','u2'),w.open('doctor','doc')]
    for r in range(10):
        for i,q in enumerate(g):q.evaluate(REG,[f'حمل {r}-{i}'])
        w.tick(2000)
    w.tick(30000);n=[q.evaluate("()=>S.patients.filter(p=>p.name.startsWith('حمل')).map(p=>p.no)") for q in g];return all(len(x)==30 and len(set(x))==30 for x in n) and sorted(n[0])==sorted(n[1])==sorted(n[2]),[len(x) for x in n]+[len(set(n[0]))]
@test('نفس المريض مرتين: يسأل، والرفض ما يسجل')
def d(w):
    s=w.open('secretary','u1');s.evaluate(REG,['مكرر واحد','07701112223']);w.tick();s.evaluate(REG,['مكرر واحد','07701112223']);w.tick();t=s.evaluate(ASK,False);w.tick();return bool(t) and len(find(s,'مكرر'))==1,[t,find(s,'مكرر')]
@test('نفس المريض مرتين: الموافقة تسجله')
def e(w):
    s=w.open('secretary','u1');s.evaluate(REG,['مكرر واحد']);w.tick();s.evaluate(REG,['مكرر واحد']);w.tick();s.evaluate(ASK,'x');w.tick(9000);x=find(s,'مكرر');return len(x)==2 and len({q[0] for q in x})==2,x
@test('تنزيل السعر بعد القبض: يطلب سبب ويوصل للدكتور')
def f(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');s.evaluate(ED,[1,'0']);w.tick();t=s.evaluate(ASK,'فحص غلط');w.tick();l=led(s,'p0');m=doc.evaluate("()=>S.messages.map(m=>m.text).find(t=>t.includes('إرجاع'))||''");return bool(t) and any(q[0]==-20000 and 'فحص غلط' in q[1] for q in l) and 'فحص غلط' in m,[t,l,m]
@test('تنزيل السعر بدون سبب: ما يصير شي')
def g(w):
    s=w.open('secretary','u1');s.evaluate(ED,[1,'0']);w.tick();s.evaluate(ASK,False);w.tick();l=led(s,'p0');return len(l)==1,l
@test('زيادة السعر: تشتغل بدون سؤال')
def h(w):
    s=w.open('secretary','u1');s.evaluate(ED,[1,'25']);w.tick();l=led(s,'p0');return [q[0] for q in l]==[20000,5000],l
@test('حركة بعد الإغلاق: تنعلّم ويطلع تنبيه للدكتور')
def i(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');doc.evaluate("()=>{S.closes.push({at:stamp(),clinic:clinic(),expected:net(),counted:net(),note:''});save()}");w.tick();s.evaluate(REG,['بعد الإغلاق']);w.tick(5000);doc.evaluate("document.querySelector('#nav [data-page=cash]').click()");w.tick(4000)
    m=s.evaluate("()=>S.ledger.filter(l=>l.reason.includes('بعد الإغلاق')).map(l=>!!l.afterClose)");t=doc.evaluate("()=>(e=>e&&e.getBoundingClientRect().height>20&&e.checkVisibility()?e.textContent:'')(document.getElementById('v62late'))");return m==[True] and '1 حركة' in t,[m,t]
@test('أمر إيقاف الدخول ما يضيع من جهاز راجع')
def j(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');s.evaluate("window.__off=true");s.evaluate("()=>{S.nextPatient[clinic()]='p7';save()}");doc.evaluate("()=>{S.paused[clinic()]=true;save()}");w.tick();s.evaluate("__online()");w.tick();x=doc.evaluate("()=>[S.paused[clinic()],S.nextPatient[clinic()]]");return x==[True,'p7'],x
@test('مريضين داخل الفحص: تنبيه وزر يحلها')
def k(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');s.evaluate("()=>transition(S.patients.find(p=>p.status==='داخل الفحص'),'مكتمل')");w.tick();s.evaluate("window.__off=true");s.evaluate("()=>transition(S.patients.find(p=>p.no===6),'داخل الفحص')");doc.evaluate("()=>transition(S.patients.find(p=>p.no===7),'داخل الفحص')");w.tick();s.evaluate("__online()");w.tick(5000)
    v=[q.evaluate("()=>(e=>!!e&&e.getBoundingClientRect().height>20&&e.checkVisibility())(document.getElementById('v62two'))") for q in(s,doc)];
    if v[1]:doc.evaluate("()=>document.querySelectorAll('#v62two button')[1].click()");w.tick(5000)
    z=doc.evaluate(INS);return v==[True,True] and len(z)==1 and not doc.evaluate("()=>(e=>!!e&&e.getBoundingClientRect().height>20&&e.checkVisibility())(document.getElementById('v62two'))"),[v,z]
@test('إلغاء من جهازين: إرجاع مرة وحدة')
def l(w):
    C="()=>{cancel(S.patients.find(p=>p.no===6));const d=document.getElementById('askDlg');d.querySelector('input').value='سبب';d.querySelector('button.primary').click()}"
    s=w.open('secretary','u1');q=w.open('writer','u2');s.evaluate("window.__off=true");s.evaluate(C);q.evaluate(C);w.tick();s.evaluate("__online()");w.tick(8000);x=[r[0] for r in led(s,'p5')];return x==[25000,-25000],x
@test('ضغط مزدوج على التسجيل: مرة وحدة')
def m(w):
    s=w.open('secretary','u1');s.evaluate(REG,['مزدوج','',2]);w.tick();x=find(s,'مزدوج');return len(x)==1,x
@test('الخروج ممنوع وأكو تسجيل ما انرفع')
def n(w):
    s=w.open('secretary','u1');s.evaluate("()=>{cloud.pending={patients:2}}");s.evaluate("()=>{window.__o=0;FB.signOut=()=>{window.__o=1}}");s.evaluate("()=>{window.__safeLogout&&window.__safeLogout()}");w.tick(500);t=s.evaluate("()=>document.getElementById('askDlg')?.textContent||''");return 'ما ينفع الخروج' in t,t[:80]
@test('مجموع الحركات يساوي الصافي والصفحات بدون أخطاء')
def o(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');q=w.open('writer','u2');s.evaluate(REG,['حساب']);w.tick(4000);x=[g.evaluate("()=>[net(),S.ledger.reduce((a,l)=>a+l.amount,0)]") for g in w.pages];return all(p[0]==p[1] for p in x) and x[0]==x[1]==x[2],x
@test('إدخال مريض ثاني والأول بعده داخل: ممنوع')
def q1(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');a0=doc.evaluate(INS);s.evaluate("()=>transition(S.patients.find(p=>p.no===7),'داخل الفحص')");w.tick();doc.evaluate("()=>transition(S.patients.find(p=>p.no===7),'داخل الفحص')");w.tick();z=doc.evaluate(INS);return len(a0)==1 and z==a0,[a0,z]
@test('تنزيل السعر من جهازين والنت مقطوع: الصندوق يطابق المدفوع')
def q2(w):
    s=w.open('secretary','u1');q=w.open('writer','u2');s.evaluate("window.__off=true")
    for g in(s,q):
        g.evaluate(ED,[6,'10']);w.tick(1000);g.evaluate(ASK,'غلط بالسعر');w.tick(1000)
    s.evaluate("__online()");w.tick(9000);l=led(s,'p5');pd=s.evaluate("()=>S.patients.find(p=>p.no===6).paid");return sum(r[0] for r in l)==pd==10000,[l,pd]
@test('إغلاق متزامن مع تسجيل بدون نت: الحركة ما تضيع وتبين للدكتور')
def q3(w):
    s=w.open('secretary','u1');doc=w.open('doctor','doc');s.evaluate("window.__off=true");s.evaluate(REG,['متأخر الوصول']);w.tick(2000);doc.evaluate("()=>{S.closes.push({at:stamp(),clinic:clinic(),expected:net(),counted:net(),note:''});save()}");w.tick(2000);s.evaluate("__online()");w.tick(6000);doc.evaluate("document.querySelector('#nav [data-page=cash]').click()");w.tick(4000)
    m=doc.evaluate("()=>S.ledger.filter(l=>l.reason.includes('متأخر')).length");n=doc.evaluate("()=>net()-S.closes[S.closes.length-1].expected");t=doc.evaluate("()=>(e=>e&&e.getBoundingClientRect().height>20&&e.checkVisibility()?e.textContent:'')(document.getElementById('v62late'))");return m==1 and bool(t),[m,n,t]
@test('إغلاق أمس ما يعلّم حركات اليوم')
def q4(w):
    s=w.open('doctor','doc');s.evaluate("()=>{S.closes.push({at:'2026-12-27T20:00:00.000Z',clinic:clinic(),expected:0,counted:0,note:''})}");s.evaluate(REG,['يوم جديد']);w.tick();m=s.evaluate("()=>S.ledger.filter(l=>l.reason.includes('يوم جديد')).map(l=>!!l.afterClose)");return m==[False],m
if OLD:
    @test('نسخة قديمة وجديدة سوا: نفس البيانات والفلوس')
    def q5(w):
        s=w.open('secretary','u1');k=w.open('old/writer','u2');s.evaluate(REG,['خليط جديد']);k.evaluate(REG,['خليط قديم']);w.tick(40000);x=find(s,'خليط');y=find(k,'خليط');n=[g.evaluate("()=>net()") for g in(s,k)];return sorted(x)==sorted(y) and len({q[0] for q in x})==2 and n[0]==n[1],[x,y,n]
    @test('رجوع للنسخة القديمة: ما يضيع مريض ولا فلوس')
    def q6(w):
        s=w.open('secretary','u1');k=w.open('writer','u2');dc=w.open('doctor','doc');s.evaluate(REG,['قبل الرجوع']);k.evaluate(REG,['قبل الرجوع ب']);w.tick(9000);dc.evaluate("()=>{S.closes.push({at:stamp(),clinic:clinic(),expected:net(),counted:net(),note:''});save()}");w.tick();s.evaluate(REG,['حركة متأخرة']);w.tick();n=s.evaluate("()=>[S.patients.length,net()]")
        o=w.open('old/secretary','u1');w.tick(5000);m=o.evaluate("()=>[S.patients.length,net()]");o.evaluate(REG,['بعد الرجوع']);w.tick(5000);z=o.evaluate("()=>[S.patients.length,net()]");return n==m and z==[n[0]+1,n[1]+20000],[n,m,z]
if os.environ.get('LAB'):
    @test('تحديث الصفحة والنت مقطوع: التسجيل المعلق يوصل')
    def r1(w):
        s=w.open('secretary','u1');doc=w.open('doctor','doc');s.evaluate('window.__off=true');s.evaluate(REG,['معلق ينتظر']);w.tick(3000);b=find(doc,'معلق');w.cut=True;s.c.set_offline(False);s.g.reload();w.tick(4000);w.cut=False;w.tick(25000);x=find(doc,'معلق');n=doc.evaluate("()=>S.ledger.filter(l=>l.reason.includes('معلق')).length");return b==[] and len(x)==1 and n==1,[b,x,n]
    if OLD:
        @test('رجوع للنسخة القديمة وأكو تسجيل معلق: يوصل وما يتكرر')
        def r2(w):
            s=w.open('secretary','u1');doc=w.open('doctor','doc');s.evaluate('window.__off=true');s.evaluate(REG,['معلق رجوع']);w.tick(3000);b=find(doc,'معلق');w.cut=True;s.c.set_offline(False);s.g.goto('http://demo.localhost/old/secretary%s-test.html'%SFX);w.tick(4000);w.cut=False;w.tick(25000);x=find(doc,'معلق');n=doc.evaluate("()=>S.ledger.filter(l=>l.reason.includes('معلق')).length");return b==[] and len(x)==1 and n==1,[b,x,n]
    @test('الخروج يمسح نسخة المرضى من الجهاز')
    def r3(w):
        s=w.open('secretary','u1');D="async()=>(await indexedDB.databases()).map(d=>d.name).filter(n=>n.startsWith('firestore/'))"
        a0=s.evaluate(D);s.evaluate("()=>{window.__safeLogout()}");w.tick(9000)
        J="""async()=>{const o=[];for(const d of await indexedDB.databases()){if(!d.name.startsWith('firestore/'))continue;const h=await new Promise((r,j)=>{const q=indexedDB.open(d.name);q.onsuccess=()=>r(q.result);q.onerror=()=>r(null)});if(!h)continue;for(const n of h.objectStoreNames){const v=await new Promise(r=>{const q=h.transaction(n).objectStore(n).getAll();q.onsuccess=()=>r(q.result);q.onerror=()=>r([])});if(JSON.stringify(v).includes('مريض تجريبي'))o.push(n)}h.close()}return [o,!!(typeof cloud!=='undefined'&&cloud.user),document.body.innerText.includes('مريض تجريبي')]}"""
        z=s.evaluate(J);return bool(a0) and z==[[],False,False],[a0,z]
    @test('الصلاحيات الحالية: غريب ما يشوف، والحذف ممنوع')
    def r4(w):
        c=real_firebase.call;R0=real_firebase.ROOT+'/clinics/'+w.lab;o=[c(R0+'/patients/p0',who='out')[0],c(R0+'/patients/p0',who='u1',method='DELETE')[0],c(R0+'/ledger/pay-p0',who='doc',method='DELETE')[0],c(real_firebase.ROOT+'/users/'+real_firebase.IDS['u2']['uid'],who='u1')[0]];return o==[403]*4,o
    @test('الصلاحيات الجديدة: الموظف ما يغير فلوس ولا تدقيق ولا إغلاق')
    def r5(w):
        F=real_firebase;P='clinics/'+w.lab+'/';D=F.SEED['clinics/fallujah/ledger/pay-p0'];day=F.call(F.ROOT+'/'+P+'ledger/pay-p0')[1]['fields']['day']['stringValue'];d=dict(D,day=day,clinic='الكرمة' if SFX else 'الفلوجة')
        E=dict(F.SEED['clinics/fallujah/ledger/e0'],day=day,clinic=d['clinic']);C=lambda p,v,who='u1':F.commit({P+p:v},who)
        assert C('ledger/old1',dict(E,day='2026-11-20'),'doc')==200 and C('reports/2026-11-20',{'day':'2026-11-20','net':9},'doc')==200
        E['day']=day;assert C('audit/a1',{'at':'x','text':'أصل','day':day})==200
        o={'تغيير مبلغ':C('ledger/pay-p0',dict(d,amount=5000)),'تحويل لمريض ثاني':C('ledger/pay-p0',dict(d,patientId='p1')),'نقل ليوم ثاني':C('ledger/pay-p0',dict(d,day='2026-01-01')),'مبلغ من الكاتبة':C('ledger/pay-p0',dict(d,amount=0),'u2'),'مصروف يصير موجب':C('ledger/e0',dict(E,amount=90000)),'تعديل تدقيق':C('audit/a1',{'at':'x','text':'مغير','day':day}),'تعديل تدقيق من الدكتور':C('audit/a1',{'at':'x','text':'مغير','day':day},'doc'),'إخفاء قبض من الصندوق':C('ledger/pay-p0',dict(d,src='doctor')),'قبض يصير مصروف':C('ledger/pay-p0',{k:v for k,v in dict(d,amount=-20000).items() if k!='patientId'}),'حذف رقم المريض بس':C('ledger/pay-p0',{k:v for k,v in d.items() if k!='patientId'}),'تغيير عنوان القبض':C('ledger/pay-p0',dict(d,label='مصروف')),'إضافة حركة مخفية':C('ledger/h1',dict(d,src='doctor')),'إضافة موجبة مخفية':C('ledger/h2',{k:v for k,v in dict(d,src='doctor').items() if k!='patientId'}),'مصروف قديم':C('ledger/old1',dict(E,amount=0,day='2026-11-20')),'تقرير قديم':C('reports/2026-11-20',{'day':'2026-11-20','net':1}),'إغلاق من سكرتيرة':C('closes/c1',{'at':'x','day':day}),'غريب يكتب':C('ledger/zz',d,'out')}
        k={'نفس الحركة مرة ثانية':C('ledger/pay-p0',dict(d,at='y',by='غيرها')),'تعديل مصروف اليوم':C('ledger/e0',dict(E,amount=-9000)),'مصروف ويا مصدره':C('ledger/e0',dict(E,amount=-8000,src='box')),'مصروف دفعه الدكتور':C('ledger/e9',dict(E,src='doctor',amount=-5000)),'تغيير منو دفع المصروف':C('ledger/e9',dict(E,src='box',amount=-5000)),'تقرير اليوم':C('reports/'+day,{'day':day,'net':2}),'إلغاء مصروف':C('ledger/e0',dict(E,amount=0)),'قبض جديد':C('ledger/n1',dict(d,_id='n1',id='n1')),'إغلاق من الدكتور':C('closes/c1',{'at':'x','day':day},'doc'),'نفس التدقيق':C('audit/a1',{'at':'x','text':'أصل','day':day})}
        bad=[n for n,v in o.items() if v!=403]+[n for n,v in k.items() if v!=200];return not bad,bad
    @test('السكرتيرة تضيف مصروف دفعه الدكتور من الشاشة')
    def r6(w):
        s=w.open('secretary','u1');doc=w.open('doctor','doc');g=s.g;g.evaluate("document.querySelector('#nav [data-page=expenses]').click()");w.tick()
        B="t=>{const v=e=>e.offsetParent!==null;const b=[...document.querySelectorAll('dialog[open] button,button')].filter(b=>v(b)&&b.textContent.includes(t));if(!b.length)return false;b[0].click();return true}"
        D="t=>{const b=[...document.querySelectorAll('dialog[open] button')].filter(b=>b.textContent.includes(t));if(!b.length)return [...document.querySelectorAll('dialog[open] button')].map(b=>b.textContent).join('|')||'no dialog';b[0].click();return true}"
        L="()=>S.ledger.filter(l=>!l.patientId&&!['e0','e1'].includes(l.id)).map(l=>[l.amount,l.src])"
        o=[g.evaluate(B,'مصروف جديد')];w.tick();g.fill('#xAmt','7');o+=[g.evaluate(D,'ماء'),g.evaluate(D,'الدكتور دفعها')];b=g.evaluate("()=>[...document.querySelectorAll('dialog[open] button')].map(b=>b.textContent+(b.className?'['+b.className+']':'')).join('|')");o.append(g.evaluate("()=>{const b=[...document.querySelectorAll('dialog[open] button.primary')].filter(b=>b.offsetParent).pop();if(!b)return false;b.click();return true}"));w.tick(5000);z=doc.evaluate(L)
        return o==[True]*4 and z==[[-7000,'doctor']],[o,z,b[:500]]
bad=0
with sync_playwright() as p:
    for t,fn in TESTS.items():
        if os.environ.get('ONLY') and os.environ['ONLY'] not in t:continue
        w=W(p)
        try:ok,info=fn(w)
        except Exception as e:ok,info=False,'EXC '+str(e)[:160]
        er=[x for g in w.pages for x in g.errs];ok=ok and not er;bad+=not ok
        print(('✓' if ok else '✗'),t,'' if ok else json.dumps(info,ensure_ascii=False)[:330],er or '',flush=True);w.b.close()
print('فشل:',bad,'من',len(TESTS));sys.exit(bool(bad))
