"""Model domain Anggaran bulanan per kategori pengeluaran."""

from __future__ import annotations

from datetime import datetime

from src.exceptions import ValidasiInputError
from src.models.base import EntitasKeuangan


class Anggaran(EntitasKeuangan):
    """Merepresentasikan batas anggaran pengeluaran pada periode bulan tertentu (YYYY-MM)."""

    def __init__(
        self,
        kategori_id: int,
        periode: str,
        batas_nominal: int,
        terpakai: int = 0,
        kategori_nama: str = "",
        id_entitas: int | None = None,
    ) -> None:
        super().__init__(id_entitas=id_entitas)
        self._kategori_id: int = 0
        self._periode: str = ""
        self._batas_nominal: int = 0
        self._terpakai: int = 0

        self.kategori_id = kategori_id
        self.periode = periode
        self.batas_nominal = batas_nominal
        self.terpakai = terpakai
        self.kategori_nama = kategori_nama

    @property
    def kategori_id(self) -> int:
        """Mengembalikan ID kategori yang dianggarkan."""
        return self._kategori_id

    @kategori_id.setter
    def kategori_id(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0:
            raise ValidasiInputError("Kategori anggaran harus dipilih dengan valid.")
        self._kategori_id = nilai

    @property
    def periode(self) -> str:
        """Mengembalikan periode anggaran berformat YYYY-MM."""
        return self._periode

    @periode.setter
    def periode(self, nilai: str) -> None:
        nilai_bersih = nilai.strip()
        try:
            datetime.strptime(nilai_bersih, "%Y-%m")
        except ValueError as exc:
            raise ValidasiInputError("Format periode anggaran harus YYYY-MM.") from exc
        self._periode = nilai_bersih

    @property
    def batas_nominal(self) -> int:
        """Mengembalikan pagu maksimal anggaran."""
        return self._batas_nominal

    @batas_nominal.setter
    def batas_nominal(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0:
            raise ValidasiInputError("Batas anggaran harus lebih dari 0.")
        self._batas_nominal = nilai

    @property
    def terpakai(self) -> int:
        """Mengembalikan total realisasi pengeluaran pada periode anggaran."""
        return self._terpakai

    @terpakai.setter
    def terpakai(self, nilai: int) -> None:
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai < 0:
            raise ValidasiInputError("Nominal terpakai tidak boleh negatif.")
        self._terpakai = nilai

    @property
    def sisa_anggaran(self) -> int:
        """Menghitung selisih antara batas anggaran dan realisasi terpakai."""
        return self._batas_nominal - self._terpakai

    @property
    def persentase_terpakai(self) -> float:
        """Menghitung persentase pemakaian anggaran (0-100+)."""
        return round((self._terpakai / self._batas_nominal) * 100, 1)

    def apakah_melebihi_batas(self, tambahan_pengeluaran: int = 0) -> bool:
        """Memeriksa apakah anggaran telah atau akan terlampaui."""
        return (self._terpakai + tambahan_pengeluaran) > self._batas_nominal

    def ringkasan(self) -> str:
        """Mengembalikan ringkasan status pemakaian anggaran."""
        label = self.kategori_nama or f"Kategori #{self.kategori_id}"
        return (
            f"{label} ({self.periode}): Rp{self.terpakai:,.0f} / "
            f"Rp{self.batas_nominal:,.0f} ({self.persentase_terpakai}%)"
        ).replace(",", ".")

    def to_dict(self) -> dict[str, object]:
        """Mengonversi objek Anggaran ke dictionary."""
        return {
            "id": self.id_entitas,
            "kategori_id": self.kategori_id,
            "kategori": self.kategori_nama,
            "periode": self.periode,
            "batas_nominal": self.batas_nominal,
            "terpakai": self.terpakai,
            "sisa_anggaran": self.sisa_anggaran,
            "persentase_terpakai": self.persentase_terpakai,
        }