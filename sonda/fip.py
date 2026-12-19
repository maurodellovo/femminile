import re, html, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
    except Exception as e: print('ERR',u,e); return ''
def testo(t):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)); return re.sub(r'\n\s*\n+','\n',t)
q='https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice=REM&sesso=M&codice_campionato=U13S%2FM&codice_fase=1&codice_girone=86462'
t=get(q)
for m in re.finditer(r'<select[^>]*name="([^"]*)"[^>]*>(.*?)</select>',t,flags=re.S):
    print('SEL',m.group(1),[ (a,b.strip()) for a,b in re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)<',m.group(2))][:12])
for m in sorted(set(re.findall(r'comitato_codice=([A-Z]+)',t))): print('COM',m)
x=testo(t); i=x.find('Squadra'); print(x[max(0,i-100):i+1500])
# sidebar links for regione
for l in sorted(set(re.findall(r'href="([^"]*risultati[^"]*)"',t)))[:80]: print('L',html.unescape(l).replace('&reg','&reg'))
