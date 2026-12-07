"""Entry point FastAPI untuk website AGRIVISTA.

API tersedia di /api, sedangkan build React disajikan dari frontend/dist
sebagai satu layanan agar mudah di-deploy.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .routers import benchmark, classification, clustering, data, forecast

BASE = Path(__file__).resolve().parents[2]
DIST = BASE / "frontend" / "dist"

app = FastAPI(
    title="AGRIVISTA API",
    description=(
        "API AGRIVISTA (Agricultural Value Insight & Analytics): EDA NTP, "
        "clustering, prediksi, klasifikasi, dan benchmark pandas vs Spark."
    ),
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(data.router, prefix="/api")
app.include_router(clustering.router, prefix="/api")
app.include_router(forecast.router, prefix="/api")
app.include_router(classification.router, prefix="/api")
app.include_router(benchmark.router, prefix="/api")


@app.get("/health")
def health() -> dict:
    """Pengecekan singkat bahwa layanan aktif."""
    return {"status": "ok", "frontend_build": (DIST / "index.html").exists()}


if (DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/{full_path:path}")
def spa(full_path: str):
    """Serve build React, termasuk routing sisi klien."""
    if full_path.startswith("api/"):
        return JSONResponse(status_code=404, content={"detail": "Endpoint tidak ditemukan"})

    berkas = DIST / full_path
    if full_path and berkas.is_file():
        return FileResponse(berkas)

    index = DIST / "index.html"
    if index.exists():
        return FileResponse(index)

    return HTMLResponse(
        "<h1>Frontend belum dibuild</h1>"
        "<p>Jalankan <code>npm install &amp;&amp; npm run build</code> di folder frontend.</p>",
        status_code=200,
    )
