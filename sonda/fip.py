import re, html, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
    except Exception as e: print('ERR',u,e); return ''
def testo(t):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)); return re.sub(r'\n\s*\n+','\n',t)
B='https://fip.it/risultati/'
t=get(B)
print('GROUPS',sorted(set(re.findall(r'group=([a-z-]+)',t))))
for m in re.finditer(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)<',t):
    v=m.group(1)
    if 'giornata' not in v and len(v)<60: print('OPT0',v,'|',m.group(2).strip())
for camp in ['U13S/M','U13G/M']:
    q=B+'?group=campionati-regionali&regione_codice=EM&comitato_codice=REM&sesso=M&codice_campionato='+urllib.parse.quote(camp,safe='')
    t=get(q)
    links=sorted(set(html.unescape(x) for x in re.findall(r'(https://fip\.it/risultati/\?[^"\' ]*codice_girone=\d+[^"\' ]*)',t)))
    print('CAMP',camp,len(t),'links',len(links))
    for m in re.finditer(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)<',t):
        if 'girone' in m.group(1) or 'fase' in m.group(1): print('  OPT',html.unescape(m.group(1)),'|',m.group(2).strip())
    gir=sorted(set(re.findall(r'codice_girone=(\d+)',html.unescape(t))))
    print('  gironi',gir)
    for g in gir:
        u=[l for l in links if 'codice_girone='+g in l]
        u=u[0] if u else q+'&codice_fase=1&codice_girone='+g
        t3=get(u); T=t3.upper()
        h=[w for w in ['CAMPOGALLIANO','ROYAL','FINALE'] if w in T]
        nomi=re.findall(r'<td[^>]*>\s*(?:<[^>]+>\s*)*([A-Z][A-Z0-9 .\'&-]{4,})',t3)[:3]
        print('  G',g,h,nomi)
        if h:
            print('  URL',u); x=testo(t3); i=x.find('Squadra'); print(x[max(0,i-300):i+3500])
