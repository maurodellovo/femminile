import re, html, urllib.request
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
B='https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice=REM&sesso=M&codice_campionato=U13S%2FM&codice_fase=1'
for g in ['86464']:
  for extra in ['','&codice_ar=1&giornata=1','&codice_ar=1&giornata=8']:
    t=get(B+'&codice_girone='+g+extra)
    x=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    x=html.unescape(re.sub(r'<[^>]+>','|',x)); x=re.sub(r'\s*\|[\s|]*','|',x)
    i=x.find('|Squadra|Punti|'); print('G',g,extra,x[i:i+700]); j=x.find('Cerca una gara'); print('   GARE',x[j:j+1500])
