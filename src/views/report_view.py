"""View Laporan untuk rekap arus kas dan ekspor laporan ke CSV/JSON."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.report_ctrl import KontrolerLaporan


class LaporanView(ttk.Frame):
    """Halaman rekapitulasi keuangan dan ekspor berkas CSV/JSON."""

    def __init__(self, parent: tk.Widget, report_ctrl: KontrolerLaporan) -> None:
        from src.views.main_window import PALET_WARNA, format_rupiah

        super().__init__(parent, padding=(26, 22))
        self._palet = PALET_WARNA
        self._rp = format_rupiah
        self._report_ctrl = report_ctrl

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._bangun_ui()
        self._muat_rekap()

    def _bangun_ui(self) -> None:
        ttk.Label(
            self,
            text="Laporan Keuangan",
            font=("Segoe UI", 15, "bold"),
            foreground=self._palet["text"],
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 33))
        ttk.Label(
            self,
            text="Tinjau rekap transaksi dan ekspor laporan ke format CSV atau JSON.",
            foreground=self._palet["muted"],
            font=("Segoe UI", 9),
        ).grid(row=0, column=0, sticky="w", pady=(26, 12))

        bar = ttk.Frame(self)
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        ttk.Label(bar, text="Periode (YYYY-MM):").pack(side="left")
        self.periode_entry = ttk.Entry(bar, width=10)
        self.periode_entry.pack(side="left", padx=(6, 12))

        ttk.Label(bar, text="Jenis:").pack(side="left")
        self.jenis_combo = ttk.Combobox(
            bar,
            values=("Semua", "Pemasukan", "Pengeluaran"),
            state="readonly",
            width=13,
        )
        self.jenis_combo.set("Semua")
        self.jenis_combo.pack(side="left", padx=(6, 12))

        ttk.Button(bar, text="Tampilkan", command=self._muat_rekap).pack(side="left", padx=(0, 16))
        ttk.Button(bar, text="Ekspor CSV", command=lambda: self._ekspor("csv")).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(bar, text="Ekspor JSON", command=lambda: self._ekspor("json")).pack(side="left")

        self.lbl_ringkasan = ttk.Label(
            self,
            text="",
            font=("Segoe UI", 10, "bold"),
            foreground=self._palet["navy"],
        )
        self.lbl_ringkasan.grid(row=2, column=0, sticky="w", pady=(0, 10))

        kolom = ("tanggal", "keterangan", "kategori", "akun", "jenis", "nominal")
        self.tree = ttk.Treeview(self, columns=kolom, show="headings", height=12)
        for key, heading, lebar, anchor in [
            ("tanggal", "Tanggal", 105, "center"),
            ("keterangan", "Keterangan", 220, "w"),
            ("kategori", "Kategori", 130, "w"),
            ("akun", "Akun", 145, "w"),
            ("jenis", "Jenis", 105, "center"),
            ("nominal", "Nominal", 140, "e"),
        ]:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=lebar, anchor=anchor)
        self.tree.grid(row=3, column=0, sticky="nsew")

    def _muat_rekap(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        periode = self.periode_entry.get().strip() or None
        jenis = self.jenis_combo.get().strip() or None
        ringkasan, daftar = self._report_ctrl.muat_rekap(jenis=jenis, periode=periode)

        self.lbl_ringkasan.configure(
            text=(
                f"Pemasukan: {self._rp(ringkasan.total_pemasukan)}   |   "
                f"Pengeluaran: {self._rp(ringkasan.total_pengeluaran)}   |   "
                f"Selisih Bersih: {self._rp(ringkasan.selisih_bersih)}"
            )
        )

        for trx in daftar:
            self.tree.insert(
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
            )

    def _ekspor(self, format_ekspor: str) -> None:
        periode = self.periode_entry.get().strip() or None
        jenis = self.jenis_combo.get().strip() or None
        sukses, pesan, _path = self._report_ctrl.ekspor_laporan(
            format_ekspor=format_ekspor,
            jenis=jenis,
            periode=periode,
        )
        if sukses:
            messagebox.showinfo("Ekspor Berhasil", pesan, parent=self)
        else:
            messagebox.showerror("Ekspor Gagal", pesan, parent=self)