# -*- coding: utf-8 -*-
import os, re
import pymupdf
SRC = os.path.join("PROJEK", "data", "source")
pdf = pymupdf.open(os.path.join(SRC, "BPS_Statistik_NTP_2025.pdf"))

print("=== DAFTAR TABEL (p30-36) ===")
buf = ""
for i in range(29, 36):
    buf += pdf[i].get_text()
# ambil judul tabel utama (pola 'Tabel x.y')
for m in re.findall(r'([0-9]+\.[0-9]+(?:\.[0-9]+)?)\s*\n?(Nilai Tukar Petani[^\n]{0,120})', buf):
    print("  ", m[0], "|", m[1][:110])
print("\n(total baris ditemukan:", len(re.findall(r'Nilai Tukar Petani', buf)), ")")

# cari halaman tabel contoh: cari '2018=100' di semua halaman (batasi)
print("\n=== halaman dgn '2018=100' (10 pertama) ===")
cnt = 0
for i in range(36, pdf.page_count):
    txt = pdf[i].get_text()
    if "2018=100" in txt:
        cnt += 1
        if cnt <= 10:
            print("  hlm", i + 1, txt.strip().split(chr(10))[0][:100])
print("total halaman '2018=100':", cnt)
