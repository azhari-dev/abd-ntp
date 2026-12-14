"""Ambil ulang screenshot website AGRIVISTA untuk paper (viewport 1440x900).

Skrip menyalakan backend FastAPI (yang juga menyajikan frontend/dist terbaru),
membuka setiap halaman dengan Playwright memakai Chrome lokal, lalu menyimpan
tangkapan layar satu layar penuh (bukan full-page) ke output/screenshots/.
Screenshot lama dipindahkan ke output/screenshots/_lama/ agar tidak hilang.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "output" / "screenshots"
LAMA = OUT / "_lama"
PORT = 8123
HOST = f"http://127.0.0.1:{PORT}"

HALAMAN = [
    ("01_ringkasan.png", "/", "Ringkasan"),
    ("02_eksplorasi.png", "/eksplorasi", "Eksplorasi"),
    ("03_clustering.png", "/clustering", "Clustering"),
    ("04_prediksi.png", "/prediksi", "Prediksi"),
    ("05_klasifikasi.png", "/klasifikasi", "Klasifikasi"),
]


def tunggu_server(timeout: float = 60.0) -> None:
    batas = time.time() + timeout
    while time.time() < batas:
        try:
            with urllib.request.urlopen(f"{HOST}/health", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(1.0)
    raise RuntimeError("Backend tidak siap dalam batas waktu")


def arsipkan_lama() -> None:
    LAMA.mkdir(parents=True, exist_ok=True)
    for nama, _, _ in HALAMAN:
        src = OUT / nama
        if src.exists():
            shutil.copy2(src, LAMA / nama)


def main() -> int:
    arsipkan_lama()

    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--app-dir", "backend",
         "--host", "127.0.0.1", "--port", str(PORT), "--log-level", "warning"],
        cwd=str(BASE),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        tunggu_server()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(
                viewport={"width": 1440, "height": 900},
                device_scale_factor=2,
                locale="id-ID",
            )
            page = context.new_page()
            for nama, rute, label in HALAMAN:
                page.goto(HOST + rute, wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(2500)  # beri waktu animasi grafik/peta
                page.screenshot(path=str(OUT / nama), full_page=False)
                print(f"  ✓ {label:12} -> {nama}")
            context.close()
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    print("Selesai. Screenshot ada di", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
