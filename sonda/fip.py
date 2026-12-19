import re, json, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36','Accept':'application/json'}
def get(u,data=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=30); return r.read().decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)
s=get('https://fip.it/wp-content/themes/fip/assets/build/js/all.min.js')
i=s.find('denominazione-squadra'); print('CTX',s[i-1500:i+1500])
