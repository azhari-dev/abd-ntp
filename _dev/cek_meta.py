# -*- coding: utf-8 -*-
"""Cek metadata & rentang dimensi JSON BPS, dan lihat HTML mentah tabel Kementan."""
import os, json, re

RAW = os.path.join("PROJEK", "data", "raw")
SRC = os.path.join("PROJEK", "data", "source")


def ringkas_meta(meta):
    var = meta.get("var")
    print(" var:", var)
    for key in ["vervar", "turvar", "tahun", "turtahun"]:
        v = meta.get(key)
        if isinstance(v, list):
            print(f" {key} ({len(v)}):")
            for x in v:
                print("    ", x)
        else:
            print(f" {key}: {v}")


print("#### INSPEKSI META JSON BPS ####")
for f in ["bps_ntp_provinsi_2026.json", "bps_inflasi_yoy_38prov.json"]:
    p = os.path.join(RAW, f)
    d = json.load(open(p, encoding="utf-8"))
    print("\n=====", f, "=====")
    print(" meta keys:", list(d.get("meta", {}).keys()))
    print(" last_update:", d.get("meta", {}).get("last_update"))
    print(" labelvervar:", str(d.get("meta", {}).get("labelvervar"))[:500])
    ringkas_meta(d.get("meta", {}))

print("\n\n#### HTML MENTAH TABEL KEMENTAN (prov) ####")
p = os.path.join(SRC, "kementan_provgab_2018_2025.xls")
txt = open(p, encoding="utf-8", errors="ignore").read()
tables = re.findall(r"<table.*?</table>", txt, flags=re.S | re.I)
print("jumlah <table>:", len(tables))
t = re.findall(r"<tr>(.*?)</tr>", tables[0], flags=re.S | re.I)
print("jumlah <tr>:", len(t))
for i, row in enumerate(t[:5]):
    cells = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", row, flags=re.S | re.I)
    bersih = [re.sub(r"<[^>]+>", " ", c).strip() for c in cells]
    print(f" baris {i}: n={len(bersih)} ->", bersih)
