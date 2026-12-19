"""v55 — tidy the secretary waiting list (advisory board + designer review, 19/12/2026).

* «📤 أرسل رابط الحجز» becomes a small WhatsApp icon button (same action, same message,
  same audit line). Sent today = grey icon with a small ✓.
* Card action row stays on one line (main button first, then small icons, ⋯ last).
* Mobile: the «📅 الأسبوع» button is a small square instead of a wide empty bar.
Applies to every screen that has the link button (secretary + writer, Fallujah + Al-Karma).
Writer phone view: quick tiles 3+3 (shorter), card actions on one line (main wide,
the rest icons; ⏱ تأجيل, ✕ إلغاء and ⧉ نسخ keep a small word under the icon).
usage: python3 tools/patch-v55-wa-icon.py file.html [...]
"""
import sys

WA_PATH = ('M16.04 3C9.4 3 4 8.4 4 15.04c0 2.12.55 4.19 1.6 6.02L4 28l7.1-1.56a12 12 0 0 0 4.94 1.06h.01'
           'C22.68 27.5 28 22.1 28 15.47 28 8.84 22.68 3 16.04 3zm0 22.1h-.01a9.98 9.98 0 0 1-5.08-1.39l-.36-.22'
           '-4.22.93.95-4.11-.24-.38a9.97 9.97 0 0 1-1.53-5.33C5.55 9.6 10.25 5 16.05 5 21.8 5 26 9.7 26 15.47'
           'c0 5.76-4.2 9.63-9.96 9.63zm5.46-7.45c-.3-.15-1.77-.87-2.04-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97'
           '-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13'
           '-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.62-.92-2.22-.24-.58-.49'
           '-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1'
           ' 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.23 1.36.2 1.87.12.57-.08 1.77-.72 2.02-1.42.25-.7.25-1.3.17'
           '-1.42-.07-.12-.27-.2-.57-.35z')

BLOCK = r"""<style id="v55css">
#rows td:last-child button.wa-link-btn.wa-ico,#rows td:last-child button.wa-link-btn.wa-ico:not(.sent){position:relative;width:40px;min-width:40px!important;max-width:40px;height:40px;min-height:40px;padding:0!important;display:inline-flex;align-items:center;justify-content:center;background:transparent!important;border:1px solid #25d36655!important;border-radius:10px;color:#25d366!important;flex:0 0 40px!important}
#rows td:last-child button.wa-link-btn.wa-ico:hover{background:#25d3661a!important}
#rows td:last-child button.wa-link-btn.wa-ico svg{width:22px;height:22px;fill:currentColor;display:block}
#rows td:last-child button.wa-link-btn.wa-ico.sent{color:#7c8a9c!important;border-color:#94a3b844!important}
#rows td:last-child button.wa-link-btn.wa-ico .wa-ok{position:absolute;bottom:-4px;left:-4px;width:16px;height:16px;border-radius:50%;background:#1f9d55;color:#fff;font-size:10px;line-height:16px;font-weight:800;text-align:center}
#rows td:last-child button.wa-link-btn.wa-ico .m-long{display:none}
@media(min-width:761px){#rows tr[data-id]>td:last-child{white-space:nowrap}}
@media(max-width:600px){#weekBtn.week-btn{flex:0 0 44px!important;width:44px;min-width:44px;max-width:44px;padding:0;height:38px;display:inline-flex;align-items:center;justify-content:center}}
@media(max-width:760px){header .tools{grid-template-columns:1fr 1fr 44px!important}
 #compactDoctorAlert{grid-column:2/4!important}
 header .tools .compact-next{grid-column:1/3!important}
 header .tools #weekBtn{grid-column:3!important;grid-row:2!important;width:44px;min-width:44px;max-width:44px;padding:0;height:38px;display:inline-flex;align-items:center;justify-content:center;align-self:center}
 header .tools #weekBtn span{display:none}}
</style>
<script id="v55js">
(function(){
 // «أرسل رابط الحجز» as a small WhatsApp icon. The click handler from v30 is untouched.
 const NS='http://www.w3.org/2000/svg',D='__WA__';
 function ico(){const s=document.createElementNS(NS,'svg');s.setAttribute('viewBox','0 0 32 32');s.setAttribute('aria-hidden','true');const p=document.createElementNS(NS,'path');p.setAttribute('d',D);s.append(p);return s}
 function tidy(){document.querySelectorAll('#rows .wa-link-btn:not(.wa-ico)').forEach(b=>{const sent=b.classList.contains('sent');
  const t=sent?'تم إرسال رابط الحجز اليوم — اضغطي لإرساله مرة ثانية':'أرسلي رابط الحجز للمريض بالواتساب';
  b.classList.add('wa-ico');b.title=t;b.setAttribute('aria-label',t);
  const kids=[ico(),el('span','','m-long')];if(sent){const k=el('span','✓','wa-ok');kids.push(k)}b.replaceChildren(...kids)})}
 const _r=render;render=function(){const r=_r.apply(this,arguments);try{tidy()}catch(e){console.error('v55',e)}return r};
 try{tidy()}catch(e){}
})();
</script>
""".replace('__WA__', WA_PATH)

