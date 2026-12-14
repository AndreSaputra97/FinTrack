"""Model domain Akun keuangan pengguna."""

from __future__ import annotations

from src.exceptions import SaldoTidakCukupError, ValidasiInputError
from src.models.base import EntitasKeuangan


class Akun(EntitasKeuangan):
    """Merepresentasikan rekening atau dompet keuangan pengguna (mis. Tunai, Bank, E-Wallet)."""

    def __init__(
        self,
        nama: str,
        saldo_awal: int = 0,
        jenis: str = "Tunai",
        id_entitas: int | None = None,
    ) -> None:
        super().__init__(id_entitas=id_entitas)
        self._nama: str = ""
        self._jenis: str = ""
        self._saldo: int = 0

        self.nama = nama
        self.jenis = jenis
        self.saldo = saldo_awal

    @property
    def nama(self) -> str:
        """Mengembalikan nama akun."""
        return self._nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        nilai_bersih = nilai.strip()
        if not nilai_bersih:
            raise ValidasiInputError("Nama akun tidak boleh kosong.")
        self._nama = nilai_bersih

    @property
    def jenis(self) -> str:
        """Mengembalikan jenis akun."""
        return self._jenis

    @jenis.setter
    def jenis(self, nilai: str) -> None:
        nilai_bersih = nilai.strip()
        if not nilai_bersih:
            raise ValidasiInputError("Jenis akun tidak boleh kosong.")
        self._jenis = nilai_bersih

    @property
    def saldo(self) -> int:
        """Mengembalikan saldo saat ini dalam satuan Rupiah."""
        return self._saldo

    @saldo.setter
    def saldo(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai < 0:
            raise ValidasiInputError("Saldo akun tidak boleh bernilai negatif.")
        self._saldo = nilai

    def tambah_saldo(self, nominal: int) -> None:
        """Menambahkan nominal pemasukan ke saldo akun."""
        if nominal <= 0:
            raise ValidasiInputError("Nominal penambahan saldo harus lebih dari 0.")
        self._saldo += nominal

    def kurangi_saldo(self, nominal: int) -> None:
        """Mengurangi saldo akun sesuai nominal pengeluaran."""
        if nominal <= 0:
            raise ValidasiInputError("Nominal pengurangan saldo harus lebih dari 0.")
        if nominal > self._saldo:
            raise SaldoTidakCukupError(
                f"Saldo akun '{self.nama}' tidak mencukupi (tersedia Rp{self._saldo:,})."
            )
        self._saldo -= nominal

    def ringkasan(self) -> str:
        """Mengembalikan ringkasan identitas dan saldo akun."""
        return f"{self.nama} ({self.jenis}) - Saldo: Rp{self.saldo:,.0f}".replace(",", ".")

    def to_dict(self) -> dict[str, object]:
        """Mengonversi objek Akun ke dictionary."""
        return {
            "id": self.id_entitas,
            "nama": self.nama,
            "jenis": self.jenis,
            "saldo": self.saldo,
        }