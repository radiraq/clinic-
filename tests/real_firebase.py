"""Same scenarios against a real, separate Firebase project that holds invented data only.
Every host except Google's auth/database is blocked, and any request naming the live project is refused."""
import datetime, json, os, pathlib, random, re, subprocess, sys, urllib.request, urllib.error
LAB=json.loads(pathlib.Path(os.environ['LAB']).read_text());CFG=LAB['config'];IDS=LAB['ids'];PRJ=CFG['projectId'];LIVE='clinic-test-fallujah'
assert PRJ!=LIVE
H=pathlib.Path(__file__).resolve().parent
OKH=('firestore.googleapis.com','identitytoolkit.googleapis.com','securetoken.googleapis.com')
def tok(n):
    r=urllib.request.Request('https://securetoken.googleapis.com/v1/token?key='+CFG['apiKey'],data=('grant_type=refresh_token&refresh_token='+IDS[n]['refresh']).encode());d=json.load(urllib.request.urlopen(r));IDS[n]['id']=d['id_token'];return d['id_token']
for n in IDS:tok(n)
ROOT=f'projects/{PRJ}/databases/(default)/documents'
def enc(v):
    if v is None:return{'nullValue':None}
    if isinstance(v,bool):return{'booleanValue':v}
    if isinstance(v,int):return{'integerValue':str(v)}
    if isinstance(v,float):return{'doubleValue':v}
    if isinstance(v,str):return{'stringValue':v}
    if isinstance(v,list):return{'arrayValue':{'values':[enc(x) for x in v]}}
    return{'mapValue':{'fields':{k:enc(x) for k,x in v.items()}}}
def call(path,body=None,who='doc',method=None):
    r=urllib.request.Request('https://firestore.googleapis.com/v1/'+path,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Bearer '+IDS[who]['id'],'Content-Type':'application/json'},method=method)
    try:return 200,json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:return e.code,None
def commit(docs,who='doc'):return call(ROOT+':commit',{'writes':[{'update':{'name':ROOT+'/'+p,'fields':enc(d)['mapValue']['fields']}} for p,d in docs.items()]},who)[0]
SEED=json.loads(subprocess.check_output(['node','-e',"global.window={};global.BroadcastChannel=class{postMessage(){}};"+(H/'fake-firebase.js').read_text()+";console.log(JSON.stringify(window.__store));process.exit()"]))
def seed(lab,sfx):
    now=datetime.datetime.now(datetime.timezone.utc);dl=now-datetime.timedelta(minutes=5)-datetime.datetime(2026,12,28,15,25,tzinfo=datetime.timezone.utc)
    today=(now+datetime.timedelta(hours=3)).strftime('%Y-%m-%d')
    def fx(v):
        if isinstance(v,dict):return{k:fx(x) for k,x in v.items()}
        if isinstance(v,str):
            if v=='2026-12-28':return today
            if v=='الفلوجة' and sfx:return 'الكرمة'
            if re.fullmatch(r'2026-12-28T[\d:.]+Z',v):return (datetime.datetime.fromisoformat(v.replace('Z','+00:00'))+dl).strftime('%Y-%m-%dT%H:%M:%S.')+'000Z'
        return v
    d={k.replace('clinics/fallujah/',f'clinics/{lab}/'):fx(v) for k,v in SEED.items() if k.startswith('clinics/')}
    home='karma' if sfx else 'fallujah'
    for n,r in(('u1','secretary'),('u2','writer')):d['users/'+IDS[n]['uid']]={'username':r,'role':r,'clinic':home,'clinics':[lab,home],'active':True}
    assert commit(d)==200
def make(R,OLD,SFX):
    class G:
        def __init__(s,g,c):s.g=g;s.c=c;s.errs=[]
        def evaluate(s,e,*a):
            if e=='window.__off=true':s.c.set_offline(True);s.g.wait_for_timeout(300);return
            if e=='__online()':s.c.set_offline(False);s.g.wait_for_timeout(300);return
            return s.g.evaluate(e,*a)
    class W:
        def __init__(s,p):
            s.lab='t'+''.join(random.choices('abcdefghijkmnpqrstuvwxyz23456789',k=10));seed(s.lab,SFX);s.blocked=set();s.cut=False
            s.b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],proxy={'server':os.environ['HTTPS_PROXY'],'bypass':'demo.localhost'});s.pages=[]
        def route(s,r):
            u=r.request.url;h=u.split('/')[2] if '//' in u else ''
            if h in OKH:
                if s.cut:return r.abort()
                if LIVE in u or LIVE in (r.request.post_data or ''):s.blocked.add('LIVE');return r.abort()
                return r.continue_()
            if h!='demo.localhost':
                s.blocked.add(h);return r.abort()
            n=u.split('demo.localhost/')[1].split('?')[0];base=R
            if n.startswith('old/'):n=n[4:];base=OLD
            try:b=(base/n).read_text()
            except Exception:return r.fulfill(status=404,body='')
            if n.endswith('.html'):
                b,k=re.subn(r'FB_CONFIG=\{[^}]*\}',lambda m:'FB_CONFIG='+json.dumps(CFG),b);assert k==1
                b=re.sub(r"DOCTOR_UID='[^']*'","DOCTOR_UID='"+IDS['doc']['uid']+"'",b).replace('MIGRATE_MAIL=true','MIGRATE_MAIL=false').replace("'clinics',CLINIC_ID","'clinics','"+s.lab+"'").replace('radiraq.app.n8n.cloud','blocked.invalid')
                assert LIVE not in b,'live project name left in page'
            r.fulfill(body=b,content_type='text/html; charset=utf-8' if n.endswith('html') else 'application/javascript' if n.endswith('.js') else 'text/plain')
        def open(s,name,u):
            c=s.b.new_context(viewport={'width':390,'height':844},service_workers='block',timezone_id='Asia/Baghdad',locale='ar-IQ',base_url='http://demo.localhost');c.route('**/*',s.route);i=IDS[u];now=int(datetime.datetime.now().timestamp()*1000)
            au={'uid':i['uid'],'emailVerified':False,'isAnonymous':True,'providerData':[],'stsTokenManager':{'refreshToken':i['refresh'],'accessToken':i['id'],'expirationTime':now+3000000},'createdAt':str(now),'lastLoginAt':str(now),'apiKey':CFG['apiKey'],'appName':'[DEFAULT]'}
            c.add_init_script("if(!sessionStorage.seeded){sessionStorage.seeded=1;localStorage.setItem('firebase:authUser:%s:[DEFAULT]',%s)}"%(CFG['apiKey'],json.dumps(json.dumps(au))))
            g=c.new_page();w=G(g,c);g.on('pageerror',lambda e:w.errs.append(str(e)[:300]));g.on('console',lambda m:w.errs.append('SAVE '+m.text[:200]) if 'permission' in m.text.lower() else None);g.on('dialog',lambda d:d.accept())
            g.goto(f'http://demo.localhost/{name}{SFX}-test.html')
            g.wait_for_function("()=>typeof cloud!=='undefined'&&cloud.user&&cloud.loaded&&cloud.loaded.patients&&cloud.loaded.ledger&&S.patients.length>=10",timeout=45000);g.wait_for_timeout(1500);s.pages.append(w);return w
        def tick(s,ms=3000):
            if s.pages:s.pages[0].g.wait_for_timeout(max(ms,2500))
    return W
