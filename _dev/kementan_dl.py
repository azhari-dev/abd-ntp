# -*- coding: utf-8 -*-
import os, io, requests
import pandas as pd
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Referer": "https://11ap.pertanian.go.id/ntp"}
B = "https://11ap.pertanian.go.id/ntp/"
SRC = os.path.join("PROJEK", "data", "source")
os.makedirs(SRC, exist_ok=True)

targets = {
    "kementan_nasgab_2018_2025.xls": "nasgab_excel.php?dasar=2018&tahun1=2018&tahun2=2025",
    "kementan_nasgab_detail_2018_2025.xls": "nasgab_tahundetail_excel.php?dasar=2018&tahun1=2018&tahun2=2025",
    "kementan_provgab_2018_2025.xls": "provgab_excel.php?dasar=2018&tahun1=2018&tahun2=2025",
}
for fn, q in targets.items():
    r = requests.get(B + q, timeout=90, headers=H)
    raw = r.content
    with open(os.path.join(SRC, fn), "wb") as f:
        f.write(raw)
    print(f"\n===== {fn} ({len(raw)} bytes) =====")
    print("head bytes:", raw[:80])
    try:
        tbls = pd.read_html(io.BytesIO(raw))
        print("jumlah tabel (read_html):", len(tbls))
        for i, t in enumerate(tbls):
            print(f"  tabel {i}: shape {t.shape}")
            print(t.head(8).to_string()[:1400])
    except Exception as e:
        print("read_html gagal:", repr(e)[:300])
