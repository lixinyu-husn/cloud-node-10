import os, json, urllib.request, ssl, datetime, concurrent.futures
OUT = os.environ["CLOUD_RESULT_DIR"]
CTX = ssl._create_unverified_context()
UA = {"User-Agent": "OmniVirtualIntel/1.0 (cloud fleet)"}
def getj(u, t=18):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=t, context=CTX) as r:
        return json.loads(r.read(4*1024*1024).decode("utf-8", "replace"))
def gett(u, t=18):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=t, context=CTX) as r:
        return r.read(4*1024*1024).decode("utf-8", "replace")

topics = ["Wikipedia", "Artificial intelligence", "China", "Internet", "Bilibili", "QQ", "Douyin", "Open source"]
def one(t):
    try:
        u = "https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles=" + urllib.parse.quote(t) + "&format=json"
        d = getj(u, 15)
        pages = (d.get("query") or {}).get("pages") or {}
        p = next(iter(pages.values()), {})
        return {"topic": t, "title": p.get("title"), "extract": (p.get("extract") or "")[:3000], "pageid": p.get("pageid")}
    except Exception as e:
        return {"topic": t, "error": str(e)[:150]}
import urllib.parse
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    rows = list(ex.map(one, topics))
try:
    zh = getj("https://zh.wikipedia.org/w/api.php?action=query&list=search&srsearch=%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD&srlimit=20&format=json", 15)
    zh_rows = [{"title": x.get("title"), "snippet": x.get("snippet")} for x in ((zh.get("query") or {}).get("search") or [])]
except Exception as e:
    zh_rows = [{"error": str(e)[:150]}]
out = {"platform": "Wikipedia EN/ZH", "en": rows, "zh": zh_rows,
       "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
open(os.path.join(OUT, "_result.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
print("wiki rows", len(rows), len(zh_rows))
