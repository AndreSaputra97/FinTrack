"""View Anggaran untuk mengatur, mengubah, dan menghapus batas pengeluaran bulanan."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src.controllers.app_controller import KontrolerAplikasi
from src.controllers.budget_ctrl import KontrolerAnggaran
from src.models.budget import Anggaran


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

        self._anggaran_terpilih: Anggaran | None = None
        self._peta_anggaran: dict[str, Anggaran] = {}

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

        table_frame = ttk.Frame(self)
        table_frame.grid(row=2, column=0, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        kolom = ("id", "kategori", "periode", "batas", "terpakai", "sisa", "persen")
        self.tree = ttk.Treeview(table_frame, columns=kolom, show="headings", height=12)
        spesifikasi = [
            ("id", "ID", 55, "center"),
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
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self._saat_baris_dipilih)
        self.tree.bind("<Delete>", lambda _e: self._hapus_terpilih())
        self.tree.bind("<Double-1>", lambda _e: self._buka_dialog_ubah())

        # Bar tombol aksi tepat di bawah tabel, rata kanan
        action_bar = ttk.Frame(self)
        action_bar.grid(row=3, column=0, sticky="ew", pady=(12, 0))

        self.btn_hapus = ttk.Button(
            action_bar,
            text="Hapus",
            command=self._hapus_terpilih,
            state="disabled",
        )
        self.btn_hapus.pack(side="right")

        self.btn_ubah = ttk.Button(
            action_bar,
            text="Ubah",
            command=self._buka_dialog_ubah,
            state="disabled",
        )
        self.btn_ubah.pack(side="right", padx=(0, 8))

    def _saat_baris_dipilih(self, _event: tk.Event | None = None) -> None:
        terpilih = self.tree.selection()
        if not terpilih:
            self._anggaran_terpilih = None
            self.btn_ubah.configure(state="disabled")
            self.btn_hapus.configure(state="disabled")
            return

        item_id = terpilih[0]
        anggaran = self._peta_anggaran.get(item_id)
        if anggaran is None:
            self._anggaran_terpilih = None
            self.btn_ubah.configure(state="disabled")
            self.btn_hapus.configure(state="disabled")
            return

        self._anggaran_terpilih = anggaran
        self.btn_ubah.configure(state="normal")
        self.btn_hapus.configure(state="normal")

    def _muat_anggaran(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._peta_anggaran.clear()
        self._anggaran_terpilih = None
        self.btn_ubah.configure(state="disabled")
        self.btn_hapus.configure(state="disabled")

        periode = self.periode_entry.get().strip()
        if not periode:
            return

        daftar = self._budget_ctrl.muat_anggaran(periode)
        for ang in daftar:
            tag = "lebih" if ang.apakah_melebihi_batas() else "aman"
            row_id = self.tree.insert(
                "",
                "end",
                values=(
                    ang.id_entitas if ang.id_entitas is not None else "-",
                    ang.kategori_nama,
                    ang.periode,
                    self._rp(ang.batas_nominal),
                    self._rp(ang.terpakai),
                    self._rp(ang.sisa_anggaran),
                    f"{ang.persentase_terpakai}%",
                ),
                tags=(tag,),
            )
            self._peta_anggaran[row_id] = ang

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

    def _buka_dialog_ubah(self) -> None:
        if self._anggaran_terpilih is None:
            return

        target = self._anggaran_terpilih
        dialog = tk.Toplevel(self)
        dialog.title("Ubah Anggaran")
        dialog.geometry("360x220")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=20)
        body.pack(fill="both", expand=True)

        ttk.Label(
            body,
            text=f"Ubah Anggaran - {target.kategori_nama}",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            body,
            text=f"Periode: {target.periode}",
            foreground=self._palet["muted"],
        ).pack(anchor="w", pady=(2, 12))

        ttk.Label(body, text="Batas Anggaran Baru (Rp):").pack(anchor="w", pady=(0, 4))
        batas_entry = ttk.Entry(body)
        batas_entry.insert(0, str(target.batas_nominal))
        batas_entry.pack(fill="x")
        batas_entry.focus_set()
        batas_entry.select_range(0, "end")

        def simpan_perubahan(_event: tk.Event | None = None) -> None:
            sukses, pesan = self._budget_ctrl.simpan_anggaran(
                kategori_id=target.kategori_id,
                periode=target.periode,
                batas_teks=batas_entry.get(),
            )
            if not sukses:
                messagebox.showerror("Validasi Gagal", pesan, parent=dialog)
                return
            dialog.destroy()
            self._muat_anggaran()
            messagebox.showinfo("Berhasil", pesan, parent=self)

        dialog.bind("<Return>", simpan_perubahan)
        dialog.bind("<Escape>", lambda _e: dialog.destroy())

        aksi = ttk.Frame(body)
        aksi.pack(fill="x", pady=(18, 0))
        ttk.Button(aksi, text="Batal", command=dialog.destroy).pack(side="right")
        ttk.Button(aksi, text="Simpan", command=simpan_perubahan).pack(side="right", padx=(0, 8))

    def _hapus_terpilih(self) -> None:
        if self._anggaran_terpilih is None or self._anggaran_terpilih.id_entitas is None:
            return

        target = self._anggaran_terpilih
        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus anggaran '{target.kategori_nama}' periode {target.periode}?",
            parent=self,
        )
        if not konfirmasi:
            return

        sukses, pesan = self._budget_ctrl.hapus_anggaran(target.id_entitas)
        if sukses:
            self._muat_anggaran()
            messagebox.showinfo("Berhasil", pesan, parent=self)
        else:
            messagebox.showerror("Gagal", pesan, parent=self)