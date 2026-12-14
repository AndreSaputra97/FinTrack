"""Kontrak abstrak (ABC) dan Protocol untuk model domain FinTrack."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


class EntitasKeuangan(ABC):
    """Abstract Base Class untuk entitas domain yang memiliki identitas unik."""

    def __init__(self, id_entitas: int | None = None) -> None:
        self._id_entitas: int | None = None
        if id_entitas is not None:
            self.id_entitas = id_entitas

    @property
    def id_entitas(self) -> int | None:
        """Mengembalikan ID unik entitas."""
        return self._id_entitas

    @id_entitas.setter
    def id_entitas(self, nilai: int | None) -> None:
        """Menetapkan ID entitas dengan validasi bilangan bulat positif."""
        if nilai is not None and (isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0):
            raise ValueError("ID entitas harus berupa bilangan bulat positif.")
        self._id_entitas = nilai

    @abstractmethod
    def ringkasan(self) -> str:
        """Mengembalikan ringkasan teks singkat dari entitas."""


@runtime_checkable
class DapatDiekspor(Protocol):
    """Protocol struktural untuk objek yang dapat diubah menjadi representasi dictionary."""

    def to_dict(self) -> dict[str, object]:
        """Mengonversi objek menjadi dictionary siap serialisasi."""
        ...