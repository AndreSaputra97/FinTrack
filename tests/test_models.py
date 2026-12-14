"""Unit test untuk lapisan model domain FinTrack (enkapsulasi, pewarisan, polimorfisme, ABC/Protocol)."""

from __future__ import annotations

import pytest

from src.exceptions import SaldoTidakCukupError, ValidasiInputError
from src.models import (
    Akun,
    Anggaran,
    DapatDiekspor,
    EntitasKeuangan,
    Kategori,
    Transaksi,
    TransaksiPemasukan,
    TransaksiPengeluaran,
    buat_objek_transaksi,
)


def test_akun_enkapsulasi_dan_mutasi_saldo() -> None:
    akun = Akun(nama="Dompet Utama", saldo_awal=500_000, jenis="Tunai")
    assert isinstance(akun, EntitasKeuangan)
    assert isinstance(akun, DapatDiekspor)
    assert akun.saldo == 500_000

    akun.tambah_saldo(250_000)
    assert akun.saldo == 750_000

    akun.kurangi_saldo(200_000)
    assert akun.saldo == 550_000

    with pytest.raises(SaldoTidakCukupError):
        akun.kurangi_saldo(1_000_000)


def test_akun_validasi_gagal_pada_input_buruk() -> None:
    with pytest.raises(ValidasiInputError):
        Akun(nama="   ", saldo_awal=10_000)
    with pytest.raises(ValidasiInputError):
        Akun(nama="Bank", saldo_awal=-5_000)


def test_kategori_validasi_jenis_dan_to_dict() -> None:
    kat = Kategori(nama="Gaji", jenis="Pemasukan", deskripsi="Gaji bulanan", id_entitas=1)
    assert kat.jenis == "Pemasukan"
    assert kat.to_dict()["nama"] == "Gaji"

    with pytest.raises(ValidasiInputError):
        Kategori(nama="Aneh", jenis="Transfer")


def test_hierarki_transaksi_dan_polimorfisme() -> None:
    masuk = buat_objek_transaksi(
        jenis="Pemasukan",
        tanggal="2026-12-01",
        keterangan="Bonus proyek",
        nominal=1_500_000,
        kategori_id=1,
        akun_id=1,
    )
    keluar = buat_objek_transaksi(
        jenis="Pengeluaran",
        tanggal="2026-12-02",
        keterangan="Makan malam",
        nominal=45_000,
        kategori_id=2,
        akun_id=1,
    )

    assert isinstance(masuk, Transaksi)
    assert isinstance(masuk, TransaksiPemasukan)
    assert isinstance(keluar, TransaksiPengeluaran)

    assert masuk.hitung_dampak_saldo() == 1_500_000
    assert keluar.hitung_dampak_saldo() == -45_000

    akun = Akun(nama="Kas", saldo_awal=100_000, akun_id=1 if False else 1)
    masuk.terapkan_ke_akun(akun)
    assert akun.saldo == 1_600_000

    keluar.terapkan_ke_akun(akun)
    assert akun.saldo == 1_555_000


def test_transaksi_validasi_tanggal_dan_nominal() -> None:
    with pytest.raises(ValidasiInputError):
        TransaksiPemasukan(
            tanggal="14-12-2026",
            keterangan="Salah format tanggal",
            nominal=50_000,
            kategori_id=1,
        )
    with pytest.raises(ValidasiInputError):
        TransaksiPengeluaran(
            tanggal="2026-12-14",
            keterangan="Nominal nol",
            nominal=0,
            kategori_id=2,
        )


def test_anggaran_perhitungan_sisa_dan_batas() -> None:
    anggaran = Anggaran(
        kategori_id=2,
        periode="2026-12",
        batas_nominal=500_000,
        terpakai=350_000,
        kategori_nama="Makanan",
    )
    assert anggaran.sisa_anggaran == 150_000
    assert anggaran.persentase_terpakai == 70.0
    assert anggaran.apakah_melebihi_batas(100_000) is False
    assert anggaran.apakah_melebihi_batas(200_000) is True