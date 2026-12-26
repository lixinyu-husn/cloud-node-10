#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Third-pass targeted link discovery for a few closed-source samples (static-only)."""
import hashlib, json, os, re, ssl, urllib.request
from pathlib import Path

CTX = ssl._create_unverified_context()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"

def fetch(url, ref=None, maxb=50_000_000, timeout=20):
    h = {"User-Agent": UA}
    if ref:
        h["Referer"] = ref
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.status, dict(r.headers), r.read(maxb)

def main():
    out = {}
    # 1) inspect jb51 direct rar response
    try:
        st, h, b = fetch("https://www.jb51.net/201307/game/bzrobot_94138.rar",
                         ref="https://www.jb51.net/softs/94138.html", maxb=2_000_000)
        out["jb51_rar"] = {"http": st, "headers": {k: v for k, v in h.items()
                           if k.lower() in ("content-type", "content-length", "location", "content-disposition")},
                           "bytes": len(b), "head": b[:400].decode("utf-8", "replace")}
    except Exception as e:
        out["jb51_rar"] = {"error": repr(e)[:300]}

    # 2) full crsky page scan for download link patterns
    try:
        st, h, b = fetch("https://www.crsky.com/soft/24506.html", maxb=3_000_000)
        txt = b.decode("utf-8", "replace")
        if "charset=gb" in txt[:2000].lower():
            txt = b.decode("gb18030", "replace")
        lines = [ln.strip()[:260] for ln in txt.splitlines()
                 if re.search(r'24506|downurl|downUrl|down\.|downfile|/down/|\.rar|\.zip|\.exe|local_down|address', ln, re.I)]
        out["crsky_24506"] = {"http": st, "len": len(txt), "hits": lines[:60]}
    except Exception as e:
        out["crsky_24506"] = {"error": repr(e)[:300]}

    # 3) duote soft download page
    try:
        st, h, b = fetch("https://www.duote.com/down/1010029.html",
                         ref="https://www.duote.com/soft/1010029.html", maxb=2_000_000)
        txt = b.decode("utf-8", "replace")
        out["duote_down"] = {"http": st, "len": len(txt),
                             "hits": [ln.strip()[:220] for ln in txt.splitlines()
                                      if re.search(r'1010029|down|\.exe|\.zip|\.rar', ln, re.I)][:30]}
    except Exception as e:
        out["duote_down"] = {"error": repr(e)[:300]}

    p = Path(os.environ.get("CLOUD_RESULT_DIR", ".")) / "closed_probe3.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE ->", p, flush=True)

if __name__ == "__main__":
    main()
