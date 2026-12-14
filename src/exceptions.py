"""Hierarki exception kustom untuk aplikasi pencatat keuangan FinTrack."""

from __future__ import annotations


class FinTrackError(Exception):
    """Exception dasar untuk seluruh kesalahan domain dan aplikasi FinTrack."""

    def __init__(self, message: str = "Terjadi kesalahan pada aplikasi FinTrack.") -> None:
        self.message = message
        super().__init__(self.message)


class ValidasiInputError(FinTrackError):
    """Dilemparkan ketika input pengguna tidak memenuhi aturan validasi."""


class DataTidakDitemukanError(FinTrackError):
    """Dilemparkan ketika data yang dicari (akun, kategori, transaksi, anggaran) tidak ada."""


class SaldoTidakCukupError(FinTrackError):
    """Dilemparkan ketika saldo akun tidak mencukupi untuk transaksi pengeluaran."""


class AnggaranTerlampauiError(FinTrackError):
    """Dilemparkan ketika pengeluaran melampaui batas anggaran kategori yang ditetapkan."""


class PenyimpananDatabaseError(FinTrackError):
    """Dilemparkan ketika terjadi kegagalan operasi pada basis data SQLite."""


class EksporLaporanError(FinTrackError):
    """Dilemparkan ketika proses ekspor laporan ke berkas gagal."""