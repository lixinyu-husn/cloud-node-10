import json,urllib.request,urllib.parse,re,html
h={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36","Accept-Language":"zh-CN,zh;q=0.9,en;q=0.8"}
if False:
  h["User-Agent"]="OmniIntelResearch/1.0 (https://github.com/lixinyu-husn/ai-24x7-cloud-loop; research bot)"
u="https://community.chocolatey.org/api/v2/Search()?$filter=IsLatestVersion&$top=100"
items=[]; err=""
try:
    req=urllib.request.Request(u,headers=h)
    b=urllib.request.urlopen(req,timeout=60).read()
    try: t=b.decode("utf-8")
    except: t=b.decode("latin-1","ignore")
    try: J=json.loads(t)
    except: J={}
    import re
    for m in re.finditer(r'<entry>(.*?)</entry>',t,re.S):
      b=m.group(1); g=lambda k:(re.search(r'<'+k+r'[^>]*>(.*?)</'+k+r'>',b,re.S) or [None,''])[1].strip()
      items.append({'id':g('id'),'title':g('title'),'summary':re.sub(r'<[^>]+>','',g('summary'))[:200],'url':g('link')})
except Exception as e:
    err=str(e)[:180]
seen=set(); out=[]
for x in items:
    if not isinstance(x,dict): continue
    k=str(x.get("id") or x.get("title") or "")
    if not k or k in seen: continue
    seen.add(k); out.append(x)
json.dump({"lane":10,"domain":"sw_chocolatey","category":"software","url":u,"count":len(out),"error":err if not out else "","items":out[:6000]},open("BLINDSPOT_SHARD.json","w"),ensure_ascii=False)
