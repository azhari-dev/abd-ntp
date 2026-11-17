# -*- coding: utf-8 -*-
import os, re, json
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_st_ntp_provinsi.html"), encoding="utf-8").read()

print("=== cari kunci penting ===")
for kw in ["datacontent", "datacontent", "vervar", "turvar", "turtahun", "var", "th", "datasets",
           "diagram", "unit", "source", "web-api", "cdn", "sandbox", "json"]:
    idxs = [m.start() for m in re.finditer(re.escape(kw), t)]
    print(f"  {kw:14s}: {len(idxs)}")

print("\n=== konteks 'datacontent' (jika ada) ===")
for m in list(re.finditer(r'datacontent', t))[:3]:
    print("  ", t[max(0, m.start()-100):m.start()+400])

print("\n=== cari angka besar '150,' 'industri' ===")
for m in list(re.finditer(r'150,8', t))[:3]:
    print("  ", t[max(0, m.start()-150):m.start()+150])

print("\n=== konteks 'web-api'/'api' di payload ===")
for m in list(re.finditer(r'web-api\.bps\.go\.id[^"\\]{0,120}', t))[:6]:
    print("  ", m.group(0)[:160])

print("\n=== ekstrak blok JSON besar yang berisi vervar ===")
i = t.find('"vervar"')
print("posisi vervar:", i)
if i > 0:
    print(t[max(0, i-600):i+1200])
