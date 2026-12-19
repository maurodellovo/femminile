import re, html, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36'}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
    except Exception as e: print('ERR',u,e); return ''
def testo(t):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)); return re.sub(r'\n\s*\n+','\n',t)
def sel(t,name):
    m=re.search(r'<select[^>]*name="'+name+r'"[^>]*>(.*?)</select>',t,flags=re.S)
    return [(a,b.strip()) for a,b in re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)<',m.group(1))] if m else []
t=get('https://fip.it/risultati/')
com=sel(t,'comitato'); print('EM comitati',[c for c in com if any(k in c[1] for k in ['MODENA','BOLOGNA','FERRARA','REGGIO E','EMILIA'])])
for cc in ['PMO','PBO','PFE','PRE']:
    B='https://fip.it/risultati/?group=campionati-regionali&regione_codice=EM&comitato_codice='+cc+'&sesso=M'
    t=get(B); camps=sel(t,'campionati'); print(cc,'campionati',camps)
    for c,cn in camps:
        if not re.search(r'13|14|ESORD|Esord',cn): continue
        q=B+'&codice_campionato='+urllib.parse.quote(c,safe=''); t2=get(q)
        for f,fn in sel(t2,'fasi') or [('1','')]:
            t3=get(q+'&codice_fase='+f); gir=sel(t3,'gironi')
            for g,gn in gir:
                u=q+'&codice_fase='+f+'&codice_girone='+g; t4=get(u); T=t4.upper()
                h=[w for w in ['CAMPOGALLIANO','ROYAL','FINALE E'] if w in T]
                print('  ',cc,c,cn,f,fn,g,gn,h)
                if h:
                    print('  URL',u); x=testo(t4); i=x.find('Squadra'); print(x[max(0,i-50):i+1200])
