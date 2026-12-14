"""Hierarki model domain Transaksi (induk) serta Pemasukan dan Pengeluaran (turunan)."""

from __future__ import annotations

from abc import abstractmethod
from datetime import datetime

from src.exceptions import ValidasiInputError
from src.models.account import Akun
from src.models.base import EntitasKeuangan


class Transaksi(EntitasKeuangan):
    """Kelas dasar abstrak untuk setiap catatan transaksi keuangan."""

    def __init__(
        self,
        tanggal: str,
        keterangan: str,
        nominal: int,
        kategori_id: int,
        akun_id: int = 1,
        kategori_nama: str = "",
        akun_nama: str = "",
        id_entitas: int | None = None,
    ) -> None:
        super().__init__(id_entitas=id_entitas)
        self._tanggal: str = ""
        self._keterangan: str = ""
        self._nominal: int = 0
        self._kategori_id: int = 0
        self._akun_id: int = 0

        self.tanggal = tanggal
        self.keterangan = keterangan
        self.nominal = nominal
        self.kategori_id = kategori_id
        self.akun_id = akun_id
        self.kategori_nama = kategori_nama
        self.akun_nama = akun_nama

    @property
    def tanggal(self) -> str:
        """Mengembalikan tanggal transaksi berformat YYYY-MM-DD."""
        return self._tanggal

    @tanggal.setter
    def tanggal(self, nilai: str) -> None:
        nilai_bersih = nilai.strip()
        try:
            datetime.strptime(nilai_bersih, "%Y-%m-%d")
        except ValueError as exc:
            raise ValidasiInputError("Format tanggal harus YYYY-MM-DD.") from exc
        self._tanggal = nilai_bersih

    @property
    def keterangan(self) -> str:
        """Mengembalikan deskripsi transaksi."""
        return self._keterangan

    @keterangan.setter
    def keterangan(self, nilai: str) -> None:
        nilai_bersih = nilai.strip()
        if not nilai_bersih:
            raise ValidasiInputError("Keterangan transaksi tidak boleh kosong.")
        self._keterangan = nilai_bersih

    @property
    def nominal(self) -> int:
        """Mengembalikan nominal transaksi dalam Rupiah."""
        return self._nominal

    @nominal.setter
    def nominal(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0:
            raise ValidasiInputError("Nominal transaksi harus berupa angka lebih dari 0.")
        self._nominal = nilai

    @property
    def kategori_id(self) -> int:
        """Mengembalikan ID kategori terkait."""
        return self._kategori_id

    @kategori_id.setter
    def kategori_id(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0:
            raise ValidasiInputError("Kategori transaksi harus dipilih dengan valid.")
        self._kategori_id = nilai

    @property
    def akun_id(self) -> int:
        """Mengembalikan ID akun terkait."""
        return self._akun_id

    @akun_id.setter
    def akun_id(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0:
            raise ValidasiInputError("Akun transaksi harus dipilih dengan valid.")
        self._akun_id = nilai

    @property
    @abstractmethod
    def jenis(self) -> str:
        """Mengembalikan label jenis transaksi ('Pemasukan' atau 'Pengeluaran')."""

    @abstractmethod
    def hitung_dampak_saldo(self) -> int:
        """Mengembalikan nilai bertanda (+/-) terhadap saldo akun."""

    @abstractmethod
    def terapkan_ke_akun(self, akun: Akun) -> None:
        """Menerapkan mutasi saldo transaksi secara polimorfik ke objek Akun."""

    def ringkasan(self) -> str:
        """Mengembalikan ringkasan transaksi satu baris."""
        tanda = "+" if self.hitung_dampak_saldo() >= 0 else "-"
        return f"{self.tanggal} | {self.keterangan} | {tanda}Rp{self.nominal:,.0f}".replace(",", ".")

    def to_dict(self) -> dict[str, object]:
        """Mengonversi objek Transaksi ke dictionary."""
        return {
            "id": self.id_entitas,
            "tanggal": self.tanggal,
            "keterangan": self.keterangan,
            "kategori_id": self.kategori_id,
            "kategori": self.kategori_nama,
            "akun_id": self.akun_id,
            "akun": self.akun_nama,
            "jenis": self.jenis,
            "nominal": self.nominal,
        }


class TransaksiPemasukan(Transaksi):
    """Turunan Transaksi untuk aliran dana masuk."""

    @property
    def jenis(self) -> str:
        return "Pemasukan"

    def hitung_dampak_saldo(self) -> int:
        return self.nominal

    def terapkan_ke_akun(self, akun: Akun) -> None:
        akun.tambah_saldo(self.nominal)


class TransaksiPengeluaran(Transaksi):
    """Turunan Transaksi untuk aliran dana keluar."""

    @property
    def jenis(self) -> str:
        return "Pengeluaran"

    def hitung_dampak_saldo(self) -> int:
        return -self.nominal

    def terapkan_ke_akun(self, akun: Akun) -> None:
        akun.kurangi_saldo(self.nominal)


def buat_objek_transaksi(
    jenis: str,
    tanggal: str,
    keterangan: str,
    nominal: int,
    kategori_id: int,
    akun_id: int = 1,
    kategori_nama: str = "",
    akun_nama: str = "",
    id_entitas: int | None = None,
) -> Transaksi:
    """Factory function untuk membuat instans TransaksiPemasukan atau TransaksiPengeluaran."""
    jenis_bersih = jenis.strip().capitalize()
    if jenis_bersih == "Pemasukan":
        return TransaksiPemasukan(
            tanggal=tanggal,
            keterangan=keterangan,
            nominal=nominal,
            kategori_id=kategori_id,
            akun_id=akun_id,
            kategori_nama=kategori_nama,
            akun_nama=akun_nama,
            id_entitas=id_entitas,
        )
    if jenis_bersih == "Pengeluaran":
        return TransaksiPengeluaran(
            tanggal=tanggal,
            keterangan=keterangan,
            nominal=nominal,
            kategori_id=kategori_id,
            akun_id=akun_id,
            kategori_nama=kategori_nama,
            akun_nama=akun_nama,
            id_entitas=id_entitas,
        )
    raise ValidasiInputError(f"Jenis transaksi tidak dikenali: '{jenis}'.")