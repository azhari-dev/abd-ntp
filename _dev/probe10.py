# -*- coding: utf-8 -*-
import os, re, json, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")

print("=== 1. Halaman publikasi BPS Statistik NTP 2025 ===")
u = "https://www.bps.go.id/id/publication/2026/04/24/7577414ca4999b690ff6818d/statistik-nilai-tukar-petani-2025.html"
try:
    r = requests.get(u, timeout=40, headers=H)
    print("status", r.status_code, "len", len(r.text))
    with open(os.path.join(SRC, "bps_pub_ntp2025.html"), "w", encoding="utf-8") as f:
        f.write(r.text)
    pdfs = list(dict.fromkeys(re.findall(r'https?://[^"\']+\.pdf', r.text)))
    print("PDF links:", pdfs[:10])
    print("any 'pdf':", [x[:120] for x in re.findall(r'[^"\']{0,80}\.pdf', r.text)][:10])
except Exception as e:
    print("err", e)

print("\n=== 2. data.go.id: cari dataset NTP ===")
for url in ["https://data.go.id/api/3/action/package_search?q=nilai+tukar+petani&rows=10",
            "https://data.go.id/dataset?q=nilai+tukar+petani"]:
    try:
        r = requests.get(url, timeout=40, headers=H)
        print(url, "->", r.status_code, "len", len(r.text))
        if "api/3" in url and r.status_code == 200:
            j = r.json()
            res = j.get("result", {}).get("results", [])
            print("  count:", j.get("result", {}).get("count"))
            for d in res[:10]:
                print("   *", d.get("title"))
                for res_item in d.get("resources", [])[:4]:
                    print("       -", res_item.get("format"), res_item.get("url")[:110])
    except Exception as e:
        print(url, "ERR", e)
