# -*- coding: utf-8 -*-
"""Parse data nasional bulanan Kementan (kem_nasbln_YYYY.html)."""
import os
import re
import pandas as pd

RAW = os.path.join("PROJEK", "data", "raw")
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def cel(tr):
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    return [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]


def f(x):
    try:
        return float(x)
    except Exception:
        return None


baris = []
for th in range(2018, 2027):
    path = os.path.join(RAW, f"kem_nasbln_{th}.html")
    if not os.path.exists(path):
        continue
    html = open(path, encoding="utf-8").read()
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
        c = cel(tr)
        if len(c) < 13:
            continue
        label = re.sub(r"\s+", " ", c[0]).strip()
        vals = c[1:14]  # 12 bulan + rata-rata
        # hanya baris label utama
        if not re.search(r"Diterima Petani|Dibayar Petani|Nilai Tukar", label, re.I):
            continue
        for i, m in enumerate(BULAN):
            baris.append({"tahun": th, "bulan": m, "indikator": label,
                          "nilai": f(vals[i]) if i < len(vals) else None})
        baris.append({"tahun": th, "bulan": "Rata-rata", "indikator": label,
                      "nilai": f(vals[12]) if len(vals) > 12 else None})

df = pd.DataFrame(baris)
print(df['indikator'].value_counts())
piv = df[df['indikator'].str.contains('Nilai Tukar', case=False)].pivot_table(
    index='tahun', columns='bulan', values='nilai')
print(piv.to_string())
df.to_csv(os.path.join("PROJEK", "data", "processed", "ntp_nasional_bulanan.csv"),
          index=False, encoding="utf-8-sig")
print("\nter simpan:", df.shape)
