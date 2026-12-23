"""Repository untuk operasi CRUD dan query tabel akun pada SQLite."""

from __future__ import annotations

import sqlite3

from src.exceptions import DataTidakDitemukanError, PenyimpananDatabaseError
from src.models.account import Akun
from src.repositories.database import DatabaseManager


class AkunRepository:
    """Menangani akses data persisten untuk entitas Akun."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager

    def pastikan_kolom_saldo_awal(self) -> None:
        """Menambahkan kolom saldo_awal bila database lama belum memilikinya."""
        with self._db.transaction() as cur:
            cur.execute("PRAGMA table_info(akun);")
            kolom = {row["name"] for row in cur.fetchall()}
            if "saldo_awal" not in kolom:
                cur.execute("ALTER TABLE akun ADD COLUMN saldo_awal INTEGER NOT NULL DEFAULT 0;")
                cur.execute("UPDATE akun SET saldo_awal = saldo;")

    def ambil_semua(self) -> list[Akun]:
        """Mengambil seluruh daftar akun diurutkan berdasarkan ID."""
        sql = "SELECT id, nama, jenis, saldo FROM akun ORDER BY id ASC;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql)
                rows = cursor.fetchall()
            return [
                Akun(
                    id_entitas=int(row["id"]),
                    nama=str(row["nama"]),
                    jenis=str(row["jenis"]),
                    saldo_awal=int(row["saldo"]),
                )
                for row in rows
            ]
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal mengambil data akun: {exc}") from exc

    def ambil_berdasarkan_id(self, akun_id: int) -> Akun:
        """Mengambil satu akun berdasarkan ID atau melempar DataTidakDitemukanError."""
        sql = "SELECT id, nama, jenis, saldo FROM akun WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (akun_id,))
                row = cursor.fetchone()
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal mencari akun: {exc}") from exc

        if row is None:
            raise DataTidakDitemukanError(f"Akun dengan ID {akun_id} tidak ditemukan.")

        return Akun(
            id_entitas=int(row["id"]),
            nama=str(row["nama"]),
            jenis=str(row["jenis"]),
            saldo_awal=int(row["saldo"]),
        )

    def tambah(self, akun: Akun) -> Akun:
        """Menyimpan akun baru ke database dan mengembalikan objek dengan ID terisi."""
        sql = "INSERT INTO akun (nama, jenis, saldo) VALUES (?, ?, ?);"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (akun.nama, akun.jenis, akun.saldo))
                akun.id_entitas = int(cursor.lastrowid)
            return akun
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(f"Nama akun '{akun.nama}' sudah digunakan.") from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menambah akun: {exc}") from exc

    def perbarui(self, akun: Akun) -> Akun:
        """Memperbarui data akun yang sudah ada."""
        if akun.id_entitas is None:
            raise DataTidakDitemukanError("ID akun tidak boleh kosong saat memperbarui.")
        sql = "UPDATE akun SET nama = ?, jenis = ?, saldo = ? WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (akun.nama, akun.jenis, akun.saldo, akun.id_entitas))
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Akun dengan ID {akun.id_entitas} tidak ditemukan."
                    )
            return akun
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(f"Nama akun '{akun.nama}' sudah digunakan.") from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal memperbarui akun: {exc}") from exc

    def hapus(self, akun_id: int) -> None:
        """Menghapus akun berdasarkan ID."""
        sql = "DELETE FROM akun WHERE id = ?;"
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (akun_id,))
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(f"Akun dengan ID {akun_id} tidak ditemukan.")
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(
                "Akun tidak dapat dihapus karena masih memiliki transaksi terkait."
            ) from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghapus akun: {exc}") from exc

### Tambahan metode baru untuk memperbarui informasi akun tanpa mengubah saldo
    def perbarui_info(self, akun_id: int, nama: str, jenis: str, saldo: int) -> None:
        try:
            with self._db.transaction() as cur:
                cur.execute(
                    """
                    UPDATE akun
                    SET nama = ?, jenis = ?, saldo = ?
                    WHERE id = ?;
                    """,
                    (nama, jenis, saldo, akun_id),
                )
                if cur.rowcount == 0:
                    raise DataTidakDitemukanError(f"Akun dengan ID {akun_id} tidak ditemukan.")
        except DataTidakDitemukanError:
            raise
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(f"Nama akun sudah dipakai atau tidak valid: {exc}") from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal memperbarui akun: {exc}") from exc

    def hapus_berdasarkan_id(self, akun_id: int) -> None:
        try:
            with self._db.transaction() as cur:
                cur.execute("DELETE FROM akun WHERE id = ?;", (akun_id,))
                if cur.rowcount == 0:
                    raise DataTidakDitemukanError(f"Akun dengan ID {akun_id} tidak ditemukan.")
        except DataTidakDitemukanError:
            raise
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(
                "Akun tidak dapat dihapus karena masih memiliki riwayat transaksi."
            ) from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghapus akun: {exc}") from exc