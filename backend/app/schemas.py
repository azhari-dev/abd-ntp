"""Skema request/response untuk API NTP."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class KlasifikasiRequest(BaseModel):
    """Permintaan klasifikasi arah NTP bulan berikutnya."""

    level: Literal["nasional", "provinsi"] = "nasional"
    provinsi: Optional[str] = None
    bulan: Optional[str] = Field(
        default=None, description="Bulan acuan format YYYY-MM; kosong = bulan terakhir"
    )
