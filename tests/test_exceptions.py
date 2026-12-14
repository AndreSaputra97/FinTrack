"""Unit test untuk hierarki exception kustom FinTrack."""

from __future__ import annotations

from src.exceptions import (
    AnggaranTerlampauiError,
    DataTidakDitemukanError,
    EksporLaporanError,
    FinTrackError,
    PenyimpananDatabaseError,
    SaldoTidakCukupError,
    ValidasiInputError,
)


def test_semua_exception_turunan_fintrack_error() -> None:
    kelas_turunan = [
        ValidasiInputError,
        DataTidakDitemukanError,
        SaldoTidakCukupError,
        AnggaranTerlampauiError,
        PenyimpananDatabaseError,
        EksporLaporanError,
    ]
    for kelas in kelas_turunan:
        err = kelas("Pesan kesalahan uji")
        assert isinstance(err, FinTrackError)
        assert err.message == "Pesan kesalahan uji"