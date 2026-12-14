"""View Dashboard untuk menampilkan kartu ringkasan saldo, akun, dan transaksi terbaru."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.controllers.app_controller import KontrolerAplikasi
from src.controllers.transaction_ctrl import KontrolerTransaksi


class DashboardView(ttk.Frame):
    """Halaman ringkasan keuangan FinTrack."""

    def __init__(
        self,
        parent: tk.Widget,
        app_ctrl: KontrolerAplikasi,
        trx_ctrl: KontrolerTransaksi,
    ) -> None:
        from src.views.main_window import PALET_WARNA, format_rupiah

        super().__init__(parent, padding=(26, 22))
        self._palet = PALET_WARNA
        self._rp = format_rupiah
        self._app_ctrl = app_ctrl
        self._trx_ctrl = trx_ctrl

        self.grid_columnconfigure(0, weight=1)
        self._bangun_ui()

    def _bangun_ui(self) -> None:
        ttk.Label(
            self,
            text="Ringkasan Keuangan",
            font=("Segoe UI", 15, "bold"),
            foreground=self._palet["text"],
        ).pack(anchor="w")
        ttk.Label(
            self,
            text="Pantau total saldo seluruh akun, arus kas, dan transaksi terbaru.",
            foreground=self._palet["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(4, 15))

        ringkasan = self._app_ctrl.muat_ringkasan()
        akun_list = self._app_ctrl.muat_akun()
        info_akun = ", ".join(f"{a.nama}: {self._rp(a.saldo)}" for a in akun_list) or "-"

        kartu_grid = tk.Frame(self, bg=self._palet["bg"])
        kartu_grid.pack(fill="x", pady=(0, 20))
        for idx in range(3):
            kartu_grid.grid_columnconfigure(idx, weight=1)

        data_kartu = [
            ("Total Saldo", self._rp(ringkasan.total_saldo), self._palet["navy"], info_akun),
            (
                "Total Pemasukan",
                self._rp(ringkasan.total_pemasukan),
                self._palet["green"],
                "Akumulasi seluruh pemasukan",
            ),
            (
                "Total Pengeluaran",
                self._rp(ringkasan.total_pengeluaran),
                self._palet["red"],
                "Akumulasi seluruh pengeluaran",
            ),
        ]
        for idx, (judul, nilai, warna, catatan) in enumerate(data_kartu):
            kartu = self._buat_kartu(kartu_grid, judul, nilai, warna, catatan)
            kartu.grid(
                row=0,
                column=idx,
                sticky="ew",
                padx=(0 if idx == 0 else 8, 8 if idx < 2 else 0),
            )

        baris_judul = tk.Frame(self, bg=self._palet["bg"])
        baris_judul.pack(fill="x", pady=(0, 9))
        tk.Label(
            baris_judul,
            text="Transaksi Terbaru",
            bg=self._palet["bg"],
            fg=self._palet["text"],
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")
        ttk.Button(
            baris_judul,
            text="Lihat Semua",
            command=lambda: self._app_ctrl.pindah_halaman("Transaksi"),
        ).pack(side="right")

        kolom = ("tanggal", "keterangan", "kategori", "akun", "jenis", "nominal")
        tree = ttk.Treeview(self, columns=kolom, show="headings", height=9)
        spesifikasi = [
            ("tanggal", "Tanggal", 105, "center"),
            ("keterangan", "Keterangan", 220, "w"),
            ("kategori", "Kategori", 130, "w"),
            ("akun", "Akun", 145, "w"),
            ("jenis", "Jenis", 105, "center"),
            ("nominal", "Nominal", 140, "e"),
        ]
        for key, heading, lebar, anchor in spesifikasi:
            tree.heading(key, text=heading)
            tree.column(key, width=lebar, anchor=anchor)

        tree.tag_configure("Pemasukan", foreground=self._palet["green"])
        tree.tag_configure("Pengeluaran", foreground=self._palet["red"])
        tree.pack(fill="both", expand=True)

        for trx in self._trx_ctrl.muat_transaksi()[:10]:
            tree.insert(
                "",
                "end",
                values=(
                    trx.tanggal,
                    trx.keterangan,
                    trx.kategori_nama,
                    trx.akun_nama,
                    trx.jenis,
                    self._rp(trx.nominal),
                ),
                tags=(trx.jenis,),
            )

    def _buat_kartu(
        self,
        parent: tk.Widget,
        judul: str,
        nilai: str,
        warna: str,
        catatan: str,
    ) -> tk.Frame:
        kartu = tk.Frame(
            parent,
            bg=self._palet["surface"],
            padx=18,
            pady=16,
            highlightbackground=self._palet["border"],
            highlightthickness=1,
        )
        tk.Label(
            kartu,
            text=judul,
            bg=self._palet["surface"],
            fg=self._palet["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w")
        tk.Label(
            kartu,
            text=nilai,
            bg=self._palet["surface"],
            fg=warna,
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w", pady=(8, 4))
        tk.Label(
            kartu,
            text=catatan,
            bg=self._palet["surface"],
            fg=self._palet["muted"],
            font=("Segoe UI", 8),
        ).pack(anchor="w")
        return kartu