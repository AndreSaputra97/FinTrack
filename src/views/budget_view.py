"""View Anggaran untuk mengatur batas pengeluaran bulanan per kategori."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src.controllers.app_controller import KontrolerAplikasi
from src.controllers.budget_ctrl import KontrolerAnggaran


class AnggaranView(ttk.Frame):
    """Halaman pengelolaan anggaran bulanan."""

    def __init__(
        self,
        parent: tk.Widget,
        app_ctrl: KontrolerAplikasi,
        budget_ctrl: KontrolerAnggaran,
    ) -> None:
        from src.views.main_window import PALET_WARNA, format_rupiah

        super().__init__(parent, padding=(26, 22))
        self._palet = PALET_WARNA
        self._rp = format_rupiah
        self._app_ctrl = app_ctrl
        self._budget_ctrl = budget_ctrl

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._bangun_ui()
        self._muat_anggaran()

    def _bangun_ui(self) -> None:
        ttk.Label(
            self,
            text="Anggaran Bulanan",
            font=("Segoe UI", 15, "bold"),
            foreground=self._palet["text"],
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 33))
        ttk.Label(
            self,
            text="Tetapkan batas pengeluaran bulanan per kategori dan pantau realisasinya.",
            foreground=self._palet["muted"],
            font=("Segoe UI", 9),
        ).grid(row=0, column=0, sticky="w", pady=(26, 12))

        form_frame = tk.Frame(
            self,
            bg=self._palet["surface"],
            padx=16,
            pady=14,
            highlightbackground=self._palet["border"],
            highlightthickness=1,
        )
        form_frame.grid(row=1, column=0, sticky="ew", pady=(0, 14))

        ttk.Label(form_frame, text="Periode (YYYY-MM):").pack(side="left")
        self.periode_entry = ttk.Entry(form_frame, width=10)
        self.periode_entry.insert(0, date.today().strftime("%Y-%m"))
        self.periode_entry.pack(side="left", padx=(6, 12))
        self.periode_entry.bind("<Return>", lambda _e: self._muat_anggaran())

        ttk.Button(form_frame, text="Muat", command=self._muat_anggaran).pack(
            side="left", padx=(0, 18)
        )

        kategori_pengeluaran = self._app_ctrl.muat_kategori(jenis="Pengeluaran")
        self._peta_kategori = {
            k.nama: k.id_entitas
            for k in kategori_pengeluaran
            if k.id_entitas is not None
        }

        ttk.Label(form_frame, text="Kategori:").pack(side="left")
        self.kategori_combo = ttk.Combobox(
            form_frame,
            values=tuple(self._peta_kategori.keys()),
            state="readonly",
            width=16,
        )
        if self._peta_kategori:
            self.kategori_combo.set(next(iter(self._peta_kategori.keys())))
        self.kategori_combo.pack(side="left", padx=(6, 12))

        ttk.Label(form_frame, text="Batas (Rp):").pack(side="left")
        self.batas_entry = ttk.Entry(form_frame, width=14)
        self.batas_entry.pack(side="left", padx=(6, 12))

        ttk.Button(form_frame, text="Simpan Anggaran", command=self._simpan_anggaran).pack(
            side="left"
        )

        kolom = ("kategori", "periode", "batas", "terpakai", "sisa", "persen")
        self.tree = ttk.Treeview(self, columns=kolom, show="headings", height=12)
        spesifikasi = [
            ("kategori", "Kategori", 160, "w"),
            ("periode", "Periode", 100, "center"),
            ("batas", "Batas Anggaran", 145, "e"),
            ("terpakai", "Terpakai", 145, "e"),
            ("sisa", "Sisa", 145, "e"),
            ("persen", "Pemakaian", 110, "e"),
        ]
        for key, heading, lebar, anchor in spesifikasi:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=lebar, anchor=anchor)

        self.tree.tag_configure("aman", foreground=self._palet["green"])
        self.tree.tag_configure("lebih", foreground=self._palet["red"])
        self.tree.grid(row=2, column=0, sticky="nsew")

    def _muat_anggaran(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        periode = self.periode_entry.get().strip()
        if not periode:
            return
        daftar = self._budget_ctrl.muat_anggaran(periode)
        for ang in daftar:
            tag = "lebih" if ang.apakah_melebihi_batas() else "aman"
            self.tree.insert(
                "",
                "end",
                values=(
                    ang.kategori_nama,
                    ang.periode,
                    self._rp(ang.batas_nominal),
                    self._rp(ang.terpakai),
                    self._rp(ang.sisa_anggaran),
                    f"{ang.persentase_terpakai}%",
                ),
                tags=(tag,),
            )

    def _simpan_anggaran(self) -> None:
        sukses, pesan = self._budget_ctrl.simpan_anggaran(
            kategori_id=self._peta_kategori.get(self.kategori_combo.get()),
            periode=self.periode_entry.get(),
            batas_teks=self.batas_entry.get(),
        )
        if not sukses:
            messagebox.showerror("Gagal", pesan, parent=self)
            return
        self.batas_entry.delete(0, "end")
        self._muat_anggaran()
        messagebox.showinfo("Berhasil", pesan, parent=self)