for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read()
    if 'id="v55js"' in s:
        print('skip', f); continue
    if 'wa-link-btn' not in s or "'📤 أرسل رابط الحجز'" not in s:
        print('no link button, skip', f); continue
    i = s.rfind('</body>')
    assert i > 0, f
    s = s[:i] + BLOCK + s[i:]
    open(f, 'w', encoding='utf-8').write(s)
    print('ok', f)

# ---- writer screen (Dr. asked: «اقصد الكاتبة»): calmer phone cards ----
WRITER = r"""<style id="v55wcss">
#rows tr[data-id] .cp-both>.w-short{display:none}
@media(max-width:760px){
 body[data-page] .overview-bar .doctor-quick #quick{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:6px!important}
 body[data-page] .overview-bar .doctor-quick #quick>button{min-height:52px!important;padding:5px 2px!important}
 body[data-page] .overview-bar .doctor-quick #quick>button svg{width:22px!important;height:22px!important}
 #rows tr[data-id]>td:last-child{display:flex!important;flex-wrap:nowrap!important;gap:6px!important;align-items:stretch}
 #rows tr[data-id]>td:last-child>button{margin:0!important}
 #rows tr[data-id]>td:last-child>:is(.b-in,.b-done,.b-arrive){flex:1 1 auto!important;min-width:0!important;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:800}
 #rows tr[data-id]>td:last-child>button:not(.b-in):not(.b-done):not(.b-arrive){flex:0 0 40px!important;width:40px;min-width:40px!important;padding:0!important;height:44px;min-height:44px;font-size:16px!important}
 #rows tr[data-id]>td:last-child>button:is(.b-defer,.b-cancel,.b-back,.b-undo,.b-undone,.cp-both){flex:0 0 46px!important;width:46px;min-width:46px!important;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:1px;line-height:1.1}
 #rows tr[data-id] .w-word{font-size:10px;font-weight:700;white-space:nowrap}
 #rows tr[data-id] .cp-both>span:not(.w-short){display:none}
 #rows tr[data-id] .cp-both>small{order:-1;font-size:16px}
 #rows tr[data-id] .cp-both>.w-short{display:inline;font-size:10px;font-weight:700}
}
</style>
<script id="v55wjs">
(function(){
 // Phone: one action line — main button wide, the rest icons (full words stay in title/aria-label).
 const MAIN='.b-in,.b-done,.b-arrive,.wa-link-btn,.cp-both,.edit-mini';
 function tidy(){document.querySelectorAll('#rows tr[data-id]>td:last-child').forEach(td=>{
  td.querySelectorAll(':scope>button').forEach(b=>{if(b.matches(MAIN)||b.dataset.w55)return;const t=b.textContent.trim(),i=t.indexOf(' ');b.dataset.w55='1';if(i<1)return;if(!b.title)b.title=t;if(!b.getAttribute('aria-label'))b.setAttribute('aria-label',t);b.replaceChildren(document.createTextNode(t.slice(0,i)),el('span',' '+t.slice(i+1),'w-word'))});
  const c=td.querySelector(':scope>.cp-both');if(c&&!c.querySelector('.w-short'))c.insertBefore(el('span','نسخ','w-short'),c.querySelector('small'))})}
 const _r=render;render=function(){const r=_r.apply(this,arguments);try{tidy()}catch(e){console.error('v55w',e)}return r};
 try{tidy()}catch(e){}
})();
</script>
"""

for f in sys.argv[1:]:
    if 'writer' not in f:
        continue
    s = open(f, encoding='utf-8').read()
    if 'id="v55wjs"' in s:
        print('skip writer', f); continue
    i = s.rfind('</body>')
    s = s[:i] + WRITER + s[i:]
    open(f, 'w', encoding='utf-8').write(s)
    print('ok writer', f)
