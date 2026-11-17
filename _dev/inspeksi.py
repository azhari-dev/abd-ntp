# -*- coding: utf-8 -*-
"""Inspeksi cepat isi file .xls (HTML) Kementan dan JSON raw BPS."""
import os, json, io
import pandas as pd

SRC = os.path.join("PROJEK", "data", "source")
RAW = os.path.join("PROJEK", "data", "raw")


def baca_xls(nama):
    path = os.path.join(SRC, nama)
    print("=" * 70)
    print("FILE:", nama)
    try:
        r = pd.read_html(path, flavor="bs4")
        print("jumlah tabel:", len(r))
        for i, t in enumerate(r):
            print("--- tabel", i, "shape", t.shape)
            print(t.head(8).to_string())
    except Exception as e:
        print("GAGAL read_html:", e)
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            print(f.read()[:800])


for n in ["kementan_nasgab_2018_2025.xls",
          "kementan_nasgab_detail_2018_2025.xls",
          "kementan_provgab_2018_2025.xls"]:
    baca_xls(n)

print("\n" + "#" * 70)
print("JSON RAW")
for f in os.listdir(RAW):
    if f.endswith(".json"):
        p = os.path.join(RAW, f)
        print("-", f, os.path.getsize(p), "bytes")
        try:
            d = json.load(open(p, encoding="utf-8"))
            if isinstance(d, list):
                print("   list len", len(d), "contoh:", json.dumps(d[0], ensure_ascii=False)[:300])
            elif isinstance(d, dict):
                print("   dict keys:", list(d.keys())[:20])
                for k in list(d.keys())[:3]:
                    print("     ", k, "=>", str(d[k])[:200])
        except Exception as e:
            print("   GAGAL json:", e)
