"""Layanan File I/O untuk pencatatan log aplikasi dan ekspor laporan CSV/JSON."""

from __future__ import annotations

import csv
import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

from src.exceptions import EksporLaporanError
from src.models.transaction import Transaksi

ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_EXPORT_DIR = ROOT_DIR / "data" / "exports"
DEFAULT_LOG_DIR = ROOT_DIR / "data" / "logs"


def siapkan_logger(log_dir: str | Path = DEFAULT_LOG_DIR) -> logging.Logger:
    """Mengonfigurasi pencatatan log aplikasi ke berkas fintrack.log."""
    direktori = Path(log_dir)
    direktori.mkdir(parents=True, exist_ok=True)
    log_path = direktori / "fintrack.log"

    logger = logging.getLogger("fintrack")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    sudah_ada_file_handler = any(
        isinstance(handler, logging.FileHandler)
        and Path(handler.baseFilename) == log_path
        for handler in logger.handlers
    )
    if not sudah_ada_file_handler:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


class StrategiEksporLaporan(ABC):
    """Strategy interface untuk mengekspor daftar transaksi ke format tertentu."""

    @property
    @abstractmethod
    def ekstensi(self) -> str:
        """Mengembalikan ekstensi berkas (misalnya '.csv' atau '.json')."""

    @abstractmethod
    def ekspor(self, transaksi_list: list[Transaksi], tujuan_file: Path) -> Path:
        """Menulis data transaksi ke tujuan_file dan mengembalikan path berkas."""


class EksporCSVStrategy(StrategiEksporLaporan):
    """Strategi ekspor laporan keuangan ke format CSV."""

    @property
    def ekstensi(self) -> str:
        return ".csv"

    def ekspor(self, transaksi_list: list[Transaksi], tujuan_file: Path) -> Path:
        kolom = [
            "id",
            "tanggal",
            "keterangan",
            "kategori",
            "akun",
            "jenis",
            "nominal",
        ]
        try:
            tujuan_file.parent.mkdir(parents=True, exist_ok=True)
            with tujuan_file.open("w", newline="", encoding="utf-8") as berkas:
                writer = csv.DictWriter(berkas, fieldnames=kolom)
                writer.writeheader()
                for trx in transaksi_list:
                    data = trx.to_dict()
                    writer.writerow({key: data.get(key, "") for key in kolom})
            return tujuan_file
        except OSError as exc:
            raise EksporLaporanError(f"Gagal mengekspor laporan CSV: {exc}") from exc


class EksporJSONStrategy(StrategiEksporLaporan):
    """Strategi ekspor laporan keuangan ke format JSON."""

    @property
    def ekstensi(self) -> str:
        return ".json"

    def ekspor(self, transaksi_list: list[Transaksi], tujuan_file: Path) -> Path:
        try:
            tujuan_file.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "die散热_pada": datetime.now().isoformat(timespec="seconds"),
                "jumlah_transaksi": len(transaksi_list),
                "total_pemasukan": sum(
                    t.nominal for t in transaksi_list if t.jenis == "Pemasukan"
                ),
                "total_pengeluaran": sum(
                    t.nominal for t in transaksi_list if t.jenis == "Pengeluaran"
                ),
                "transaksi": [trx.to_dict() for trx in transaksi_list],
            }
            # Perbaiki key timestamp agar bersih
            payload["dieksport_pada"] = payload.pop("die散热_pada")
            with tujuan_file.open("w", encoding="utf-8") as berkas:
                json.dump(payload, berkas, indent=2, ensure_ascii=False)
            return tujuan_file
        except OSError as exc:
            raise EksporLaporanError(f"Gagal mengekspor laporan JSON: {exc}") from exc


class LayananLaporan:
    """Menjalankan ekspor laporan menggunakan strategi yang dipilih dan mencatat log."""

    def __init__(
        self,
        export_dir: str | Path = DEFAULT_EXPORT_DIR,
        logger: logging.Logger | None = None,
    ) -> None:
        self._export_dir = Path(export_dir)
        self._logger = logger or siapkan_logger()
        self._strategi: dict[str, StrategiEksporLaporan] = {
            "csv": EksporCSVStrategy(),
            "json": EksporJSONStrategy(),
        }

    def atur_strategi(self, format_ekspor: str, strategi: StrategiEksporLaporan) -> None:
        """Mendaftarkan atau mengganti strategi ekspor untuk format tertentu."""
        self._strategi[format_ekspor.lower().strip()] = strategi

    def ekspor_transaksi(
        self,
        transaksi_list: list[Transaksi],
        format_ekspor: str,
        nama_berkas: str | None = None,
    ) -> Path:
        """Mengekspor daftar transaksi ke CSV atau JSON dan mencatatnya ke log."""
        kunci = format_ekspor.lower().strip()
        strategi = self._strategi.get(kunci)
        if strategi is None:
            raise EksporLaporanError(f"Format ekspor '{format_ekspor}' tidak didukung.")

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nama_dasar = (nama_berkas or f"laporan_fintrack_{stamp}").strip()
        if not nama_dasar.endswith(strategi.ekstensi):
            nama_dasar = f"{nama_dasar}{strategi.ekstensi}"

        tujuan = self._export_dir / nama_dasar
        hasil_path = strategi.ekspor(transaksi_list, tujuan)
        self._logger.info(
            "Ekspor laporan %s berhasil: %s (%d baris)",
            kunci.upper(),
            hasil_path,
            len(transaksi_list),
        )
        return hasil_path