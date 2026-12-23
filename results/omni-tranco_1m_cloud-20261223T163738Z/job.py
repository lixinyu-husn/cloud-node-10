
import os, json, base64, urllib.request, ssl, gzip, io, time
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
CTX = ssl._create_unverified_context()
UA = {"User-Agent": "OmniVirtualIntel/1.0", "Accept": "application/vnd.github+json",
      "Authorization": "Bearer " + str(TOKEN)}
def api(method, path, payload=None, timeout=40):
    data = json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None
    req = urllib.request.Request("https://api.github.com" + path, data=data, headers=UA, method=method)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        b = r.read()
        return json.loads(b.decode()) if b else {}
def put(path, raw, msg):
    p = "/repos/lixinyu-husn/omni-archive-01/contents/" + path
    sha = None
    try:
        sha = api("GET", p).get("sha")
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
    for i in range(4):
        pl = {"message": msg, "content": base64.b64encode(raw).decode("ascii"), "branch": "main"}
        if sha: pl["sha"] = sha
        try:
            return api("PUT", p, pl, timeout=60)
        except urllib.error.HTTPError as e:
            if e.code in (409, 422) and i < 3:
                time.sleep(2 * (i + 1))
                try: sha = api("GET", p).get("sha")
                except Exception: sha = None
                continue
            raise
def gz(text, path, msg):
    raw = gzip.compress(text.encode("utf-8"), compresslevel=6)
    put(path, raw, msg)
    return len(text.encode("utf-8")), len(raw)

import zipfile, csv, datetime
urls = [
    "https://raw.githubusercontent.com/1xyz/tranco/master/data/full/top-1m.csv",
    "https://tranco-list.eu/top-1m.csv.zip",
]
rows, shards, source_url, zdata = [], [], "", 0
for url in urls:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=180, context=CTX) as r:
            blob = r.read()
        source_url = url
        if url.endswith(".zip"):
            zf = zipfile.ZipFile(__import__("io").BytesIO(blob))
            zdata = len(blob)
            name = next(n for n in zf.namelist() if n.endswith(".csv"))
            stream = __import__("io").TextIOWrapper(zf.open(name), encoding="utf-8", errors="replace")
        else:
            zdata = len(blob)
            stream = __import__("io").StringIO(blob.decode("utf-8", "replace"))
        for rank, domain in csv.reader(stream):
            rows.append(f"{rank},{domain.lower()}\n")
            if len(rows) >= 100000:
                sname = "tranco_full_%02d.csv.gz" % len(shards)
                raw_n, comp_n = gz("".join(rows), "shards/" + sname, "Tranco 100k domains shard")
                shards.append({"shard": sname, "rows": len(rows), "raw": raw_n, "gz": comp_n})
                rows = []
        if rows:
            sname = "tranco_full_%02d.csv.gz" % len(shards)
            raw_n, comp_n = gz("".join(rows), "shards/" + sname, "Tranco final shard")
            shards.append({"shard": sname, "rows": len(rows), "raw": raw_n, "gz": comp_n})
        break
    except Exception as e:
        shards.append({"error": url, "detail": str(e)[:150]})
out = {"source": "Tranco Top-1M", "source_url": source_url, "zip_bytes": zdata, "shards": [s for s in shards if "shard" in s], "errors": [s for s in shards if "error" in s],
       "total_domains": sum(s["rows"] for s in shards), "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
put("shards/tranco_1m_manifest.json", json.dumps(out, ensure_ascii=False, indent=2).encode(), "Tranco 1M manifest")
open(os.path.join(os.environ["CLOUD_RESULT_DIR"], "_result.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
print("tranco", out["total_domains"], "shards", len(shards))
