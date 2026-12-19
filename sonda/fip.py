import re, html, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
    except Exception as e: print('ERR',u,e); return ''
def testo(t):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)); return re.sub(r'\n\s*\n+','\n',t)
B='https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice=REM&sesso=M&codice_campionato='
for camp in ['U13S/M','U13G/M']:
    q=B+urllib.parse.quote(camp,safe='')
    t=get(q)
    fasi=[];gir=[]
    for m in re.finditer(r'<select[^>]*name="([^"]*)"[^>]*>(.*?)</select>',t,flags=re.S):
        opts=re.findall(r'<option[^>]*value="(\d+)"[^>]*>([^<]*)<',m.group(2))
        if opts: print(camp,'SELECT',m.group(1),opts[:60])
        if m.group(1).startswith('fas'): fasi=opts
        if m.group(1).startswith('giron'): gir=opts
    for f,fn in (fasi or [('1','')]):
        qf=q+'&codice_fase='+f
        if not gir:
            tf=get(qf)
            for m in re.finditer(r'<select[^>]*name="([^"]*girone[^"]*)"[^>]*>(.*?)</select>',tf,flags=re.S):
                gir=re.findall(r'<option[^>]*value="(\d+)"[^>]*>([^<]*)<',m.group(2))
        for g,gn in gir:
            u=qf+'&codice_girone='+g; t3=get(u); T=t3.upper()
            h=[w for w in ['CAMPOGALLIANO','ROYAL','FINALE E'] if w in T]
            print(' ',camp,'fase',f,fn,'girone',g,gn.strip(),h)
            if 'CAMPOGALLIANO' in T and ('ROYAL' in T or 'FINALE' in T):
                print('  URL',u); x=testo(t3); i=x.find('Squadra'); print(x[max(0,i-200):i+5000])
