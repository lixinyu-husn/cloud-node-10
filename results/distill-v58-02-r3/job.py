
import os, gzip, json, hashlib, array, time, urllib.request
JID = "v58-02"
T0 = time.time()
src = ""
for root, dirs, files in os.walk("results"):
    if JID in root and "CC_SHARD.jsonl.gz" in files:
        src = os.path.join(root, "CC_SHARD.jsonl.gz")
        break
if not src:
    url = "https://raw.githubusercontent.com/lixinyu-husn/cloud-node-10/main/results/%s/CC_SHARD.jsonl.gz" % JID
    src = "/tmp/%s_CC_SHARD.jsonl.gz" % JID
    req = urllib.request.Request(url, headers={"User-Agent": "quanzhi-v59/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(src, "wb") as fo:
        while True:
            b = r.read(1048576)
            if not b: break
            fo.write(b)
    print("DOWNLOADED", src, os.path.getsize(src), "%.1fs" % (time.time() - T0))
out_dir = "results/distill-v58-02-r3"
os.makedirs(out_dir, exist_ok=True)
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
p = os.path.join(out_dir, "KEYSET.u64")
with open(p, "wb") as fo: keys.tofile(fo)
rec = {"jid": JID, "source": src, "lines_unique_key4": len(keys),
       "bytes": os.path.getsize(p), "cids": cids,
       "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
       "sec": round(time.time() - T0, 1)}
open(os.path.join(out_dir, "_KEYSET.json"), "w", encoding="utf-8").write(json.dumps(rec, indent=1))
print("DISTILL_OK", json.dumps(rec))
