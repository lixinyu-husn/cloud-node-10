
import os, gzip, json, hashlib, array, time, zlib, base64, urllib.request, concurrent.futures
T0 = time.time()
LANES = ["cloud-open-01","cloud-node-10","cloud-node-11","cloud-node-12","cloud-node-13","cloud-node-14","cloud-open-02","cloud-open-03","cloud-open-04","cloud-open-05","cloud-open-06","cloud-open-07","cloud-open-08","cloud-open-09","cloud-open-10","cloud-open-11","cloud-open-12","cloud-open-13","cloud-open-14","cloud-open-15","cloud-open-16","cloud-open-17","cloud-open-18","cloud-open-19","cloud-open-20","cloud-open-21","cloud-open-22","cloud-open-23","cloud-open-24","cloud-open-25","cloud-open-26","cloud-open-27","cloud-open-28","cloud-open-29","cloud-open-30","cloud-open-31","cloud-open-32"]
URL = lambda lane, jid: "https://raw.githubusercontent.com/lixinyu-husn/%s/main/results/%s/CC_SHARD.jsonl.gz" % (lane, jid)

def fetch(url, dest, head=False):
    req = urllib.request.Request(url, headers={"User-Agent":"quanzhi-v60/1.0"})
    if head: req.add_header("Range", "bytes=0-0")
    with urllib.request.urlopen(req, timeout=180) as r:
        if head: return r.status
        with open(dest, "wb") as fo:
            while True:
                b = r.read(1048576)
                if not b: break
                fo.write(b)
    return 200

def probe(item):
    i, lane, jid = item
    try:
        return (i, lane, jid, fetch(URL(lane, jid), None, True))
    except Exception:
        return (i, lane, jid, 0)

cands = [(i, LANES[i], "v58-%02d" % (i+1)) for i in range(10, 37)]
with concurrent.futures.ThreadPoolExecutor(12) as ex:
    hits = [x for x in ex.map(probe, cands) if x[3] in (200, 206)]
print("PROBE_HITS", [(x[2], x[1]) for x in hits[:8]], "%.1fs" % (time.time()-T0), flush=True)
targets = [("v58-02", "cloud-node-10")]
for x in hits[:2]:
    if x[2] != "v58-02":
        targets.append((x[2], x[1]))
        break

meta = {"targets": [], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
for jid, lane in targets:
    src = "/tmp/%s.gz" % jid
    sz = fetch(URL(lane, jid), src)
    keys = array.array("Q"); seen = set(); cids = {}
    with gzip.open(src, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            try: d = json.loads(line)
            except Exception: continue
            if not isinstance(d, list) or len(d) < 4: continue
            cid = off = ""
            if len(d) > 9:
                try:
                    m = json.loads(d[9])
                    if isinstance(m, dict):
                        cid = str(m.get("cid") or ""); off = str(m.get("offset") or "")
                except Exception: pass
            raw = ("%s\x00%s\x00%s\x00%s" % (d[0], d[2], cid, off)).encode("utf-8")
            h = int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "little")
            if h in seen: continue
            seen.add(h); keys.append(h)
            cids[cid] = cids.get(cid, 0) + 1
    blob = zlib.compress(keys.tobytes(), 6)
    nparts = (len(blob) + 599999) // 600000
    for i in range(nparts):
        part = blob[i*600000:(i+1)*600000]
        open("%s_p%02d.b64" % (jid, i), "w").write(base64.b64encode(part).decode())
    rec = {"jid": jid, "lane": lane, "raw_bytes": sz, "unique": len(keys),
           "zlib_bytes": len(blob), "parts": nparts, "cids": cids,
           "sha256": hashlib.sha256(keys.tobytes()).hexdigest(),
           "sec": round(time.time()-T0, 1)}
    meta["targets"].append(rec)
    print("DISTILL_OK", json.dumps(rec), flush=True)
open("_SPLIT.json", "w").write(json.dumps(meta, indent=1))
