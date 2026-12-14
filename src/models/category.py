"""Model domain Kategori transaksi."""

from __future__ import annotations

from src.exceptions import ValidasiInputError
from src.models.base import EntitasKeuangan

JENIS_KATEGORI_VALID = {"Pemasukan", "Pengeluaran"}


class Kategori(EntitasKeuangan):
    """Merepresentasikan kategori pemasukan atau pengeluaran."""

    def __init__(
        self,
        nama: str,
        jenis: str = "Pengeluaran",
        deskripsi: str = "",
        id_entitas: int | None = None,
    ) -> None:
        super().__init__(id_entitas=id_entitas)
        self._nama: str = ""
        self._jenis: str = ""
        self._deskripsi: str = ""

        self.nama = nama
        self.jenis = jenis
        self.deskripsi = deskripsi

    @property
    def nama(self) -> str:
        """Mengembalikan nama kategori."""
        return self._nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        nilai_bersih = nilai.strip()
        if not nilai_bersih:
            raise ValidasiInputError("Nama kategori tidak boleh kosong.")
        self._nama = nilai_bersih

    @property
    def jenis(self) -> str:
        """Mengembalikan jenis kategori ('Pemasukan' atau 'Pengeluaran')."""
        return self._jenis

    @jenis.setter
    def jenis(self, nilai: str) -> None:
        nilai_bersih = nilai.strip().capitalize()
        if nilai_bersih not in JENIS_KATEGORI_VALID:
            raise ValidasiInputError("Jenis kategori harus 'Pemasukan' atau 'Pengeluaran'.")
        self._jenis = nilai_bersih

    @property
    def deskripsi(self) -> str:
        """Mengembalikan keterangan tambahan kategori."""
        return self._deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai: str) -> None:
        self._deskripsi = nilai.strip()

    def ringkasan(self) -> str:
        """Mengembalikan ringkasan kategori."""
        return f"[{self.jenis}] {self.nama}"

    def to_dict(self) -> dict[str, object]:
        """Mengonversi objek Kategori ke dictionary."""
        return {
            "id": self.id_entitas,
            "nama": self.nama,
            "jenis": self.jenis,
            "deskripsi": self.deskripsi,
        }