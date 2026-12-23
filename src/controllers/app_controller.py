"""Controller utama aplikasi untuk navigasi halaman dan koordinasi state FinTrack."""

from __future__ import annotations

import logging
from typing import Callable

from src.exceptions import ValidasiInputError
from src.exceptions import FinTrackError
from src.models.account import Akun
from src.models.category import Kategori
from src.services.finance_service import LayananKeuangan, RingkasanKeuangan


class KontrolerAplikasi:
    """Mengelola navigasi halaman, ringkasan keuangan, serta data referensi utama."""

    def __init__(
        self,
        layanan_keuangan: LayananKeuangan,
        logger: logging.Logger,
    ) -> None:
        self._keuangan = layanan_keuangan
        self._logger = logger
        self._halaman_aktif: str = "Dashboard"
        self._nav_callbacks: list[Callable[[str], None]] = []

    @property
    def halaman_aktif(self) -> str:
        """Mengembalikan nama halaman yang sedang aktif."""
        return self._halaman_aktif

    def daftarkan_callback_navigasi(self, callback: Callable[[str], None]) -> None:
        """Mendaftarkan fungsi callback saat halaman berubah."""
        if callback not in self._nav_callbacks:
            self._nav_callbacks.append(callback)

    def pindah_halaman(self, nama_halaman: str) -> None:
        """Mengubah halaman aktif dan memberi tahu view yang terdaftar."""
        self._halaman_aktif = nama_halaman
        for cb in list(self._nav_callbacks):
            cb(nama_halaman)

    def muat_ringkasan(self, periode: str | None = None) -> RingkasanKeuangan:
        """Mengambil data ringkasan saldo, pemasukan, dan pengeluaran."""
        return self._keuangan.hitung_ringkasan(periode=periode)

# Akun
    def muat_akun(self) -> list[Akun]:
        """Mengambil daftar akun keuangan."""
        return self._keuangan.ambil_daftar_akun()

    def tambah_akun(self, nama: str, jenis: str, saldo_awal_teks: str) -> tuple[bool, str]:
        """Memvalidasi input dan menambahkan akun baru melalui layanan keuangan."""
        try:
            bersih = saldo_awal_teks.strip().replace(".", "").replace(",", "")
            if not bersih:
                saldo_awal = 0
            else:
                saldo_awal = int(bersih)
            akun = self._keuangan.tambah_akun(nama=nama, jenis=jenis, saldo_awal=saldo_awal)
            self._logger.info("Akun baru ditambahkan: %s (ID=%s)", akun.nama, akun.id_entitas)
            return True, f"Akun '{akun.nama}' berhasil ditambahkan."
        except ValueError:
            return False, "Saldo awal harus berupa angka bulat yang valid."
        except FinTrackError as exc:
            self._logger.warning("Gagal menambah akun: %s", exc.message)
            return False, exc.message

    def ubah_akun(
        self, akun_id: int, nama: str, jenis: str, saldo_teks: str | int
    ) -> tuple[bool, str]:
        try:
            if isinstance(saldo_teks, int):
                saldo = saldo_teks
            else:
                bersih = saldo_teks.strip().replace(".", "").replace(",", "").replace("Rp", "").replace("rp", "")
                if not bersih:
                    raise ValidasiInputError("Saldo akun wajib diisi.")
                saldo = int(bersih)

            self._keuangan.ubah_akun(akun_id, nama, jenis, saldo)
            self._logger.info("Akun diubah: ID=%d, saldo=%d", akun_id, saldo)
            return True, "Akun berhasil diperbarui."
        except ValueError:
            return False, "Saldo akun harus berupa angka bulat."
        except FinTrackError as exc:
            self._logger.warning("Gagal ubah akun ID=%d: %s", akun_id, exc.message)
            return False, exc.message

    def hapus_akun(self, akun_id: int) -> tuple[bool, str]:
        try:
            self._keuangan.hapus_akun(akun_id)
            self._logger.info("Akun dihapus: ID=%d", akun_id)
            return True, "Akun berhasil dihapus."
        except FinTrackError as exc:
            self._logger.warning("Gagal hapus akun ID=%d: %s", akun_id, exc.message)
            return False, exc.message

# Kategori
    def muat_kategori(self, jenis: str | None = None) -> list[Kategori]:
        """Mengambil daftar kategori berdasarkan jenis opsional."""
        return self._keuangan.ambil_daftar_kategori(jenis=jenis)

    def tambah_kategori(
        self,
        nama: str,
        jenis: str,
        deskripsi: str = "",
    ) -> tuple[bool, str]:
        """Menambahkan kategori baru ke sistem."""
        try:
            kategori = self._keuangan.tambah_kategori(
                nama=nama,
                jenis=jenis,
                deskripsi=deskripsi,
            )
            self._logger.info(
                "Kategori baru ditambahkan: %s [%s]",
                kategori.nama,
                kategori.jenis,
            )
            return True, f"Kategori '{kategori.nama}' berhasil ditambahkan."
        except FinTrackError as exc:
            self._logger.warning("Gagal menambah kategori: %s", exc.message)
            return False, exc.message
    def ubah_kategori(
        self, kategori_id: int, nama: str, jenis: str, deskripsi: str = ""
    ) -> tuple[bool, str]:
        try:
            self._keuangan.ubah_kategori(kategori_id, nama, jenis, deskripsi)
            self._logger.info("Kategori diubah: ID=%d", kategori_id)
            return True, "Kategori berhasil diperbarui."
        except FinTrackError as exc:
            self._logger.warning("Gagal ubah kategori ID=%d: %s", kategori_id, exc.message)
            return False, exc.message

    def hapus_kategori(self, kategori_id: int) -> tuple[bool, str]:
        try:
            self._keuangan.hapus_kategori(kategori_id)
            self._logger.info("Kategori dihapus: ID=%d", kategori_id)
            return True, "Kategori berhasil dihapus."
        except FinTrackError as exc:
            self._logger.warning("Gagal hapus kategori ID=%d: %s", kategori_id, exc.message)
            return False, exc.message