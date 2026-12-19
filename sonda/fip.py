import re, sys, json, urllib.request, html
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36'}
def get(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30)
        return r.status, r.read().decode('utf-8','replace')
    except Exception as e:
        return str(e), ''
base='https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice=REM&sesso=M'
s,t=get(base); print('BASE',s,len(t))
# options of selects
for m in re.finditer(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)<',t):
    if re.search(r'13|14|Esord',m.group(2)): print('OPT',m.group(1),'|',html.unescape(m.group(2)).strip())
for m in sorted(set(re.findall(r'codice_campionato=([A-Z0-9]+)',t))): print('CAMP',m)
for m in sorted(set(re.findall(r'(https?://[^"\']*(?:ajax|api|json)[^"\']*)',t)))[:30]: print('EP',m)
for m in sorted(set(re.findall(r'data-[a-z_-]+="[^"]{0,80}"',t)))[:60]: print('DATA',m)
codes=set(re.findall(r'codice_campionato=([A-Z0-9]+)',t))|{'U13REG','U13G','U13GOLD','U13','U13M','U13R','U13S','EM'}
for c in sorted(codes):
    if '13' not in c: continue
    s2,t2=get(base+'&codice_campionato='+c)
    gir=sorted(set(re.findall(r'codice_girone=(\d+)',t2)))
    hit=[w for w in ['CAMPOGALLIANO','ROYAL','FINALE'] if w in t2.upper()]
    print('TRY',c,s2,len(t2),'gironi',gir[:40],'hit',hit)
    fasi=sorted(set(re.findall(r'codice_fase=(\d+)',t2)))
    print('   fasi',fasi)
    for g in gir[:40]:
        s3,t3=get(base+'&codice_campionato='+c+'&codice_fase='+(fasi[0] if fasi else '1')+'&codice_girone='+g)
        h=[w for w in ['CAMPOGALLIANO','ROYAL','FINALE'] if w in t3.upper()]
        if h:
            print('   GIRONE',g,'HIT',h)
            txt=re.sub(r'<script.*?</script>|<style.*?</style>','',t3,flags=re.S)
            txt=html.unescape(re.sub(r'<[^>]+>','\n',txt)); txt=re.sub(r'\n\s*\n+','\n',txt)
            i=txt.upper().find('CLASSIFICA'); print(txt[max(0,i-200):i+4000])
