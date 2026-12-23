"""Controller untuk alur pengelolaan anggaran bulanan per kategori."""

from __future__ import annotations

import logging

from src.exceptions import FinTrackError
from src.models.budget import Anggaran
from src.services.finance_service import LayananKeuangan


class KontrolerAnggaran:
    """Menjembatani View Anggaran dengan LayananKeuangan."""

    def __init__(
        self,
        layanan_keuangan: LayananKeuangan,
        logger: logging.Logger,
    ) -> None:
        self._keuangan = layanan_keuangan
        self._logger = logger

    def muat_anggaran(self, periode: str) -> list[Anggaran]:
        """Mengambil daftar anggaran pada periode YYYY-MM."""
        return self._keuangan.ambil_daftar_anggaran(periode.strip())

    def simpan_anggaran(
        self,
        kategori_id: int | None,
        periode: str,
        batas_teks: str,
    ) -> tuple[bool, str]:
        """Memvalidasi dan menyimpan batas anggaran bulanan."""
        try:
            if kategori_id is None or kategori_id <= 0:
                return False, "Silakan pilih kategori pengeluaran."

            bersih = batas_teks.strip().replace(".", "").replace(",", "")
            if not bersih:
                return False, "Batas anggaran wajib diisi."
            batas_nominal = int(bersih)

            anggaran = self._keuangan.simpan_anggaran(
                kategori_id=kategori_id,
                periode=periode,
                batas_nominal=batas_nominal,
            )
            self._logger.info(
                "Anggaran disimpan: %s (%s) = Rp%d",
                anggaran.kategori_nama,
                anggaran.periode,
                anggaran.batas_nominal,
            )
            return True, f"Anggaran periode {anggaran.periode} berhasil disimpan."
        except ValueError:
            return False, "Batas anggaran harus berupa angka yang valid."
        except FinTrackError as exc:
            self._logger.warning("Gagal menyimpan anggaran: %s", exc.message)
            return False, exc.message

    def hapus_anggaran(self, anggaran_id: int) -> tuple[bool, str]:
        """Menghapus anggaran berdasarkan ID dan mengembalikan status operasi."""
        try:
            self._keuangan.hapus_anggaran(anggaran_id)
            self._logger.info("Anggaran dihapus: ID=%d", anggaran_id)
            return True, "Anggaran berhasil dihapus."
        except FinTrackError as exc:
            self._logger.warning("Gagal menghapus anggaran ID=%d: %s", anggaran_id, exc.message)
            return False, exc.message