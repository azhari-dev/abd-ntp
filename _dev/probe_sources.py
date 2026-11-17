# -*- coding: utf-8 -*-
"""Probe sumber data NTP: Kementan 11ap + BPS."""
import re
import requests

H = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
}

print("=== 1. Kementan 11ap.pertanian.go.id/ntp ===")
try:
    r = requests.get("https://11ap.pertanian.go.id/ntp", timeout=30, headers=H)
    print("status", r.status_code, "len", len(r.text))
    for pat in [r'action="[^"]+"', r'url:\s*"[^"]+"', r'\$\.(?:get|post)\([^)]{0,150}',
                r'src="[^"]+\.js[^"]*"', r'<select[^>]*name="[^"]*"', r'href="[^"]+\.(?:xls|xlsx|csv|json)[^"]*"']:
        found = re.findall(pat, r.text)
        if found:
            print(f"  [{pat}] -> {found[:12]}")
except Exception as e:
    print("err", e)

print("\n=== 2. BPS Web API tanpa key (cek format) ===")
for u in [
    "https://webapi.bps.go.id/v1/api/list/model/subject/domain/0000/key/",
    "https://webapi.bps.go.id/v1/api/list/model/var/domain/0000/key/",
]:
    try:
        r = requests.get(u, timeout=25, headers=H)
        print(u, "->", r.status_code, r.text[:200])
    except Exception as e:
        print(u, "ERR", e)

print("\n=== 3. BPS statistics-table dengan header browser ===")
for u in [
    "https://www.bps.go.id/id/statistics-table?subject=517",
    "https://www.bps.go.id/id/statistics-table/2/NTYrIzI=/nilai-tukar-petani-menurut-provinsi.html",
]:
    try:
        r = requests.get(u, timeout=30, headers=H)
        print(u, "->", r.status_code, "len", len(r.text))
        if r.status_code == 200:
            ids = re.findall(r'\/v1\/api\/list\/model\/(?:data|var)[^"\']{0,160}', r.text)
            print("   endpoint:", ids[:5])
    except Exception as e:
        print(u, "ERR", e)
