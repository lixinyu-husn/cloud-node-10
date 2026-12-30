
import os, gzip, json, hashlib, array, glob, time
JID = "v58-02"
T0 = time.time()
rows = []
for root, dirs, files in os.walk("results"):
    if JID in root and "CC_SHARD.jsonl.gz" in files:
        rows.append(os.path.join(root, "CC_SHARD.jsonl.gz"))
assert rows, "NO_SHARD " + JID
src = rows[0]
out_dir = os.path.dirname(src)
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
