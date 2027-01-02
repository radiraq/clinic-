"""Old-reports box, invented data. The REST calls are answered here; secretary requests for oldReports would be recorded."""
import json,sys,pathlib
sys.argv=[sys.argv[0]]+sys.argv[1:]
import types
src=(pathlib.Path(__file__).parent/'run.py').read_text();run=types.ModuleType('run');run.__file__=str(pathlib.Path(__file__).parent/'run.py');exec(src[:src.index('find=lambda')],run.__dict__)  # helpers only, not its scenarios
from playwright.sync_api import sync_playwright
SH=pathlib.Path('/home/claude/shots');SH.mkdir(exist_ok=True)
def rep(i,n,k,a,d,x,res):return dict(id=i,name=n,k3=k,age=a,day=d,exam=x,ref='د. طبيب تجريبي',result=res,file=f'2025/{i} تجربة.docx')
K5='مريضه تجريبيه خامسه';K6='مريض تجريبي سادس'
DB=[rep('a1','مريضة تجريبية خامسة',K5,51,'2025-11-10','DVT','No evidence of DVT.'),rep('a2','مريضه تجريبيه خامسه',K5,50,'2024-06-02','Abdomen','Mild fatty liver.'),rep('a3','مريضة تجريبية خامسة أحمد',K5,20,'2025-01-05','Thyroid','Normal study.'),rep('b1','مريض تجريبي سادس',K6,37,'2025-12-01','Scrotum','Left varicocele.')]
LINK={};SEEN=[]
enc=lambda d:{k:({'integerValue':str(v)} if isinstance(v,int) else {'stringValue':v}) for k,v in d.items() if k!='id'}
def api(who):
    def f(r):
        b=json.loads(r.request.post_data)
        if 'writes' in b:
            u=b['writes'][0]['update'];LINK[u['name'].split('/')[-1]]={k:v['stringValue'] for k,v in u['fields'].items()};return r.fulfill(json={})
        q=b['structuredQuery'];c=q['from'][0]['collectionId'];w=q['where']['fieldFilter'];SEEN.append((who,c));v=w['value']['stringValue'];fld=w['field']['fieldPath']
        src=DB if c=='oldReports' else [{k:x[k] for k in('id','name','k3','age','day','exam','ref')} for x in DB] if c=='oldVisits' else [dict(id=i,**d) for i,d in LINK.items()]
        r.fulfill(json=[{'document':{'name':'x/'+x['id'],'fields':enc(x)}} for x in src if x.get(fld)==v] or [{'readTime':'x'}])
    return f
ok=[]
def chk(t,c,info=''):ok.append(bool(c));print('✓' if c else '✗',t,info if not c else '')
with sync_playwright() as p:
    w=run.W(p)
    def go(r,u):
        g=w.open(r,u);g.route('https://firestore.googleapis.com/**',api(r));g.evaluate("cloud.user.getIdToken=async()=>'t'");w.tick(9000);w.tick(3000);return g
    d=go('doctor','doc');T=lambda g:g.evaluate("document.getElementById('orBox')?.hidden===false?document.getElementById('orBox').innerText:''")
    t=T(d);chk('قبل التأكيد: محتمل وبدون نتيجة','محتملة' in t and 'No evidence' not in t,t)
    d.screenshot(path=SH/'1.png')
    d.evaluate("document.querySelector('#orBox .or-a button').click()");g=d.locator('#orDlg');s=g.inner_text()
    chk('الثلاث تقارير بالنافذة وتنبيه العمر',g.locator('.or-c').count()==3 and '⚠ العمر ما يطابق' in s and 'اسم متشابه' in s,s);d.screenshot(path=SH/'2.png')
    g.locator('.or-c').nth(0).get_by_text('هذا تقريره').click();d.wait_for_timeout(300)
    g.locator('.or-c',has_text='أحمد').get_by_text('مو إله').click();d.wait_for_timeout(300)
    chk('المستبعد انطوى ويرجع',g.locator('details .or-c').count()==1 and g.locator('details').get_by_text('تراجع').count()==1)
    h=g.locator('a').first.get_attribute('href');chk('رابط Word للقراءة فقط',h.startswith('ms-word:ofv|u|https://d.docs.live.net/') and ' ' not in h,h)
    d.evaluate("document.getElementById('orDlg').close()");t=T(d);chk('بعد التأكيد: آخر تقرير مباشرة','آخر تقرير: 2025-11-10' in t and 'No evidence of DVT' in t and 'باقي التقارير (1)' in t,t);d.screenshot(path=SH/'3.png')
    k=go('writer','u2');t=T(k);chk('الكاتبة تشوف نفس التأكيد','No evidence of DVT' in t,t)
    s=go('secretary','u1');chk('السكرتيرة ما طلبت التقارير أبداً',{c for a,c in SEEN if a=='secretary'}=={'oldVisits'},SEEN)
    s.evaluate("document.querySelector('.or-btn').click()");t=s.locator('#orDlg').inner_text();chk('السكرتيرة: تاريخ وفحص بدون نتيجة',any(x in t for x in('2025-11-10','2025-12-01')) and not any(x['result'] in s.content() for x in DB),t);s.screenshot(path=SH/'4.png')
    chk('ماكو نسخة على الجهاز',not any(x['result'] in d.evaluate("JSON.stringify(localStorage)") for x in DB))
    for g in w.pages:chk('بدون أخطاء',not g.errs,g.errs);chk('ماكو تمدد بالعرض',g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"))
print(sum(ok),'/',len(ok));sys.exit(0 if all(ok) else 1)
