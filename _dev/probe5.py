# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_ntp_provinsi.html"), encoding="utf-8").read()
chunks = re.findall(r'src="(/_next/static/[^"]+\.js)"', t) + re.findall(r'href="(/_next/static/[^"]+\.js)"', t)
chunks = list(dict.fromkeys(chunks))
base = "https://www.bps.go.id"
hosts, apis, keys = {}, [], []
for c in chunks:
    try:
        cj = requests.get(base + c, timeout=40, headers=H).text
    except Exception:
        continue
    for hst in re.findall(r'https?://[a-zA-Z0-9.\-]+', cj):
        hosts[hst] = hosts.get(hst, 0) + 1
    apis += re.findall(r'["\'`](/[a-zA-Z0-9/_\-.]*(?:api|model|data|var|statistic)[a-zA-Z0-9/_\-.]*)["\'`]', cj)
    keys += re.findall(r'(webapi|API_KEY|apiv2|model/data|list/model)', cj)
print("chunks scanned:", len(chunks))
print("\nhosts:")
for k, v in sorted(hosts.items(), key=lambda x: -x[1])[:25]:
    print(f"  {v:3d}  {k}")
print("\napi-ish paths:", list(dict.fromkeys(apis))[:40])
print("\nkey hits:", list(dict.fromkeys(keys)))
