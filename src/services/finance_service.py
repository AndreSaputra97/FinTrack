"""Lapisan layanan bisnis utama untuk FinTrack (ringkasan, anggaran, dan observer)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from src.exceptions import AnggaranTerlampauiError, ValidasiInputError
from src.models.account import Akun
from src.models.budget import Anggaran
from src.models.category import Kategori
from src.models.transaction import Transaksi, buat_objek_transaksi
from src.repositories.account_repo import AkunRepository
from src.repositories.budget_repo import AnggaranRepository
from src.repositories.category_repo import KategoriRepository
from src.repositories.transaction_repo import TransaksiRepository

ListenerPerubahan = Callable[[str], None]


@dataclass(frozen=True)
class RingkasanKeuangan:
    """Data ringkasan keuangan pada periode atau keseluruhan akun."""

    total_saldo: int
    total_pemasukan: int
    total_pengeluaran: int
    selisih_bersih: int


class LayananKeuangan:
    """Mengorkestrasi logika domain, validasi anggaran, ringkasan, dan notifikasi perubahan."""

    def __init__(
        self,
        akun_repo: AkunRepository,
        kategori_repo: KategoriRepository,
        transaksi_repo: TransaksiRepository,
        anggaran_repo: AnggaranRepository,
    ) -> None:
        self._akun_repo = akun_repo
        self._kategori_repo = kategori_repo
        self._transaksi_repo = transaksi_repo
        self._anggaran_repo = anggaran_repo
        self._listeners: list[ListenerPerubahan] = []

    def berlangganan_perubahan(self, listener: ListenerPerubahan) -> None:
        """Mendaftarkan callback observer ketika data keuangan berubah."""
        if listener not in self._listeners:
            self._listeners.append(listener)

    def _beri_tahu_perubahan(self, peristiwa: str) -> None:
        """Memberi tahu seluruh observer terdaftar bahwa terjadi perubahan data."""
        for listener in list(self._listeners):
            listener(peristiwa)

    def _beri_tahu(self, event: str) -> None:
        """Memberi tahu listener/observer jika terdaftar (aman jika belum dipakai)."""
        listeners = getattr(self, "_listeners", None) or getattr(self, "_observers", None) or ()
        for callback in listeners:
            if callable(callback):
                callback(event)

# Akun
    def ambil_daftar_akun(self) -> list[Akun]:
        """Mengambil seluruh akun terdaftar."""
        return self._akun_repo.ambil_semua()

    def tambah_akun(self, nama: str, jenis: str, saldo_awal: int) -> Akun:
        """Membuat dan menyimpan akun baru."""
        akun = Akun(nama=nama, jenis=jenis, saldo_awal=saldo_awal)
        tersimpan = self._akun_repo.tambah(akun)
        self._beri_tahu_perubahan("akun_ditambah")
        return tersimpan

    def ubah_akun(self, akun_id: int, nama: str, jenis: str, saldo: int) -> None:
        nama_bersih = nama.strip()
        jenis_bersih = jenis.strip()
        if akun_id <= 0:
            raise ValidasiInputError("ID akun tidak valid.")
        if not nama_bersih:
            raise ValidasiInputError("Nama akun wajib diisi.")
        if jenis_bersih not in ("Tunai", "Bank", "E-Wallet"):
            raise ValidasiInputError("Jenis akun tidak valid.")
        if saldo < 0:
            raise ValidasiInputError("Saldo akun tidak boleh kurang dari 0.")

        self._akun_repo.perbarui_info(akun_id, nama_bersih, jenis_bersih, saldo)
        self._beri_tahu("akun_diubah")

    def hapus_akun(self, akun_id: int) -> None:
        if akun_id <= 0:
            raise ValidasiInputError("ID akun tidak valid.")
        self._akun_repo.hapus_berdasarkan_id(akun_id)
        self._beri_tahu("akun_dihapus")


# Kategori
    def ambil_daftar_kategori(self, jenis: str | None = None) -> list[Kategori]:
        """Mengambil daftar kategori transaksi."""
        return self._kategori_repo.ambil_semua(jenis=jenis)

    def ubah_kategori(self, kategori_id: int, nama: str, jenis: str, deskripsi: str = "") -> Kategori:
        nama_bersih = nama.strip()
        jenis_bersih = jenis.strip()
        if kategori_id <= 0:
            raise ValidasiInputError("ID kategori tidak valid.")
        if not nama_bersih:
            raise ValidasiInputError("Nama kategori wajib diisi.")
        if jenis_bersih not in ("Pemasukan", "Pengeluaran"):
            raise ValidasiInputError("Jenis kategori harus Pemasukan atau Pengeluaran.")

        kategori = Kategori(
            nama=nama_bersih,
            jenis=jenis_bersih,
            deskripsi=deskripsi.strip(),
            id_entitas=kategori_id,
        )
        hasil = self._kategori_repo.perbarui(kategori)
        self._beri_tahu("kategori_diubah")
        return hasil

    def hapus_kategori(self, kategori_id: int) -> None:
        if kategori_id <= 0:
            raise ValidasiInputError("ID kategori tidak valid.")
        self._kategori_repo.hapus_berdasarkan_id(kategori_id)
        self._beri_tahu("kategori_dihapus")

    def tambah_kategori(self, nama: str, jenis: str, deskripsi: str = "") -> Kategori:
        """Menambahkan kategori baru."""
        kategori = Kategori(nama=nama, jenis=jenis, deskripsi=deskripsi)
        tersimpan = self._kategori_repo.tambah(kategori)
        self._beri_tahu_perubahan("kategori_ditambah")
        return tersimpan

# Transaksi
    def ambil_daftar_transaksi(
        self,
        jenis: str | None = None,
        periode: str | None = None,
    ) -> list[Transaksi]:
        """Mengambil daftar transaksi dengan filter opsional."""
        return self._transaksi_repo.ambil_semua(jenis=jenis, periode=periode)

    def catat_transaksi(
        self,
        jenis: str,
        tanggal: str,
        keterangan: str,
        nominal: int,
        kategori_id: int,
        akun_id: int,
        cegah_anggaran_lebih: bool = False,
    ) -> Transaksi:
        """Membuat objek transaksi, memeriksa anggaran bila perlu, lalu menyimpan secara atomik."""
        kategori = self._kategori_repo.ambil_berdasarkan_id(kategori_id)
        jenis_bersih = jenis.strip().capitalize()
        if kategori.jenis != jenis_bersih:
            raise ValidasiInputError(
                f"Kategori '{kategori.nama}' bertipe {kategori.jenis}, "
                f"tidak sesuai dengan jenis transaksi {jenis_bersih}."
            )

        transaksi = buat_objek_transaksi(
            jenis=jenis_bersih,
            tanggal=tanggal,
            keterangan=keterangan,
            nominal=nominal,
            kategori_id=kategori_id,
            akun_id=akun_id,
            kategori_nama=kategori.nama,
        )

        if isinstance(transaksi, Transaksi) and transaksi.jenis == "Pengeluaran":
            periode = transaksi.tanggal[:7]
            anggaran_list = self._anggaran_repo.ambil_berdasarkan_periode(periode)
            for ang in anggaran_list:
                if ang.kategori_id == transaksi.kategori_id and ang.apakah_melebihi_batas(
                    transaksi.nominal
                ):
                    if cegah_anggaran_lebih:
                        raise AnggaranTerlampauiError(
                            f"Pengeluaran melebihi anggaran '{ang.kategori_nama}' "
                            f"periode {periode} (sisa Rp{ang.sisa_anggaran:,})."
                        )
                    break

        tersimpan = self._transaksi_repo.tambah_dengan_mutasi_saldo(transaksi)
        self._beri_tahu_perubahan("transaksi_ditambah")
        return tersimpan

    def hapus_transaksi(self, transaksi_id: int) -> None:
        """Menghapus transaksi dan mengembalikan saldo akun."""
        self._transaksi_repo.hapus_dan_kembalikan_saldo(transaksi_id)
        self._beri_tahu_perubahan("transaksi_dihapus")

# Anggaran
    def ambil_daftar_anggaran(self, periode: str) -> list[Anggaran]:
        """Mengambil daftar anggaran pada periode YYYY-MM."""
        return self._anggaran_repo.ambil_berdasarkan_periode(periode)

    def simpan_anggaran(self, kategori_id: int, periode: str, batas_nominal: int) -> Anggaran:
        """Menyimpan atau memperbarui anggaran kategori pada periode tertentu."""
        kategori = self._kategori_repo.ambil_berdasarkan_id(kategori_id)
        if kategori.jenis != "Pengeluaran":
            raise ValidasiInputError("Anggaran hanya dapat ditetapkan untuk kategori Pengeluaran.")
        anggaran = Anggaran(
            kategori_id=kategori_id,
            periode=periode,
            batas_nominal=batas_nominal,
            kategori_nama=kategori.nama,
        )
        tersimpan = self._anggaran_repo.simpan_atau_perbarui(anggaran)
        self._beri_tahu_perubahan("anggaran_diperbarui")
        return tersimpan

    def hapus_anggaran(self, anggaran_id: int) -> None:
        """Menghapus anggaran bulanan berdasarkan ID."""
        if anggaran_id <= 0:
            raise ValidasiInputError("ID anggaran tidak valid.")
        self._anggaran_repo.hapus_berdasarkan_id(anggaran_id)
        self._beri_tahu("anggaran_dihapus")

# Laporan
    def hitung_ringkasan(self, periode: str | None = None) -> RingkasanKeuangan:
        """Menghitung total saldo seluruh akun serta pemasukan dan pengeluaran."""
        akun_list = self._akun_repo.ambil_semua()
        total_saldo = sum(akun.saldo for akun in akun_list)

        transaksi_list = self._transaksi_repo.ambil_semua(periode=periode)
        total_pemasukan = sum(
            trx.nominal for trx in transaksi_list if trx.jenis == "Pemasukan"
        )
        total_pengeluaran = sum(
            trx.nominal for trx in transaksi_list if trx.jenis == "Pengeluaran"
        )
        selisih_bersih = total_pemasukan - total_pengeluaran

        return RingkasanKeuangan(
            total_saldo=total_saldo,
            total_pemasukan=total_pemasukan,
            total_pengeluaran=total_pengeluaran,
            selisih_bersih=selisih_bersih,
        )