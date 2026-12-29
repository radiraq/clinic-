#!/usr/bin/env python3
"""Adds the new look on top of the six v62 pages. usage: python3 tools/patch-look.py <folder>
Doctor and writer stay dark, the secretary page turns light."""
import pathlib,sys
H=pathlib.Path(__file__).resolve().parent;D=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else H.parent/'test')
css=(H/'look.css').read_text();js=(H/'look.js').read_text()
CAL='<svg class="lk-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6.500h16v13H4zM4 10.500h16M8 4v4M16 4v4"/></svg>'
REF='<svg class="lk-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12a7 7 0 1 1-2.200-5.100M19 4.500V8h-3.500"/></svg>'
W=[('aria-label="حجوزات الأسبوع">📅 ','aria-label="حجوزات الأسبوع">'+CAL+' '),('location.reload()">⟳ ','location.reload()">'+REF+' '),("'👨‍⚕️ الأطباء المحولين'","'الأطباء المحولين'"),('<label class="full">👨‍⚕️ الطبيب المحوِّل','<label class="full">الطبيب المحوِّل'),('<h2>🖥 شاشات','<h2>شاشات'),('👩‍💼 سكرتيرة','سكرتيرة'),('✎ كاتبة','كاتبة'),('🩺 داخل الفحص الآن','داخل الفحص الآن'),('⏭ المريض الجاي','المريض الجاي'),('🔍 مراجع قديم؟','مراجع قديم؟'),('💵 حاضر — يدفع هسه','حاضر — يدفع هسه'),('📞 حجز تلفون — ما دفع','حجز تلفون — ما دفع')]
for r in('doctor','secretary','writer'):
    for x in('','-karma'):
        f=D/f'{r}{x}-test.html';s=f.read_text()
        if 'id="look"' in s:sys.exit(f'{f.name}: already patched')
        assert s.count('<body class="dark"')==1,f.name
        s=s.replace('<body class="dark"','<body class="lk'+(' dark' if r!='secretary' else '')+(' lk-doc' if r=='doctor' else '')+'"',1)
        if r=='secretary':s=s.replace('<meta name="theme-color" content="#101a28">','<meta name="theme-color" content="#f2f2f7">')
        else:s=s.replace('<meta name="theme-color" content="#101a28">','<meta name="theme-color" content="#000000">')
        for a,b in W:s=s.replace(a,b)
        i=s.rindex('</body>');s=s[:i]+f'<style id="look">{css}</style>\n<script id="lookjs">{js}</script>\n'+s[i:]
        f.write_text(s);print('ok',f.name)
