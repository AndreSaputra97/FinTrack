"""Repository untuk operasi CRUD dan query tabel anggaran pada SQLite."""

from __future__ import annotations

import sqlite3

from src.exceptions import DataTidakDitemukanError, PenyimpananDatabaseError
from src.models.budget import Anggaran
from src.repositories.database import DatabaseManager


class AnggaranRepository:
    """Menangani akses data persisten untuk entitas Anggaran."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager

    def ambil_berdasarkan_periode(self, periode: str) -> list[Anggaran]:
        """Mengambil daftar anggaran beserta nominal terpakai pada periode YYYY-MM."""
        sql = """
            SELECT
                b.id,
                b.kategori_id,
                k.nama AS kategori_nama,
                b.periode,
                b.batas_nominal,
                COALESCE((
                    SELECT SUM(t.nominal)
                    FROM transaksi t
                    WHERE t.kategori_id = b.kategori_id
                      AND t.jenis = 'Pengeluaran'
                      AND substr(t.tanggal, 1, 7) = b.periode
                ), 0) AS terpakai
            FROM anggaran b
            JOIN kategori k ON b.kategori_id = k.id
            WHERE b.periode = ?
            ORDER BY k.nama ASC;
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (periode,))
                rows = cursor.fetchall()
            return [
                Anggaran(
                    id_entitas=int(row["id"]),
                    kategori_id=int(row["kategori_id"]),
                    kategori_nama=str(row["kategori_nama"]),
                    periode=str(row["periode"]),
                    batas_nominal=int(row["batas_nominal"]),
                    terpakai=int(row["terpakai"]),
                )
                for row in rows
            ]
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal mengambil data anggaran: {exc}") from exc

    def simpan_atau_perbarui(self, anggaran: Anggaran) -> Anggaran:
        """Menyimpan anggaran baru atau memperbarui batas anggaran jika sudah ada."""
        sql = """
            INSERT INTO anggaran (kategori_id, periode, batas_nominal)
            VALUES (?, ?, ?)
            ON CONFLICT(kategori_id, periode)
            DO UPDATE SET batas_nominal = excluded.batas_nominal;
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    sql,
                    (anggaran.kategori_id, anggaran.periode, anggaran.batas_nominal),
                )
                cursor.execute(
                    "SELECT id FROM anggaran WHERE kategori_id = ? AND periode = ?;",
                    (anggaran.kategori_id, anggaran.periode),
                )
                row = cursor.fetchone()
                if row is not None:
                    anggaran.id_entitas = int(row["id"])
            return anggaran
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(f"Kategori anggaran tidak valid: {exc}") from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menyimpan anggaran: {exc}") from exc

    def hapus(self, anggaran_id: int) -> None:
        """Menghapus anggaran berdasarkan ID."""
        sql = "DELETE FROM anggaran WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (anggaran_id,))
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Anggaran dengan ID {anggaran_id} tidak ditemukan."
                    )
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghapus anggaran: {exc}") from exc

    def hapus_berdasarkan_id(self, anggaran_id: int) -> None:
        """Menghapus data anggaran berdasarkan ID di SQLite."""
        try:
            with self._db.transaction() as conn:
                cursor = conn.execute(
                    "DELETE FROM anggaran WHERE id = ?",
                    (anggaran_id,),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Anggaran dengan ID {anggaran_id} tidak ditemukan."
                    )
        except DataTidakDitemukanError:
            raise
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghapus anggaran: {exc}") from exc