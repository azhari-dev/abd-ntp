# -*- coding: utf-8 -*-
import os
import pymupdf
SRC = os.path.join("PROJEK", "data", "source")
DEV = os.path.join("PROJEK", "_dev")
pdf = pymupdf.open(os.path.join(SRC, "BPS_Statistik_NTP_2025.pdf"))
out = []
for i in range(24, 40):
    out.append(f"\n===== PDF PAGE {i+1} =====\n")
    out.append(pdf[i].get_text())
with open(os.path.join(DEV, "daftar_tabel.txt"), "w", encoding="utf-8") as f:
    f.write("".join(out))
print("saved daftar_tabel.txt")

# dump satu halaman data: cari halaman setelah daftar tabel yang punya banyak angka & '2018=100'
for i in range(40, pdf.page_count):
    txt = pdf[i].get_text()
    if "2018=100" in txt and txt.count("\n") > 40:
        with open(os.path.join(DEV, "sample_table.txt"), "w", encoding="utf-8") as f:
            f.write(f"PAGE {i+1}\n" + txt)
        print("sample data page:", i + 1)
        break
