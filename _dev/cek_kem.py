# -*- coding: utf-8 -*-
"""Hitung jumlah td per baris & cek konsistensi NTP = IT/IB pada tabel Kementan."""
import os, re

SRC = os.path.join("PROJEK", "data", "source")


def rows_of(nama):
    html = open(os.path.join(SRC, nama), encoding="utf-8", errors="ignore").read()
    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I)
    out = []
    for tr in trs:
        tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
        vals = [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]
        out.append(vals)
    return out


for nama in ["kementan_provgab_2018_2025.xls", "kementan_nasgab_2018_2025.xls",
             "kementan_nasgab_detail_2018_2025.xls"]:
    print("=" * 60)
    print(nama)
    r = rows_of(nama)
    for i, v in enumerate(r[:4]):
        print(" baris", i, "n=", len(v))
    # sebaran jumlah kolom
    from collections import Counter
    print(" sebaran n:", Counter(len(x) for x in r))

# Cek provgab baris ACEH
r = rows_of("kementan_provgab_2018_2025.xls")
print("\nACEH mentah:", r[2])
print("SUMATERA UTARA:", r[3])

# uji hipotesis: tahun 2018 = grup pertama
for prov_i in [2, 3, 14]:
    row = r[prov_i]
    nama = row[0]
    vals = row[1:]
    print("\n--", nama, "| jumlah nilai:", len(vals))
    for off in range(4):
        ok = 0
        for g in range(off, len(vals) - 3, 4):
            it, ib, ntp = vals[g], vals[g + 1], vals[g + 2]
            try:
                if abs(float(it) / float(ib) * 100 - float(ntp)) < 0.6:
                    ok += 1
            except Exception:
                pass
        print("   offset", off, "grup cocok:", ok)
