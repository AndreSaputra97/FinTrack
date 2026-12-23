"""View Transaksi untuk melihat, memfilter, menambah, dan menghapus transaksi."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src.controllers.app_controller import KontrolerAplikasi
from src.controllers.transaction_ctrl import KontrolerTransaksi


class TransaksiView(ttk.Frame):
    """Halaman manajemen transaksi pemasukan dan pengeluaran."""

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
        self._id_terpilih: int | None = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._bangun_ui()
        self._muat_ulang_tabel()

    def _bangun_ui(self) -> None:
        ttk.Label(
            self,
            text="Daftar Transaksi",
            font=("Segoe UI", 15, "bold"),
            foreground=self._palet["text"],
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 33))
        ttk.Label(
            self,
            text="Kelola catatan pemasukan dan pengeluaran tersimpan di SQLite.",
            foreground=self._palet["muted"],
            font=("Segoe UI", 9),
        ).grid(row=0, column=0, sticky="w", pady=(26, 12))

        toolbar = ttk.Frame(self)
        toolbar.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        ttk.Button(
            toolbar,
            text="+ Tambah Transaksi",
            command=self._buka_dialog_tambah,
        ).pack(side="left")

        self.btn_hapus = ttk.Button(
            toolbar,
            text="Hapus Terpilih",
            command=self._hapus_terpilih,
            state="disabled",
        )
        self.btn_hapus.pack(side="left", padx=(8, 16))

        ttk.Label(toolbar, text="Jenis:").pack(side="left")
        self.filter_jenis = ttk.Combobox(
            toolbar,
            values=("Semua", "Pemasukan", "Pengeluaran"),
            state="readonly",
            width=14,
        )
        self.filter_jenis.set("Semua")
        self.filter_jenis.pack(side="left", padx=(6, 12))
        self.filter_jenis.bind("<<ComboboxSelected>>", lambda _e: self._muat_ulang_tabel())

        ttk.Label(toolbar, text="Periode (YYYY-MM):").pack(side="left")
        self.filter_periode = ttk.Entry(toolbar, width=10)
        self.filter_periode.pack(side="left", padx=(6, 6))
        self.filter_periode.bind("<Return>", lambda _e: self._muat_ulang_tabel())

        ttk.Button(
            toolbar,
            text="Terapkan",
            command=self._muat_ulang_tabel,
        ).pack(side="left")

        table_frame = ttk.Frame(self)
        table_frame.grid(row=2, column=0, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        kolom = ("id", "tanggal", "keterangan", "kategori", "akun", "jenis", "nominal")
        self.tree = ttk.Treeview(table_frame, columns=kolom, show="headings", height=14)
        spesifikasi = [
            ("id", "ID", 55, "center"),
            ("tanggal", "Tanggal", 105, "center"),
            ("keterangan", "Keterangan", 220, "w"),
            ("kategori", "Kategori", 130, "w"),
            ("akun", "Akun", 145, "w"),
            ("jenis", "Jenis", 105, "center"),
            ("nominal", "Nominal", 140, "e"),
        ]
        for key, heading, lebar, anchor in spesifikasi:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=lebar, anchor=anchor)

        self.tree.tag_configure("Pemasukan", foreground=self._palet["green"])
        self.tree.tag_configure("Pengeluaran", foreground=self._palet["red"])
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self._saat_baris_dipilih)
        self.tree.bind("<Delete>", lambda _e: self._hapus_terpilih())

    def _saat_baris_dipilih(self, _event: tk.Event) -> None:
        terpilih = self.tree.selection()
        if not terpilih:
            self._id_terpilih = None
            self.btn_hapus.configure(state="disabled")
            return
        nilai = self.tree.item(terpilih[0], "values")
        self._id_terpilih = int(nilai[0])
        self.btn_hapus.configure(state="normal")

    def _muat_ulang_tabel(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._id_terpilih = None
        self.btn_hapus.configure(state="disabled")

        jenis = self.filter_jenis.get().strip() or None
        periode = self.filter_periode.get().strip() or None
        daftar = self._trx_ctrl.muat_transaksi(jenis=jenis, periode=periode)
        for trx in daftar:
            self.tree.insert(
                "",
                "end",
                values=(
                    trx.id_entitas,
                    trx.tanggal,
                    trx.keterangan,
                    trx.kategori_nama,
                    trx.akun_nama,
                    trx.jenis,
                    self._rp(trx.nominal),
                ),
                tags=(trx.jenis,),
            )

    def _hapus_terpilih(self) -> None:
        if self._id_terpilih is None:
            return
        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus transaksi #{self._id_terpilih}?",
            parent=self,
        )
        if not konfirmasi:
            return
        sukses, pesan = self._trx_ctrl.hapus_transaksi(self._id_terpilih)
        if sukses:
            self._muat_ulang_tabel()
            messagebox.showinfo("Berhasil", pesan, parent=self)
        else:
            messagebox.showerror("Gagal", pesan, parent=self)

    def _buka_dialog_tambah(self) -> None:
        akun_list = self._app_ctrl.muat_akun()
        kategori_list = self._app_ctrl.muat_kategori()
        if not akun_list or not kategori_list:
            messagebox.showwarning(
                "Data Belum Lengkap",
                "Pastikan sudah ada minimal satu akun dan satu kategori.",
                parent=self,
            )
            return

        dialog = tk.Toplevel(self)
        dialog.title("Tambah Transaksi")
        dialog.geometry("430x510")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=22)
        body.pack(fill="both", expand=True)

        ttk.Label(body, text="Transaksi Baru", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(
            body,
            text="Lengkapi data transaksi untuk disimpan ke SQLite.",
            foreground=self._palet["muted"],
        ).pack(anchor="w", pady=(3, 12))

        def pasang_field(label_teks: str, widget: tk.Widget) -> None:
            ttk.Label(body, text=label_teks).pack(anchor="w", pady=(6, 3))
            widget.pack(fill="x")

        tanggal_entry = ttk.Entry(body)
        tanggal_entry.insert(0, date.today().isoformat())
        pasang_field("Tanggal (YYYY-MM-DD)", tanggal_entry)

        jenis_combo = ttk.Combobox(
            body,
            values=("Pengeluaran", "Pemasukan"),
            state="readonly",
        )
        jenis_combo.set("Pengeluaran")
        pasang_field("Jenis Transaksi", jenis_combo)

        peta_kategori = {
            f"{k.nama} ({k.jenis})": k.id_entitas
            for k in kategori_list
            if k.id_entitas is not None
        }
        kategori_combo = ttk.Combobox(
            body,
            values=tuple(peta_kategori.keys()),
            state="readonly",
        )
        if peta_kategori:
            kategori_combo.set(next(iter(peta_kategori.keys())))
        pasang_field("Kategori", kategori_combo)

        peta_akun = {
            f"{a.nama} ({a.jenis})": a.id_entitas
            for a in akun_list
            if a.id_entitas is not None
        }
        akun_combo = ttk.Combobox(
            body,
            values=tuple(peta_akun.keys()),
            state="readonly",
        )
        if peta_akun:
            akun_combo.set(next(iter(peta_akun.keys())))
        pasang_field("Akun", akun_combo)

        keterangan_entry = ttk.Entry(body)
        pasang_field("Keterangan", keterangan_entry)

        nominal_entry = ttk.Entry(body)
        pasang_field("Nominal (Rupiah)", nominal_entry)

        def simpan(_event: tk.Event | None = None) -> None:
            sukses, pesan = self._trx_ctrl.simpan_transaksi(
                jenis=jenis_combo.get(),
                tanggal=tanggal_entry.get(),
                keterangan=keterangan_entry.get(),
                nominal_teks=nominal_entry.get(),
                kategori_id=peta_kategori.get(kategori_combo.get()),
                akun_id=peta_akun.get(akun_combo.get()),
            )
            if not sukses:
                messagebox.showerror("Validasi Gagal", pesan, parent=dialog)
                return
            dialog.destroy()
            self._muat_ulang_tabel()
            messagebox.showinfo("Berhasil", pesan, parent=self)

        dialog.bind("<Return>", simpan)
        dialog.bind("<Escape>", lambda _e: dialog.destroy())

        aksi = ttk.Frame(body)
        aksi.pack(fill="x", pady=(18, 0))
        ttk.Button(aksi, text="Batal", command=dialog.destroy).pack(side="right")
        ttk.Button(aksi, text="Simpan", command=simpan).pack(side="right", padx=8)