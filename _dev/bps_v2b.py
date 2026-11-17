# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SRC = os.path.join("PROJEK", "data", "source")

t = open(os.path.join(SRC, "bps_st_ntp_provinsi.html"), encoding="utf-8").read()
print("=== isi tabel statis ===")
for kw in ["SUMATERA UTARA", "150", "table", "Bulan", "Provinsi", "Januari", "__next_f", "rows", "columns", "datasets"]:
    print(f"  {kw!r}: {t.count(kw)}")
for m in list(re.finditer(r'SUMATERA UTARA', t))[:3]:
    print("  ctx:", t[max(0, m.start()-400):m.start()+400].replace("\\", "")[:800])

print("\n=== web-api v2 endpoints ===")
for p in ["v2/api", "v2/statistics", "v2/list", "v2/dataset", "v2/tables", "v2/table", "v2/subject",
          "v2/subjects", "v2/variable", "v2/data", "v2/domain", "v2/page", "v2/health"]:
    try:
        r = requests.get("https://web-api.bps.go.id/" + p, timeout=20, headers=H)
        print(f"  /{p:16s} {r.status_code:3d} {r.text[:130].replace(chr(10),' ')}")
    except Exception as e:
        print(f"  /{p:16s} ERR {str(e)[:70]}")
