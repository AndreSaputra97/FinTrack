"""Repository untuk operasi CRUD dan transaksi multi-tabel entitas Transaksi."""

from __future__ import annotations

import sqlite3

from src.exceptions import DataTidakDitemukanError, PenyimpananDatabaseError
from src.models.account import Akun
from src.models.transaction import Transaksi, buat_objek_transaksi
from src.repositories.database import DatabaseManager


class TransaksiRepository:
    """Menangani penyimpanan transaksi sekaligus mutasi saldo akun secara atomik."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager

    def ambil_semua(self, jenis: str | None = None, periode: str | None = None) -> list[Transaksi]:
        """Mengambil daftar transaksi beserta nama kategori dan akun."""
        query = """
            SELECT
                t.id,
                t.akun_id,
                a.nama AS akun_nama,
                t.kategori_id,
                k.nama AS kategori_nama,
                t.tanggal,
                t.keterangan,
                t.jenis,
                t.nominal
            FROM transaksi t
            JOIN akun a ON t.akun_id = a.id
            JOIN kategori k ON t.kategori_id = k.id
            WHERE 1=1
        """
        params: list[object] = []
        if jenis:
            query += " AND t.jenis = ?"
            params.append(jenis)
        if periode:
            query += " AND substr(t.tanggal, 1, 7) = ?"
            params.append(periode)
        query += " ORDER BY t.tanggal DESC, t.id DESC;"

        try:
            with self._db.transaction() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()
            return [
                buat_objek_transaksi(
                    id_entitas=int(row["id"]),
                    akun_id=int(row["akun_id"]),
                    akun_nama=str(row["akun_nama"]),
                    kategori_id=int(row["kategori_id"]),
                    kategori_nama=str(row["kategori_nama"]),
                    tanggal=str(row["tanggal"]),
                    keterangan=str(row["keterangan"]),
                    jenis=str(row["jenis"]),
                    nominal=int(row["nominal"]),
                )
                for row in rows
            ]
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal memuat transaksi: {exc}") from exc

    def ambil_berdasarkan_id(self, transaksi_id: int) -> Transaksi:
        """Mengambil satu transaksi berdasarkan ID."""
        query = """
            SELECT
                t.id,
                t.akun_id,
                a.nama AS akun_nama,
                t.kategori_id,
                k.nama AS kategori_nama,
                t.tanggal,
                t.keterangan,
                t.jenis,
                t.nominal
            FROM transaksi t
            JOIN akun a ON t.akun_id = a.id
            JOIN kategori k ON t.kategori_id = k.id
            WHERE t.id = ?;
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(query, (transaksi_id,))
                row = cursor.fetchone()
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal mencari transaksi: {exc}") from exc

        if row is None:
            raise DataTidakDitemukanError(f"Transaksi dengan ID {transaksi_id} tidak ditemukan.")

        return buat_objek_transaksi(
            id_entitas=int(row["id"]),
            akun_id=int(row["akun_id"]),
            akun_nama=str(row["akun_nama"]),
            kategori_id=int(row["kategori_id"]),
            kategori_nama=str(row["kategori_nama"]),
            tanggal=str(row["tanggal"]),
            keterangan=str(row["keterangan"]),
            jenis=str(row["jenis"]),
            nominal=int(row["nominal"]),
        )

    def tambah_dengan_mutasi_saldo(self, transaksi: Transaksi) -> Transaksi:
        """Menyimpan transaksi dan memperbarui saldo akun dalam satu transaksi SQLite."""
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    "SELECT id, nama, jenis, saldo FROM akun WHERE id = ?;",
                    (transaksi.akun_id,),
                )
                akun_row = cursor.fetchone()
                if akun_row is None:
                    raise DataTidakDitemukanError(
                        f"Akun dengan ID {transaksi.akun_id} tidak ditemukan."
                    )

                akun_obj = Akun(
                    id_entitas=int(akun_row["id"]),
                    nama=str(akun_row["nama"]),
                    jenis=str(akun_row["jenis"]),
                    saldo_awal=int(akun_row["saldo"]),
                )
                transaksi.terapkan_ke_akun(akun_obj)

                cursor.execute(
                    """
                    INSERT INTO transaksi (akun_id, kategori_id, tanggal, keterangan, jenis, nominal)
                    VALUES (?, ?, ?, ?, ?, ?);
                    """,
                    (
                        transaksi.akun_id,
                        transaksi.kategori_id,
                        transaksi.tanggal,
                        transaksi.keterangan,
                        transaksi.jenis,
                        transaksi.nominal,
                    ),
                )
                transaksi.id_entitas = int(cursor.lastrowid)

                cursor.execute(
                    "UPDATE akun SET saldo = ? WHERE id = ?;",
                    (akun_obj.saldo, akun_obj.id_entitas),
                )
            return transaksi
        except sqlite3.IntegrityError as exc:
            raise PenyimpananDatabaseError(f"Pelanggaran integritas data transaksi: {exc}") from exc
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menyimpan transaksi: {exc}") from exc

    def hapus_dan_kembalikan_saldo(self, transaksi_id: int) -> None:
        """Menghapus transaksi dan mengembalikan efek saldo ke akun secara atomik."""
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    "SELECT id, akun_id, kategori_id, tanggal, keterangan, jenis, nominal FROM transaksi WHERE id = ?;",
                    (transaksi_id,),
                )
                trx_row = cursor.fetchone()
                if trx_row is None:
                    raise DataTidakDitemukanError(
                        f"Transaksi dengan ID {transaksi_id} tidak ditemukan."
                    )

                trx_obj = buat_objek_transaksi(
                    id_entitas=int(trx_row["id"]),
                    akun_id=int(trx_row["akun_id"]),
                    kategori_id=int(trx_row["kategori_id"]),
                    tanggal=str(trx_row["tanggal"]),
                    keterangan=str(trx_row["keterangan"]),
                    jenis=str(trx_row["jenis"]),
                    nominal=int(trx_row["nominal"]),
                )

                cursor.execute(
                    "SELECT id, nama, jenis, saldo FROM akun WHERE id = ?;",
                    (trx_obj.akun_id,),
                )
                akun_row = cursor.fetchone()
                if akun_row is None:
                    raise DataTidakDitemukanError(
                        f"Akun terkait dengan ID {trx_obj.akun_id} tidak ditemukan."
                    )

                saldo_sekarang = int(akun_row["saldo"])
                saldo_baru = saldo_sekarang - trx_obj.hitung_dampak_saldo()
                if saldo_baru < 0:
                    raise PenyimpananDatabaseError(
                        "Penghapusan transaksi dibatalkan karena membuat saldo akun negatif."
                    )

                cursor.execute("DELETE FROM transaksi WHERE id = ?;", (transaksi_id,))
                cursor.execute(
                    "UPDATE akun SET saldo = ? WHERE id = ?;",
                    (saldo_baru, trx_obj.akun_id),
                )
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghapus transaksi: {exc}") from exc

    def hitung_pengeluaran_kategori_periode(self, kategori_id: int, periode: str) -> int:
        """Menghitung total pengeluaran pada kategori dan periode (YYYY-MM) tertentu."""
        sql = """
            SELECT COALESCE(SUM(nominal), 0) AS total
            FROM transaksi
            WHERE kategori_id = ?
              AND jenis = 'Pengeluaran'
              AND substr(tanggal, 1, 7) = ?;
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(sql, (kategori_id, periode))
                row = cursor.fetchone()
            return int(row["total"]) if row is not None else 0
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal menghitung realisasi anggaran: {exc}") from exc