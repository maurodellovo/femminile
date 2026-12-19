import re, html, urllib.request
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
u='https://live.centrosportivoitaliano.it/26/Pallacanestro/Emilia-Romagna/Modena/C36577/G288716-b-della-bassa/'
t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
x=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
x=html.unescape(re.sub(r'<[^>]+>','|',x)); x=re.sub(r'\s*\|[\s|]*','|',x)
for m in re.finditer(r'Finale',x):
    print('>>',x[max(0,m.start()-260):m.start()+200]); print()
