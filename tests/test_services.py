"""Unit test untuk LayananKeuangan, observer, dan ekspor CSV/JSON pada LayananLaporan."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import pytest

from src.exceptions import AnggaranTerlampauiError, ValidasiInputError
from src.repositories import (
    AkunRepository,
    AnggaranRepository,
    DatabaseManager,
    KategoriRepository,
    TransaksiRepository,
)
from src.services import LayananKeuangan, LayananLaporan, siapkan_logger


def test_layanan_keuangan_ringkasan_observer_dan_anggaran(tmp_path: Path) -> None:
    db = DatabaseManager(db_path=tmp_path / "test.db", seed_path=tmp_path / "no_seed.sql")
    db.init_db(apply_seed=False)

    keuangan = LayananKeuangan(
        akun_repo=AkunRepository(db),
        kategori_repo=KategoriRepository(db),
        transaksi_repo=TransaksiRepository(db),
        anggaran_repo=AnggaranRepository(db),
    )

    peristiwa_tercatat: list[str] = []
    keuangan.berlangganan_perubahan(lambda evt: peristiwa_tercatat.append(evt))

    akun = keuangan.tambah_akun("Dompet", "Tunai", 500_000)
    kat_masuk = keuangan.tambah_kategori("Gaji", "Pemasukan")
    kat_keluar = keuangan.tambah_kategori("Makan", "Pengeluaran")
    keuangan.simpan_anggaran(kat_keluar.id_entitas or 1, "2026-12", 100_000)

    keuangan.catat_transaksi(
        jenis="Pemasukan",
        tanggal="2026-12-01",
        keterangan="Gaji awal",
        nominal=2_000_000,
        kategori_id=kat_masuk.id_entitas or 1,
        akun_id=akun.id_entitas or 1,
    )
    keuangan.catat_transaksi(
        jenis="Pengeluaran",
        tanggal="2026-12-02",
        keterangan="Makan siang",
        nominal=60_000,
        kategori_id=kat_keluar.id_entitas or 1,
        akun_id=akun.id_entitas or 1,
    )

    ringkasan = keuangan.hitung_ringkasan()
    assert ringkasan.total_pemasukan == 2_000_000
    assert ringkasan.total_pengeluaran == 60_000
    assert ringkasan.total_saldo == 2_440_000
    assert "transaksi_ditambah" in peristiwa_tercatat

    # Melampaui anggaran jika mode pencegahan aktif
    with pytest.raises(AnggaranTerlampauiError):
        keuangan.catat_transaksi(
            jenis="Pengeluaran",
            tanggal="2026-12-03",
            keterangan="Makan besar",
            nominal=80_000,
            kategori_id=kat_keluar.id_entitas or 1,
            akun_id=akun.id_entitas or 1,
            cegah_anggaran_lebih=True,
        )

    # Jenis kategori tidak cocok dengan jenis transaksi
    with pytest.raises(ValidasiInputError):
        keuangan.catat_transaksi(
            jenis="Pemasukan",
            tanggal="2026-12-03",
            keterangan="Salah jenis",
            nominal=10_000,
            kategori_id=kat_keluar.id_entitas or 1,
            akun_id=akun.id_entitas or 1,
        )


def test_ekspor_csv_dan_json_serta_pencatatan_log(tmp_path: Path) -> None:
    db = DatabaseManager(db_path=tmp_path / "export.db", seed_path=tmp_path / "no_seed.sql")
    db.init_db(apply_seed=False)
    keuangan = LayananKeuangan(
        akun_repo=AkunRepository(db),
        kategori_repo=KategoriRepository(db),
        transaksi_repo=TransaksiRepository(db),
        anggaran_repo=AnggaranRepository(db),
    )
    akun = keuangan.tambah_akun("Kas", "Tunai", 200_000)
    kat = keuangan.tambah_kategori("Transport", "Pengeluaran")
    keuangan.catat_transaksi(
        jenis="Pengeluaran",
        tanggal="2026-12-05",
        keterangan="Ongkos kereta",
        nominal=25_000,
        kategori_id=kat.id_entitas or 1,
        akun_id=akun.id_entitas or 1,
    )

    logger = siapkan_logger(log_dir=tmp_path / "logs")
    layanan_laporan = LayananLaporan(export_dir=tmp_path / "exports", logger=logger)
    daftar_trx = keuangan.ambil_daftar_transaksi()

    csv_path = layanan_laporan.ekspor_transaksi(daftar_trx, "csv", nama_berkas="rekap_uji")
    assert csv_path.exists()
    with csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["keterangan"] == "Ongkos kereta"

    json_path = layanan_laporan.ekspor_transaksi(daftar_trx, "json", nama_berkas="rekap_uji")
    assert json_path.exists()
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["jumlah_transaksi"] == 1
    assert payload["total_pengeluaran"] == 25_000

    log_file = tmp_path / "logs" / "fintrack.log"
    assert log_file.exists()
    assert "Ekspor laporan CSV berhasil" in log_file.read_text(encoding="utf-8")