"""View Kategori untuk mengelola kategori transaksi dan akun/dompet."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.app_controller import KontrolerAplikasi
from src.models.account import Akun
from src.models.category import Kategori

JENIS_KATEGORI = ("Pengeluaran", "Pemasukan")
JENIS_AKUN = ("Tunai", "Bank", "E-Wallet")


class KategoriView(ttk.Frame):
    """Halaman pengelolaan kategori transaksi dan akun/dompet."""

    def __init__(self, parent: tk.Widget, app_ctrl: KontrolerAplikasi) -> None:
        from src.views.main_window import PALET_WARNA, format_rupiah

        super().__init__(parent, padding=(26, 22))
        self._palet = PALET_WARNA
        self._rp = format_rupiah
        self._app_ctrl = app_ctrl

        self._kategori_terpilih: Kategori | None = None
        self._peta_kategori: dict[str, Kategori] = {}

        self._akun_terpilih: Akun | None = None
        self._peta_akun: dict[str, Akun] = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._bangun_ui()
        self._muat_data()

    def _bangun_ui(self) -> None:
        ttk.Label(
            self,
            text="Kategori & Akun",
            font=("Segoe UI", 15, "bold"),
            foreground=self._palet["text"],
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

        # ================= PANEL KIRI: KATEGORI TRANSAKSI =================
        kiri = ttk.Frame(self, padding=(0, 0, 10, 0))
        kiri.grid(row=1, column=0, sticky="nsew")
        kiri.grid_columnconfigure(0, weight=1)
        kiri.grid_rowconfigure(1, weight=1)

        form_kat = tk.Frame(
            kiri,
            bg=self._palet["surface"],
            padx=12,
            pady=12,
            highlightbackground=self._palet["border"],
            highlightthickness=1,
        )
        form_kat.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        form_kat.grid_columnconfigure(1, weight=1)

        ttk.Label(form_kat, text="Kategori Transaksi", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )
        ttk.Label(form_kat, text="Nama:").grid(row=1, column=0, sticky="w", pady=3)
        self.kat_nama = ttk.Entry(form_kat)
        self.kat_nama.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=3)

        ttk.Label(form_kat, text="Jenis:").grid(row=2, column=0, sticky="w", pady=3)
        self.kat_jenis = ttk.Combobox(
            form_kat, values=JENIS_KATEGORI, state="readonly"
        )
        self.kat_jenis.set(JENIS_KATEGORI[0])
        self.kat_jenis.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=3)

        ttk.Label(form_kat, text="Deskripsi:").grid(row=3, column=0, sticky="w", pady=3)
        self.kat_deskripsi = ttk.Entry(form_kat)
        self.kat_deskripsi.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=3)

        ttk.Button(form_kat, text="Tambah Kategori", command=self._tambah_kategori).grid(
            row=4, column=0, columnspan=2, sticky="e", pady=(8, 0)
        )

        tabel_kat_frame = ttk.Frame(kiri)
        tabel_kat_frame.grid(row=1, column=0, sticky="nsew")
        tabel_kat_frame.grid_columnconfigure(0, weight=1)
        tabel_kat_frame.grid_rowconfigure(0, weight=1)

        self.tree_kategori = ttk.Treeview(
            tabel_kat_frame,
            columns=("nama", "jenis", "deskripsi"),
            show="headings",
            height=10,
        )
        self.tree_kategori.heading("nama", text="Nama Kategori")
        self.tree_kategori.heading("jenis", text="Jenis")
        self.tree_kategori.heading("deskripsi", text="Deskripsi")
        self.tree_kategori.column("nama", width=130)
        self.tree_kategori.column("jenis", width=95, anchor="center")
        self.tree_kategori.column("deskripsi", width=150)
        self.tree_kategori.grid(row=0, column=0, sticky="nsew")

        sb_kat = ttk.Scrollbar(tabel_kat_frame, orient="vertical", command=self.tree_kategori.yview)
        sb_kat.grid(row=0, column=1, sticky="ns")
        self.tree_kategori.configure(yscrollcommand=sb_kat.set)

        self.tree_kategori.bind("<<TreeviewSelect>>", self._saat_kategori_dipilih)
        self.tree_kategori.bind("<Delete>", lambda _e: self._hapus_kategori_terpilih())
        self.tree_kategori.bind("<Double-1>", lambda _e: self._buka_dialog_ubah_kategori())

        # Tombol Ubah & Hapus tepat di bawah tabel Kategori, rata kanan
        aksi_kat = ttk.Frame(kiri)
        aksi_kat.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.btn_hapus_kat = ttk.Button(
            aksi_kat,
            text="Hapus",
            command=self._hapus_kategori_terpilih,
            state="disabled",
        )
        self.btn_hapus_kat.pack(side="right")
        self.btn_ubah_kat = ttk.Button(
            aksi_kat,
            text="Ubah",
            command=self._buka_dialog_ubah_kategori,
            state="disabled",
        )
        self.btn_ubah_kat.pack(side="right", padx=(0, 8))

        # ================= PANEL KANAN: AKUN / DOMPET =================
        kanan = ttk.Frame(self, padding=(10, 0, 0, 0))
        kanan.grid(row=1, column=1, sticky="nsew")
        kanan.grid_columnconfigure(0, weight=1)
        kanan.grid_rowconfigure(1, weight=1)

        form_akun = tk.Frame(
            kanan,
            bg=self._palet["surface"],
            padx=12,
            pady=12,
            highlightbackground=self._palet["border"],
            highlightthickness=1,
        )
        form_akun.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        form_akun.grid_columnconfigure(1, weight=1)

        ttk.Label(form_akun, text="Akun / Dompet", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )
        ttk.Label(form_akun, text="Nama:").grid(row=1, column=0, sticky="w", pady=3)
        self.akun_nama = ttk.Entry(form_akun)
        self.akun_nama.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=3)

        ttk.Label(form_akun, text="Jenis:").grid(row=2, column=0, sticky="w", pady=3)
        self.akun_jenis = ttk.Combobox(form_akun, values=JENIS_AKUN, state="readonly")
        self.akun_jenis.set(JENIS_AKUN[0])
        self.akun_jenis.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=3)

        ttk.Label(form_akun, text="Saldo Awal:").grid(row=3, column=0, sticky="w", pady=3)
        self.akun_saldo = ttk.Entry(form_akun)
        self.akun_saldo.insert(0, "0")
        self.akun_saldo.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=3)

        ttk.Button(form_akun, text="Tambah Akun", command=self._tambah_akun).grid(
            row=4, column=0, columnspan=2, sticky="e", pady=(8, 0)
        )

        tabel_akun_frame = ttk.Frame(kanan)
        tabel_akun_frame.grid(row=1, column=0, sticky="nsew")
        tabel_akun_frame.grid_columnconfigure(0, weight=1)
        tabel_akun_frame.grid_rowconfigure(0, weight=1)

        self.tree_akun = ttk.Treeview(
            tabel_akun_frame,
            columns=("nama", "jenis", "saldo"),
            show="headings",
            height=10,
        )
        self.tree_akun.heading("nama", text="Nama Akun")
        self.tree_akun.heading("jenis", text="Jenis")
        self.tree_akun.heading("saldo", text="Saldo")
        self.tree_akun.column("nama", width=130)
        self.tree_akun.column("jenis", width=95, anchor="center")
        self.tree_akun.column("saldo", width=130, anchor="e")
        self.tree_akun.grid(row=0, column=0, sticky="nsew")

        sb_akun = ttk.Scrollbar(tabel_akun_frame, orient="vertical", command=self.tree_akun.yview)
        sb_akun.grid(row=0, column=1, sticky="ns")
        self.tree_akun.configure(yscrollcommand=sb_akun.set)

        self.tree_akun.bind("<<TreeviewSelect>>", self._saat_akun_dipilih)
        self.tree_akun.bind("<Delete>", lambda _e: self._hapus_akun_terpilih())
        self.tree_akun.bind("<Double-1>", lambda _e: self._buka_dialog_ubah_akun())

        # Tombol Ubah & Hapus tepat di bawah tabel Akun, rata kanan
        aksi_akun = ttk.Frame(kanan)
        aksi_akun.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.btn_hapus_akun = ttk.Button(
            aksi_akun,
            text="Hapus",
            command=self._hapus_akun_terpilih,
            state="disabled",
        )
        self.btn_hapus_akun.pack(side="right")
        self.btn_ubah_akun = ttk.Button(
            aksi_akun,
            text="Ubah",
            command=self._buka_dialog_ubah_akun,
            state="disabled",
        )
        self.btn_ubah_akun.pack(side="right", padx=(0, 8))

    # ----------------- SELECTION HANDLERS -----------------
    def _saat_kategori_dipilih(self, _event: tk.Event | None = None) -> None:
        sel = self.tree_kategori.selection()
        if not sel:
            self._kategori_terpilih = None
            self.btn_ubah_kat.configure(state="disabled")
            self.btn_hapus_kat.configure(state="disabled")
            return
        kat = self._peta_kategori.get(sel[0])
        self._kategori_terpilih = kat
        aktif = "normal" if kat is not None else "disabled"
        self.btn_ubah_kat.configure(state=aktif)
        self.btn_hapus_kat.configure(state=aktif)

    def _saat_akun_dipilih(self, _event: tk.Event | None = None) -> None:
        sel = self.tree_akun.selection()
        if not sel:
            self._akun_terpilih = None
            self.btn_ubah_akun.configure(state="disabled")
            self.btn_hapus_akun.configure(state="disabled")
            return
        akun = self._peta_akun.get(sel[0])
        self._akun_terpilih = akun
        aktif = "normal" if akun is not None else "disabled"
        self.btn_ubah_akun.configure(state=aktif)
        self.btn_hapus_akun.configure(state=aktif)

    # ----------------- MUAT DATA -----------------
    def _muat_data(self) -> None:
        for item in self.tree_kategori.get_children():
            self.tree_kategori.delete(item)
        self._peta_kategori.clear()
        self._kategori_terpilih = None
        self.btn_ubah_kat.configure(state="disabled")
        self.btn_hapus_kat.configure(state="disabled")

        for kat in self._app_ctrl.muat_kategori():
            row_id = self.tree_kategori.insert(
                "", "end", values=(kat.nama, kat.jenis, kat.deskripsi)
            )
            self._peta_kategori[row_id] = kat

        for item in self.tree_akun.get_children():
            self.tree_akun.delete(item)
        self._peta_akun.clear()
        self._akun_terpilih = None
        self.btn_ubah_akun.configure(state="disabled")
        self.btn_hapus_akun.configure(state="disabled")

        for akun in self._app_ctrl.muat_akun():
            row_id = self.tree_akun.insert(
                "", "end", values=(akun.nama, akun.jenis, self._rp(akun.saldo))
            )
            self._peta_akun[row_id] = akun

    # ----------------- TAMBAH -----------------
    def _tambah_kategori(self) -> None:
        sukses, pesan = self._app_ctrl.tambah_kategori(
            nama=self.kat_nama.get(),
            jenis=self.kat_jenis.get(),
            deskripsi=self.kat_deskripsi.get(),
        )
        if not sukses:
            messagebox.showerror("Gagal", pesan, parent=self)
            return
        self.kat_nama.delete(0, "end")
        self.kat_deskripsi.delete(0, "end")
        self._muat_data()
        messagebox.showinfo("Berhasil", pesan, parent=self)

    def _tambah_akun(self) -> None:
        sukses, pesan = self._app_ctrl.tambah_akun(
            nama=self.akun_nama.get(),
            jenis=self.akun_jenis.get(),
            saldo_teks=self.akun_saldo.get(),
        )
        if not sukses:
            messagebox.showerror("Gagal", pesan, parent=self)
            return
        self.akun_nama.delete(0, "end")
        self.akun_saldo.delete(0, "end")
        self.akun_saldo.insert(0, "0")
        self._muat_data()
        messagebox.showinfo("Berhasil", pesan, parent=self)

    # ----------------- UBAH (DETAIL) -----------------
    def _buka_dialog_ubah_kategori(self) -> None:
        target = self._kategori_terpilih
        if target is None or target.id_entitas is None:
            return

        dialog = tk.Toplevel(self)
        dialog.title("Ubah Kategori Transaksi")
        dialog.geometry("380x240")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=18)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(1, weight=1)

        ttk.Label(body, text="Nama Kategori:").grid(row=0, column=0, sticky="w", pady=(0, 8))
        nama_entry = ttk.Entry(body)
        nama_entry.insert(0, target.nama)
        nama_entry.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        ttk.Label(body, text="Jenis:").grid(row=1, column=0, sticky="w", pady=(0, 8))
        jenis_combo = ttk.Combobox(body, values=JENIS_KATEGORI, state="readonly")
        jenis_combo.set(target.jenis if target.jenis in JENIS_KATEGORI else JENIS_KATEGORI[0])
        jenis_combo.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        ttk.Label(body, text="Deskripsi:").grid(row=2, column=0, sticky="w", pady=(0, 8))
        desk_entry = ttk.Entry(body)
        desk_entry.insert(0, target.deskripsi)
        desk_entry.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        def simpan(_event: tk.Event | None = None) -> None:
            sukses, pesan = self._app_ctrl.ubah_kategori(
                kategori_id=target.id_entitas,
                nama=nama_entry.get(),
                jenis=jenis_combo.get(),
                deskripsi=desk_entry.get(),
            )
            if not sukses:
                messagebox.showerror("Gagal", pesan, parent=dialog)
                return
            dialog.destroy()
            self._muat_data()
            messagebox.showinfo("Berhasil", pesan, parent=self)

        dialog.bind("<Return>", simpan)
        dialog.bind("<Escape>", lambda _e: dialog.destroy())

        aksi = ttk.Frame(body)
        aksi.grid(row=3, column=0, columnspan=2, sticky="e", pady=(16, 0))
        ttk.Button(aksi, text="Batal", command=dialog.destroy).pack(side="right")
        ttk.Button(aksi, text="Simpan", command=simpan).pack(side="right", padx=(0, 8))
        nama_entry.focus_set()

    def _buka_dialog_ubah_akun(self) -> None:
        target = self._akun_terpilih
        if target is None or target.id_entitas is None:
            return

        dialog = tk.Toplevel(self)
        dialog.title("Ubah Akun / Dompet")
        dialog.geometry("370x245")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg=self._palet["surface"])

        body = tk.Frame(dialog, bg=self._palet["surface"], padx=18, pady=18)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(1, weight=1)

        tk.Label(
            body, text="Nama Akun:", bg=self._palet["surface"], fg=self._palet["text"]
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        nama_entry = ttk.Entry(body)
        nama_entry.insert(0, target.nama)
        nama_entry.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        tk.Label(
            body, text="Jenis:", bg=self._palet["surface"], fg=self._palet["text"]
        ).grid(row=1, column=0, sticky="w", pady=(0, 8))
        jenis_combo = ttk.Combobox(body, values=JENIS_AKUN, state="readonly")
        jenis_combo.set(target.jenis if target.jenis in JENIS_AKUN else JENIS_AKUN[0])
        jenis_combo.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        tk.Label(
            body, text="Saldo (Rp):", bg=self._palet["surface"], fg=self._palet["text"]
        ).grid(row=2, column=0, sticky="w", pady=(0, 8))
        saldo_entry = ttk.Entry(body)
        saldo_entry.insert(0, str(target.saldo))
        saldo_entry.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        def simpan(_event: tk.Event | None = None) -> None:
            sukses, pesan = self._app_ctrl.ubah_akun(
                akun_id=target.id_entitas,
                nama=nama_entry.get(),
                jenis=jenis_combo.get(),
                saldo_teks=saldo_entry.get(),
            )
            if not sukses:
                messagebox.showerror("Gagal", pesan, parent=dialog)
                return
            dialog.destroy()
            self._muat_data()
            messagebox.showinfo("Berhasil", pesan, parent=self)

        dialog.bind("<Return>", simpan)
        dialog.bind("<Escape>", lambda _e: dialog.destroy())

        aksi = tk.Frame(body, bg=self._palet["surface"])
        aksi.grid(row=3, column=0, columnspan=2, sticky="e", pady=(16, 0))
        ttk.Button(aksi, text="Batal", command=dialog.destroy).pack(side="right")
        ttk.Button(aksi, text="Simpan", command=simpan).pack(side="right", padx=(0, 8))
        nama_entry.focus_set()

    # ----------------- HAPUS -----------------
    def _hapus_kategori_terpilih(self) -> None:
        target = self._kategori_terpilih
        if target is None or target.id_entitas is None:
            return
        if not messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus kategori '{target.nama}'?",
            parent=self,
        ):
            return
        sukses, pesan = self._app_ctrl.hapus_kategori(target.id_entitas)
        if sukses:
            self._muat_data()
            messagebox.showinfo("Berhasil", pesan, parent=self)
        else:
            messagebox.showerror("Gagal", pesan, parent=self)

    def _hapus_akun_terpilih(self) -> None:
        target = self._akun_terpilih
        if target is None or target.id_entitas is None:
            return
        if not messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus akun '{target.nama}'?",
            parent=self,
        ):
            return
        sukses, pesan = self._app_ctrl.hapus_akun(target.id_entitas)
        if sukses:
            self._muat_data()
            messagebox.showinfo("Berhasil", pesan, parent=self)
        else:
            messagebox.showerror("Gagal", pesan, parent=self)