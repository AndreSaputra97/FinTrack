"""Controller untuk rekap laporan keuangan dan ekspor berkas CSV/JSON."""

from __future__ import annotations

import logging
from pathlib import Path

from src.exceptions import FinTrackError
from src.models.transaction import Transaksi
from src.services.finance_service import LayananKeuangan, RingkasanKeuangan
from src.services.report_service import LayananLaporan


class KontrolerLaporan:
    """Menangani pengambilan data rekap dan proses ekspor laporan ke file."""

    def __init__(
        self,
        layanan_keuangan: LayananKeuangan,
        layanan_laporan: LayananLaporan,
        logger: logging.Logger,
    ) -> None:
        self._keuangan = layanan_keuangan
        self._laporan = layanan_laporan
        self._logger = logger

    def muat_rekap(
        self,
        jenis: str | None = None,
        periode: str | None = None,
    ) -> tuple[RingkasanKeuangan, list[Transaksi]]:
        """Mengambil ringkasan dan daftar transaksi untuk ditampilkan di halaman laporan."""
        filter_jenis = None if not jenis or jenis == "Semua" else jenis
        filter_periode = None if not periode or periode == "Semua" else periode
        ringkasan = self._keuangan.hitung_ringkasan(periode=filter_periode)
        daftar = self._keuangan.ambil_daftar_transaksi(
            jenis=filter_jenis,
            periode=filter_periode,
        )
        return ringkasan, daftar

    def ekspor_laporan(
        self,
        format_ekspor: str,
        jenis: str | None = None,
        periode: str | None = None,
        nama_berkas: str | None = None,
    ) -> tuple[bool, str, Path | None]:
        """Mengekspor data transaksi terfilter ke format CSV atau JSON."""
        try:
            filter_jenis = None if not jenis or jenis == "Semua" else jenis
            filter_periode = None if not periode or periode == "Semua" else periode
            data_transaksi = self._keuangan.ambil_daftar_transaksi(
                jenis=filter_jenis,
                periode=filter_periode,
            )
            path_hasil = self._laporan.ekspor_transaksi(
                transaksi_list=data_transaksi,
                format_ekspor=format_ekspor,
                nama_berkas=nama_berkas,
            )
            return True, f"Laporan berhasil diekspor ke:\n{path_hasil}", path_hasil
        except FinTrackError as exc:
            self._logger.error("Ekspor laporan gagal: %s", exc.message)
            return False, exc.message, None