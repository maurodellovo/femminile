import re, html, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
t=get('https://fip.it/risultati/')
js=sorted(set(re.findall(r'src="([^"]+\.js[^"]*)"',t)))
for j in js:
    if 'fip' not in j: continue
    s=get(j)
    hits=set(re.findall(r'["\'`]([^"\'`]*(?:backend|api/v1|admin-ajax|action)[^"\'`]{0,120})["\'`]',s))
    acts=set(re.findall(r'action["\']?\s*[:=]\s*["\']([a-z_]+)',s))
    if hits or acts: print('JS',j); [print('  H',h) for h in list(hits)[:30]]; print('  ACT',acts)
for m in re.finditer(r'<script[^>]*>(.*?)</script>',t,flags=re.S):
    b=m.group(1)
    if 'ajax' in b or 'comitato' in b or 'backend' in b: print('INLINE',b[:1500])
# try provincial page variants
for u in ['https://fip.it/risultati/?group=campionati-provinciali&regione_codice=EM&comitato_codice=PMO&sesso=M',
          'https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice=PMO&sesso=M&codice_campionato=U13%2FM',
          'https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice=PMO&sesso=M&codice_campionato=ES']:
    s=get(u); print('TRY',u,len(s),'ROYAL' in s.upper(),'CAMPOGALLIANO' in s.upper(), re.findall(r'name="(campionati|gironi)"',s))
