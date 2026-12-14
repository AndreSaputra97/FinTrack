"""Entry point utama aplikasi desktop FinTrack (jalankan dengan: python -m src.main)."""

from __future__ import annotations

from src.controllers.app_controller import KontrolerAplikasi
from src.controllers.budget_ctrl import KontrolerAnggaran
from src.controllers.report_ctrl import KontrolerLaporan
from src.controllers.transaction_ctrl import KontrolerTransaksi
from src.repositories.account_repo import AkunRepository
from src.repositories.budget_repo import AnggaranRepository
from src.repositories.category_repo import KategoriRepository
from src.repositories.database import DatabaseManager
from src.repositories.transaction_repo import TransaksiRepository
from src.services.finance_service import LayananKeuangan
from src.services.report_service import LayananLaporan, siapkan_logger
from src.views.main_window import FinTrackWindow


def main() -> None:
    """Merakit seluruh komponen aplikasi dan menjalankan loop GUI Tkinter."""
    logger = siapkan_logger()
    logger.info("Memulai aplikasi FinTrack...")

    db_manager = DatabaseManager()
    db_manager.init_db(apply_seed=True)

    akun_repo = AkunRepository(db_manager)
    kategori_repo = KategoriRepository(db_manager)
    transaksi_repo = TransaksiRepository(db_manager)
    anggaran_repo = AnggaranRepository(db_manager)

    layanan_keuangan = LayananKeuangan(
        akun_repo=akun_repo,
        kategori_repo=kategori_repo,
        transaksi_repo=transaksi_repo,
        anggaran_repo=anggaran_repo,
    )
    layanan_laporan = LayananLaporan(logger=logger)

    app_ctrl = KontrolerAplikasi(layanan_keuangan=layanan_keuangan, logger=logger)
    trx_ctrl = KontrolerTransaksi(layanan_keuangan=layanan_keuangan, logger=logger)
    budget_ctrl = KontrolerAnggaran(layanan_keuangan=layanan_keuangan, logger=logger)
    report_ctrl = KontrolerLaporan(
        layanan_keuangan=layanan_keuangan,
        layanan_laporan=layanan_laporan,
        logger=logger,
    )

    window = FinTrackWindow(
        app_ctrl=app_ctrl,
        trx_ctrl=trx_ctrl,
        budget_ctrl=budget_ctrl,
        report_ctrl=report_ctrl,
    )
    window.mainloop()
    logger.info("Aplikasi FinTrack ditutup.")


if __name__ == "__main__":
    main()