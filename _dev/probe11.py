# -*- coding: utf-8 -*-
import os, re, json
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_pub_ntp2025.html"), encoding="utf-8").read()
print("len", len(t))
for kw in ["download", "pdf", "PDF", "7577414", "abstrak", "abstract", "file", "cover", "no_publikasi", "issn", "publication"]:
    print(f"{kw:14s}: {t.count(kw)}")
print("\n-- konteks 'download' --")
for m in list(re.finditer(r'download', t, flags=re.I))[:6]:
    print("  ", t[max(0, m.start()-180):m.start()+200])
print("\n-- konteks 'pdf' --")
for m in list(re.finditer(r'pdf', t, flags=re.I))[:8]:
    print("  ", t[max(0, m.start()-200):m.start()+120])
print("\n-- url 32-hex/hash --")
print(list(dict.fromkeys(re.findall(r'[0-9a-f]{32}', t)))[:10])
print("\n-- semua href unik --")
print(list(dict.fromkeys(re.findall(r'href="([^"]+)"', t)))[:40])
