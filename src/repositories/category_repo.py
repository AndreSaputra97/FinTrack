"""Repository untuk operasi CRUD dan query tabel kategori pada SQLite."""

from __future__ import annotations

import sqlite3

from src.exceptions import DataTidakDitemukanError, PenyimpananDatabaseError
from src.models.category import Kategori
from src.repositories.database import DatabaseManager


class KategoriRepository:
    """Menangani akses data persisten untuk entitas Kategori."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager

    def ambil_semua(self, jenis: str | None = None) -> list[Kategori]:
        """Mengambil seluruh kategori, opsional difilter berdasarkan jenis."""
        try:
            with self._db.transaction() as cursor:
                if jenis:
                    cursor.execute(
                        "SELECT id, nama, jenis, deskripsi FROM kategori WHERE jenis = ? ORDER BY nama ASC;",
                        (jenis,),
                    )
                else:
                    cursor.execute(
                        "SELECT id, nama, jenis, deskripsi FROM kategori ORDER BY jenis ASC, nama ASC;"
                    )
                rows = cursor.fetchall()
            return [
                Kategori(
                    id_entitas=int(row["id"]),
                    nama=str(row["nama"]),
                    jenis=str(row["jenis"]),
                    deskripsi=str(row["deskripsi"]),
                )
                for row in rows
            ]
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal mengambil data kategori: {exc}") from exc

    def ambil_berdasarkan_id(self, kategori_id: int) -> Kategori:
        """Mengambil kategori berdasarkan ID."""
        sql = "SELECT id, nama, jenis, deskripsi FROM kategori WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (kategori_id,))
                row = cursor.fetchone()
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal mencari kategori: {exc}") from exc

        if row is None:
            raise DataTidakDitemukanError(f"Kategori dengan ID {kategori_id} tidak ditemukan.")

        return Kategori(
            id_entitas=int(row["id"]),
            nama=str(row["nama"]),
            jenis=str(row["jenis"]),
            deskripsi=str(row["deskripsi"]),
        )

    def tambah(self, kategori: Kategori) -> Kategori:
        """Menambahkan kategori baru ke SQLite."""
        sql = "INSERT INTO kategori (nama, jenis, deskripsi) VALUES (?, ?, ?);"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (kategori.nama, kategori.jenis, kategori.deskripsi))
                kategori.id_entitas = int(cursor.lastrowid)
            return kategori
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(
                f"Kategori '{kategori.nama}' sudah terdaftar."
            ) from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menambah kategori: {exc}") from exc

    def perbarui(self, kategori: Kategori) -> Kategori:
        """Memperbarui data kategori."""
        if kategori.id_entitas is None:
            raise DataTidakDitemukanError("ID kategori tidak boleh kosong saat memperbarui.")
        sql = "UPDATE kategori SET nama = ?, jenis = ?, deskripsi = ? WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    sql,
                    (kategori.nama, kategori.jenis, kategori.deskripsi, kategori.id_entitas),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Kategori dengan ID {kategori.id_entitas} tidak ditemukan."
                    )
            return kategori
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(
                f"Kategori '{kategori.nama}' sudah terdaftar."
            ) from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal memperbarui kategori: {exc}") from exc

    def hapus_berdasarkan_id(self, kategori_id: int) -> None:
        """Menghapus kategori berdasarkan ID."""
        sql = "DELETE FROM kategori WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (kategori_id,))
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Kategori dengan ID {kategori_id} tidak ditemukan."
                    )
        except DataTidakDitemukanError:
            raise
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(
                "Kategori tidak dapat dihapus karena masih digunakan transaksi."
            ) from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghapus kategori: {exc}") from exc