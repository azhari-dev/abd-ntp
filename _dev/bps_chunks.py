# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9"}
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_st_ntp_provinsi.html"), encoding="utf-8").read()
chunks = list(dict.fromkeys(re.findall(r'(/_next/static/[^"]+\.js)', t)))
print("chunks:", len(chunks))
found = {}
for c in chunks:
    try:
        cj = requests.get("https://www.bps.go.id" + c, timeout=45, headers=H).text
    except Exception:
        continue
    for m in re.findall(r'[a-zA-Z0-9._\-]*bps\.go\.id[\\/][^"\'\\\s\),]{0,100}', cj):
        chunks_key = m
        if any(k in m for k in ["api", "be/", "v1", "v2", "api/"]):
            print("  ", c[:60], "||", m)
    # cari base URL konstanta
    for m in re.findall(r'["\'`](https?://[^"\'`]{6,80})["\'`]', cj):
        if "bps" in m and "web" in m:
            print("  URL:", c, "->", m)
    for m in re.findall(r'NEXT_PUBLIC_[A-Za-z_]+', cj):
        print("  ENV:", c, m)
print("\n=== cari string 'api' di chunk page sizes ===")
