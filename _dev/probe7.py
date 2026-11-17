# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_ntp_provinsi.html"), encoding="utf-8").read()
chunks = list(dict.fromkeys(re.findall(r'(/_next/static/[^"]+\.js)', t)))
base = "https://www.bps.go.id"
for c in chunks:
    try:
        cj = requests.get(base + c, timeout=40, headers=H).text
    except Exception:
        continue
    interesting = []
    for pat in [r'process\.env\.[A-Z_]+', r'NEXT_PUBLIC[A-Z_]*', r'["\'`]https?://[^"\'`]{4,80}', r'fetch\("[^"]+"']:
        for m in re.findall(pat, cj):
            if any(x in m for x in ['env', 'http', 'api', 'be', 'back']):
                interesting.append(m)
    interesting = list(dict.fromkeys(interesting))
    if interesting:
        print("CHUNK:", c)
        for x in interesting[:12]:
            print("   ", x)
