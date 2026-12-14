"""Unit test untuk DatabaseManager dan Repository menggunakan SQLite :memory:."""

from __future__ import annotations

from pathlib import Path
import pytest

from src.exceptions import DataTidakDitemukanError, PenyimpananDatabaseError
from src.models import Akun, Anggaran, Kategori
from src.models.transaction import buat_objek_transaksi
from src.repositories import (
    AkunRepository,
    AnggaranRepository,
    DatabaseManager,
    KategoriRepository,
    TransaksiRepository,
)


@pytest.fixture()
def repositori_memori() -> tuple[
    DatabaseManager,
    AkunRepository,
    KategoriRepository,
    TransaksiRepository,
    AnggaranRepository,
]:
    seed_kosong = Path("data/nonexistent_seed.sql")
    db = DatabaseManager(db_path=":memory:", seed_path=seed_kosong)
    db.init_db(apply_seed=False)
    akun_repo = AkunRepository(db)
    kat_repo = KategoriRepository(db)
    trx_repo = TransaksiRepository(db)
    ang_repo = AnggaranRepository(db)
    return db, akun_repo, kat_repo, trx_repo, ang_repo


def test_crud_akun_dan_kategori_sqlite(repositori_memori) -> None:
    db, akun_repo, kat_repo, _, _ = repositori_memori
    try:
        akun = akun_repo.tambah(Akun(nama="Dompet", saldo_awal=1_000_000, jenis="Tunai"))
        assert akun.id_entitas is not None

        kat = kat_repo.tambah(Kategori(nama="Transport", jenis="Pengeluaran"))
        assert kat.id_entitas is not None

        daftar_akun = akun_repo.ambil_semua()
        assert len(daftar_akun) == 1
        assert daftar_akun[0].nama == "Dompet"

        with pytest.raises(DataTidakDitemukanError):
            akun_repo.ambil_berdasarkan_id(999)
    finally:
        db.close()


def test_transaksi_multi_tabel_dan_rollback(repositori_memori) -> None:
    db, akun_repo, kat_repo, trx_repo, _ = repositori_memori
    try:
        akun = akun_repo.tambah(Akun(nama="Bank", saldo_awal=500_000, jenis="Bank"))
        kat_keluar = kat_repo.tambah(Kategori(nama="Belanja", jenis="Pengeluaran"))

        trx = buat_objek_transaksi(
            jenis="Pengeluaran",
            tanggal="2026-12-10",
            keterangan="Beli alat tulis",
            nominal=120_000,
            kategori_id=kat_keluar.id_entitas or 1,
            akun_id=akun.id_entitas or 1,
        )
        tersimpan = trx_repo.tambah_dengan_mutasi_saldo(trx)
        assert tersimpan.id_entitas is not None

        akun_terbaru = akun_repo.ambil_berdasarkan_id(akun.id_entitas or 1)
        assert akun_terbaru.saldo == 380_000

        # Menghapus transaksi mengembalikan saldo akun
        trx_repo.hapus_dan_kembalikan_saldo(tersimpan.id_entitas)
        akun_setelah_hapus = akun_repo.ambil_berdasarkan_id(akun.id_entitas or 1)
        assert akun_setelah_hapus.saldo == 500_000

        # Gagal jika akun tujuan tidak ada -> tidak menambah transaksi
        trx_gagal = buat_objek_transaksi(
            jenis="Pengeluaran",
            tanggal="2026-12-11",
            keterangan="Akun salah",
            nominal=50_000,
            kategori_id=kat_keluar.id_entitas or 1,
            akun_id=999,
        )
        with pytest.raises(DataTidakDitemukanError):
            trx_repo.tambah_dengan_mutasi_saldo(trx_gagal)
        assert len(trx_repo.ambil_semua()) == 0
    finally:
        db.close()


def test_anggaran_repository_dan_realisasi(repositori_memori) -> None:
    db, akun_repo, kat_repo, trx_repo, ang_repo = repositori_memori
    try:
        akun = akun_repo.tambah(Akun(nama="Tunai", saldo_awal=1_000_000, jenis="Tunai"))
        kat = kat_repo.tambah(Kategori(nama="Makanan", jenis="Pengeluaran"))
        ang_repo.simpan_atau_perbarui(
            Anggaran(kategori_id=kat.id_entitas or 1, periode="2026-12", batas_nominal=300_000)
        )

        trx = buat_objek_transaksi(
            jenis="Pengeluaran",
            tanggal="2026-12-05",
            keterangan="Sarapan",
            nominal=75_000,
            kategori_id=kat.id_entitas or 1,
            akun_id=akun.id_entitas or 1,
        )
        trx_repo.tambah_dengan_mutasi_saldo(trx)

        daftar_ang = ang_repo.ambil_berdasarkan_periode("2026-12")
        assert len(daftar_ang) == 1
        assert daftar_ang[0].terpakai == 75_000
        assert daftar_ang[0].sisa_anggaran == 225_000

        # Kategori yang dipakai transaksi tidak bisa dihapus (FK RESTRICT)
        with pytest.raises(PenyimpananDatabaseError):
            kat_repo.hapus(kat.id_entitas or 1)
    finally:
        db.close()