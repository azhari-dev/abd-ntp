# -*- coding: utf-8 -*-
import os, re, html
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_ntp_provinsi.html"), encoding="utf-8").read()
print("len", len(t), "next_f count", t.count("__next_f"), "Nilai", t.count("Nilai"), "NTP", t.count("NTP"))
idx = [m.start() for m in re.finditer(r'__next_f', t)]
print("positions", idx[:10])
# cetak beberapa potongan sekitar 'NTP'
for m in list(re.finditer(r'NTP', t))[:5]:
    print("----", t[max(0, m.start()-300):m.start()+400].replace('\\n', ' ')[:700])
# cari kata kunci tabel
for kw in ["table", "variabel", "variable", "tabel", "Provinsi", "Bulan", "xlsx", "download", "1900"]:
    print(kw, t.count(kw))
