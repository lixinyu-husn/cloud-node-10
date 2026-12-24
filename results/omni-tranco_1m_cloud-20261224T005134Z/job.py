
import os, gzip, json, datetime
OUT = os.environ["CLOUD_RESULT_DIR"]
SHARDS = os.path.join(OUT, "shards")
os.makedirs(SHARDS, exist_ok=True)
def gz(text, name, meta):
    raw = text.encode("utf-8")
    comp = gzip.compress(raw, compresslevel=6)
    with open(os.path.join(SHARDS, name), "wb") as f:
        f.write(comp)
    d = {"shard": name, "raw": len(raw), "gz": len(comp)}
    d.update(meta or {})
    return d
def save(name, obj):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    return p

import urllib.request, ssl, zipfile, csv, io, time
CTX = ssl._create_unverified_context()
URLS = [
    "https://raw.githubusercontent.com/1xyz/tranco/main/data/full/top-1m.csv",
    "https://ghproxy.net/https://raw.githubusercontent.com/1xyz/tranco/main/data/full/top-1m.csv",
    "https://tranco-list.eu/top-1m.csv.zip",
]
stream, source_url, errors = None, "", []
for url in URLS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=120, context=CTX)
        blob = r.read()
        if url.endswith(".zip"):
            zf = zipfile.ZipFile(io.BytesIO(blob))
            name = next(n for n in zf.namelist() if n.endswith(".csv"))
            stream = io.TextIOWrapper(zf.open(name), encoding="utf-8", errors="replace")
        else:
            stream = io.StringIO(blob.decode("utf-8", "replace"))
        source_url = url
        print("downloaded", url, len(blob))
        break
    except Exception as e:
        errors.append({"url": url, "error": str(e)[:180]})
shards, rows = [], []
if stream is not None:
    for rank, domain in csv.reader(stream):
        if not domain:
            continue
        rows.append(f"{rank},{domain.strip().lower()}\n")
        if len(rows) >= 100000:
            shards.append(gz("".join(rows), "tranco_full_%02d.csv.gz" % len(shards),
                             {"rows": len(rows)}))
            rows = []
    if rows:
        shards.append(gz("".join(rows), "tranco_full_%02d.csv.gz" % len(shards),
                         {"rows": len(rows)}))
out = {"source": "Tranco Top-1M", "source_url": source_url, "shards": shards,
       "errors": errors, "total_domains": sum(s.get("rows", 0) for s in shards),
       "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
save("_result.json", out)
print("tranco", out["total_domains"], "shards", len(shards), "errors", len(errors))
