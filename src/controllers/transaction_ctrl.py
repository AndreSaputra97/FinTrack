"""Controller untuk alur pengelolaan data transaksi pada FinTrack."""

from __future__ import annotations

import logging

from src.exceptions import FinTrackError
from src.models.transaction import Transaksi
from src.services.finance_service import LayananKeuangan


class KontrolerTransaksi:
    """Menangani permintaan CRUD transaksi dari View menuju LayananKeuangan."""

    def __init__(
        self,
        layanan_keuangan: LayananKeuangan,
        logger: logging.Logger,
    ) -> None:
        self._keuangan = layanan_keuangan
        self._logger = logger

    def muat_transaksi(
        self,
        jenis: str | None = None,
        periode: str | None = None,
    ) -> list[Transaksi]:
        """Memuat daftar transaksi sesuai filter jenis atau periode (YYYY-MM)."""
        filter_jenis = None if not jenis or jenis == "Semua" else jenis
        filter_periode = None if not periode or periode == "Semua" else periode
        return self._keuangan.ambil_daftar_transaksi(
            jenis=filter_jenis,
            periode=filter_periode,
        )

    def simpan_transaksi(
        self,
        jenis: str,
        tanggal: str,
        keterangan: str,
        nominal_teks: str,
        kategori_id: int | None,
        akun_id: int | None,
        cegah_anggaran_lebih: bool = False,
    ) -> tuple[bool, str]:
        """Mengonversi input form, menyimpan transaksi, dan mengembalikan status operasi."""
        try:
            if kategori_id is None or kategori_id <= 0:
                return False, "Silakan pilih kategori transaksi terlebih dahulu."
            if akun_id is None or akun_id <= 0:
                return False, "Silakan pilih akun transaksi terlebih dahulu."

            bersih = nominal_teks.strip().replace(".", "").replace(",", "")
            if not bersih:
                return False, "Nominal transaksi wajib diisi."
            nominal = int(bersih)

            trx = self._keuangan.catat_transaksi(
                jenis=jenis,
                tanggal=tanggal,
                keterangan=keterangan,
                nominal=nominal,
                kategori_id=kategori_id,
                akun_id=akun_id,
                cegah_anggaran_lebih=cegah_anggaran_lebih,
            )
            self._logger.info(
                "Transaksi dicatat: ID=%s | %s | %s | Rp%d",
                trx.id_entitas,
                trx.jenis,
                trx.keterangan,
                trx.nominal,
            )
            return True, "Transaksi berhasil disimpan dan saldo akun diperbarui."
        except ValueError:
            return False, "Nominal harus berupa angka Rupiah yang valid."
        except FinTrackError as exc:
            self._logger.warning("Gagal menyimpan transaksi: %s", exc.message)
            return False, exc.message

    def hapus_transaksi(self, transaksi_id: int) -> tuple[bool, str]:
        """Menghapus transaksi berdasarkan ID dan mengembalikan saldo akun."""
        try:
            self._keuangan.hapus_transaksi(transaksi_id)
            self._logger.info("Transaksi dihapus: ID=%d", transaksi_id)
            return True, "Transaksi berhasil dihapus dan saldo akun dikembalikan."
        except FinTrackError as exc:
            self._logger.warning("Gagal menghapus transaksi ID=%d: %s", transaksi_id, exc.message)
            return False, exc.message