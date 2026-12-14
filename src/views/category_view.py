"""View Kategori untuk mengelola kategori pemasukan/pengeluaran serta akun."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.app_controller import KontrolerAplikasi


class KategoriView(ttk.Frame):
    """Halaman pengelolaan kategori dan akun keuangan."""

    def __init__(self, parent: tk.Widget, app_ctrl: KontrolerAplikasi) -> None:
        from src.views.main_window import PALET_WARNA, format_rupiah

        super().__init__(parent, padding=(26, 22))
        self._palet = PALET_WARNA
        self._rp = format_rupiah
        self._app_ctrl = app_ctrl

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._bangun_ui()
        self._muat_data()

    def _bangun_ui(self) -> None:
        ttk.Label(
            self,
            text="Kategori & Akun Keuangan",
            font=("Segoe UI", 15, "bold"),
            foreground=self._palet["text"],
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

        # Panel kiri: Kategori
        panel_kat = tk.Frame(
            self,
            bg=self._palet["surface"],
            padx=18,
            pady=16,
            highlightbackground=self._palet["border"],
            highlightthickness=1,
        )
        panel_kat.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        panel_kat.grid_columnconfigure(0, weight=1)
        panel_kat.grid_rowconfigure(5, weight=1)

        tk.Label(
            panel_kat,
            text="Kategori Transaksi",
            bg=self._palet["surface"],
            fg=self._palet["navy"],
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        form_kat = ttk.Frame(panel_kat)
        form_kat.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.kat_nama = ttk.Entry(form_kat, width=18)
        self.kat_nama.pack(side="left", padx=(0, 6))
        self.kat_jenis = ttk.Combobox(
            form_kat,
            values=("Pengeluaran", "Pemasukan"),
            state="readonly",
            width=13,
        )
        self.kat_jenis.set("Pengeluaran")
        self.kat_jenis.pack(side="left", padx=(0, 6))
        ttk.Button(form_kat, text="+ Tambah", command=self._tambah_kategori).pack(side="left")

        self.tree_kat = ttk.Treeview(
            panel_kat,
            columns=("nama", "jenis", "deskripsi"),
            show="headings",
            height=10,
        )
        self.tree_kat.heading("nama", text="Nama Kategori")
        self.tree_kat.heading("jenis", text="Jenis")
        self.tree_kat.heading("deskripsi", text="Deskripsi")
        self.tree_kat.column("nama", width=130)
        self.tree_kat.column("jenis", width=95, anchor="center")
        self.tree_kat.column("deskripsi", width=180)
        self.tree_kat.grid(row=5, column=0, sticky="nsew")

        # Panel kanan: Akun
        panel_akun = tk.Frame(
            self,
            bg=self._palet["surface"],
            padx=18,
            pady=16,
            highlightbackground=self._palet["border"],
            highlightthickness=1,
        )
        panel_akun.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        panel_akun.grid_columnconfigure(0, weight=1)
        panel_akun.grid_rowconfigure(5, weight=1)

        tk.Label(
            panel_akun,
            text="Akun / Dompet",
            bg=self._palet["surface"],
            fg=self._palet["navy"],
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        form_akun = ttk.Frame(panel_akun)
        form_akun.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.akun_nama = ttk.Entry(form_akun, width=15)
        self.akun_nama.pack(side="left", padx=(0, 6))
        self.akun_jenis = ttk.Combobox(
            form_akun,
            values=("Tunai", "Bank", "E-Wallet"),
            state="readonly",
            width=10,
        )
        self.akun_jenis.set("E-Wallet")
        self.akun_jenis.pack(side="left", padx=(0, 6))
        self.akun_saldo = ttk.Entry(form_akun, width=11)
        self.akun_saldo.insert(0, "0")
        self.akun_saldo.pack(side="left", padx=(0, 6))
        ttk.Button(form_akun, text="+ Akun", command=self._tambah_akun).pack(side="left")

        self.tree_akun = ttk.Treeview(
            panel_akun,
            columns=("nama", "jenis", "saldo"),
            show="headings",
            height=10,
        )
        self.tree_akun.heading("nama", text="Nama Akun")
        self.tree_akun.heading("jenis", text="Jenis")
        self.tree_akun.heading("saldo", text="Saldo Saat Ini")
        self.tree_akun.column("nama", width=150)
        self.tree_akun.column("jenis", width=95, anchor="center")
        self.tree_akun.column("saldo", width=130, anchor="e")
        self.tree_akun.grid(row=5, column=0, sticky="nsew")

    def _muat_data(self) -> None:
        for item in self.tree_kat.get_children():
            self.tree_kat.delete(item)
        for kat in self._app_ctrl.muat_kategori():
            self.tree_kat.insert("", "end", values=(kat.nama, kat.jenis, kat.deskripsi))

        for item in self.tree_akun.get_children():
            self.tree_akun.delete(item)
        for akun in self._app_ctrl.muat_akun():
            self.tree_akun.insert("", "end", values=(akun.nama, akun.jenis, self._rp(akun.saldo)))

    def _tambah_kategori(self) -> None:
        sukses, pesan = self._app_ctrl.tambah_kategori(
            nama=self.kat_nama.get(),
            jenis=self.kat_jenis.get(),
        )
        if not sukses:
            messagebox.showerror("Gagal", pesan, parent=self)
            return
        self.kat_nama.delete(0, "end")
        self._muat_data()
        messagebox.showinfo("Berhasil", pesan, parent=self)

    def _tambah_akun(self) -> None:
        sukses, pesan = self._app_ctrl.tambah_akun(
            nama=self.akun_nama.get(),
            jenis=self.akun_jenis.get(),
            saldo_awal_teks=self.akun_saldo.get(),
        )
        if not sukses:
            messagebox.showerror("Gagal", pesan, parent=self)
            return
        self.akun_nama.delete(0, "end")
        self.akun_saldo.delete(0, "end")
        self.akun_saldo.insert(0, "0")
        self._muat_data()
        messagebox.showinfo("Berhasil", pesan, parent=self)