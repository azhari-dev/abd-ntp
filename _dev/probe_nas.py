# -*- coding: utf-8 -*-
"""Cari endpoint data nasional bulanan & subsektor di Kementan."""
import requests, re, os

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/"}
for p in ["nasgab_bln.php", "nas_subsektor_bln.php", "prov_subsektor_bln.php"]:
    try:
        t = requests.get("https://11ap.pertanian.go.id/ntp/" + p, timeout=40, headers=H).text
        urls = re.findall(r'url\s*:\s*["\']([^"\']+)["\']', t)
        print("==", p, "->", urls)
    except Exception as e:
        print(p, "ERR", e)
