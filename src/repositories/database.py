"""Manajemen koneksi SQLite, inisialisasi skema, transaksi, dan seed data FinTrack."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from src.exceptions import PenyimpananDatabaseError

ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = ROOT_DIR / "data" / "fintrack.db"
DEFAULT_SEED_PATH = ROOT_DIR / "data" / "seed.sql"

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS akun (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL UNIQUE,
    jenis TEXT NOT NULL,
    saldo INTEGER NOT NULL CHECK (saldo >= 0)
);

CREATE TABLE IF NOT EXISTS kategori (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL UNIQUE,
    jenis TEXT NOT NULL CHECK (jenis IN ('Pemasukan', 'Pengeluaran')),
    deskripsi TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    akun_id INTEGER NOT NULL,
    kategori_id INTEGER NOT NULL,
    tanggal TEXT NOT NULL,
    keterangan TEXT NOT NULL,
    jenis TEXT NOT NULL CHECK (jenis IN ('Pemasukan', 'Pengeluaran')),
    nominal INTEGER NOT NULL CHECK (nominal > 0),
    FOREIGN KEY (akun_id) REFERENCES akun(id) ON DELETE RESTRICT,
    FOREIGN KEY (kategori_id) REFERENCES kategori(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS anggaran (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori_id INTEGER NOT NULL,
    periode TEXT NOT NULL,
    batas_nominal INTEGER NOT NULL CHECK (batas_nominal > 0),
    UNIQUE(kategori_id, periode),
    FOREIGN KEY (kategori_id) REFERENCES kategori(id) ON DELETE CASCADE
);
"""


class DatabaseManager:
    """Mengelola koneksi sqlite3, transaksi atomik, skema, dan data awal."""

    def __init__(
        self,
        db_path: str | Path = DEFAULT_DB_PATH,
        seed_path: str | Path = DEFAULT_SEED_PATH,
    ) -> None:
        self.db_path_str = str(db_path)
        if self.db_path_str != ":memory:":
            Path(self.db_path_str).parent.mkdir(parents=True, exist_ok=True)
        self.seed_path = Path(seed_path)
        self._shared_memory_conn: sqlite3.Connection | None = None

    def connect(self) -> sqlite3.Connection:
        """Membuka koneksi baru ke SQLite dengan foreign key aktif dan Row factory."""
        try:
            if self.db_path_str == ":memory:":
                if self._shared_memory_conn is None:
                    conn = sqlite3.connect(":memory:")
                    conn.row_factory = sqlite3.Row
                    conn.execute("PRAGMA foreign_keys = ON;")
                    self._shared_memory_conn = conn
                return self._shared_memory_conn

            conn = sqlite3.connect(self.db_path_str)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn
        except sqlite3.Error as exc:
            raise PenyimpananDatabaseError(f"Gagal membuka koneksi database: {exc}") from exc

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Cursor]:
        """Menjalankan blok query dalam satu transaksi (commit jika sukses, rollback jika gagal)."""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute("BEGIN;")
            yield cursor
            conn.commit()
        except PenyimpananDatabaseError:
            conn.rollback()
            raise
        except sqlite3.Error as exc:
            conn.rollback()
            raise PenyimpananDatabaseError(f"Transaksi database gagal: {exc}") from exc
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            if self.db_path_str != ":memory:":
                conn.close()

    def init_db(self, apply_seed: bool = True) -> None:
        """Membuat tabel skema dan memuat data seed awal bila tersedia."""
        try:
            with self.transaction() as cursor:
                cursor.executescript(SCHEMA_SQL)
            if apply_seed and self.seed_path.exists():
                seed_sql = self.seed_path.read_text(encoding="utf-8")
                with self.transaction() as cursor:
                    cursor.executescript(seed_sql)
        except PenyimpananDatabaseError:
            raise
        except OSError as exc:
            raise PenyimpananDatabaseError(f"Gagal membaca skrip seed: {exc}") from exc

    def close(self) -> None:
        """Menutup koneksi khusus jika menggunakan mode :memory:."""
        if self._shared_memory_conn is not None:
            self._shared_memory_conn.close()
            self._shared_memory_conn = None