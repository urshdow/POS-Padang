"""Ekspor laporan pesanan & penjualan ke file CSV kompatibel Excel."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from services.database import ROOT_DIR, ambil_pesanan


EXPORT_DIR = ROOT_DIR / "exports"


def export_laporan_penjualan() -> Path:
    """Simpan seluruh data pesanan dari SQLite ke file CSV UTF-8 BOM."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    nama_file = f"laporan_penjualan_{datetime.now():%Y%m%d_%H%M%S}.csv"
    target = EXPORT_DIR / nama_file

    pesanan = ambil_pesanan()
    with target.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Kode Order",
                "Tanggal",
                "Sumber",
                "Pembeli / Pelanggan",
                "Rincian Menu",
                "Metode Bayar",
                "Status Bayar",
                "Status Pesanan",
                "Total (Rp)",
            ]
        )
        for o in pesanan:
            writer.writerow(
                [
                    o.get("kode", ""),
                    o.get("tanggal", ""),
                    "Kasir Penjual" if o.get("sumber") == "penjual" else "Pembeli",
                    o.get("pembeli", ""),
                    o.get("item", ""),
                    o.get("metode", ""),
                    o.get("status_bayar", ""),
                    o.get("status", ""),
                    o.get("total", 0),
                ]
            )
    return target
