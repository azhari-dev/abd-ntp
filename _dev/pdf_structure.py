# -*- coding: utf-8 -*-
import os, re
import pymupdf
SRC = os.path.join("PROJEK", "data", "source")
pdf = pymupdf.open(os.path.join(SRC, "BPS_Statistik_NTP_2025.pdf"))
print("halaman:", pdf.page_count)
toc = pdf.get_toc()
print("TOC entries:", len(toc))
for lvl, title, pno in toc[:60]:
    print(f"  {'  '*(lvl-1)}{title}  (hlm {pno})")
# cari halaman berisi kata kunci
print("\n--- halaman dengan 'menurut Provinsi' / 'Provinsi' ---")
for i in range(pdf.page_count):
    txt = pdf[i].get_text()
    if re.search(r'Provinsi', txt) and re.search(r'Tabel|Tabel', txt):
        pass
# ringkas: halaman yang mengandung 'Tabel'
hits = []
for i in range(pdf.page_count):
    txt = pdf[i].get_text()
    m = re.findall(r'Tabel\s+\d+[^\n]{0,90}', txt)
    if m:
        hits.append((i + 1, m[:2]))
print("halaman dgn label Tabel:", len(hits))
for pno, m in hits[:40]:
    print("  hlm", pno, m)
