"""Endpoint benchmark waktu komputasi pandas vs Apache Spark."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from fastapi import APIRouter, Query

from .. import state

router = APIRouter(prefix="/benchmark", tags=["benchmark"])


@router.get("")
def benchmark(ulang: int = Query(default=3, ge=1, le=10)) -> dict:
    """Jalankan benchmark ETL/agregasi yang sama pada pandas dan PySpark."""
    # Import lokal agar startup API tetap cepat walau Spark/JDK belum siap.
    backend_dir = Path(__file__).resolve().parents[2]
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    from benchmark_spark import jalankan_benchmark

    hasil = jalankan_benchmark(state.BASE, ulang=ulang)
    # Fallback: jika Spark gagal di lingkungan deploy, pakai hasil benchmark tersimpan.
    if not hasil.get("spark_info", {}).get("tersedia"):
        cache = state.BASE / "output" / "benchmark_spark.json"
        if cache.exists():
            try:
                tersimpan = json.loads(cache.read_text(encoding="utf-8"))
                if tersimpan.get("spark_info", {}).get("tersedia"):
                    tersimpan["catatan_cache"] = (
                        "Spark tidak tersedia di lingkungan ini; menampilkan hasil benchmark tersimpan."
                    )
                    tersimpan["spark_info_runtime"] = hasil.get("spark_info")
                    return tersimpan
            except Exception:
                pass
    return hasil
