"""Endpoint hasil clustering provinsi."""

from __future__ import annotations

from fastapi import APIRouter

from .. import state

router = APIRouter(prefix="/clusters", tags=["clustering"])


@router.get("")
def clusters() -> dict:
    """Kembalikan hasil K-Means beserta data untuk peta dan tabel."""
    return state.METADATA["cluster"]
