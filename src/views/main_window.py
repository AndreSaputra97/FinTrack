"""Jendela utama, palet warna, format Rupiah, dan navigasi halaman FinTrack."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import ttk

from src.controllers.app_controller import KontrolerAplikasi
from src.controllers.budget_ctrl import KontrolerAnggaran
from src.controllers.report_ctrl import KontrolerLaporan
from src.controllers.transaction_ctrl import KontrolerTransaksi
from src.views.budget_view import AnggaranView
from src.views.category_view import KategoriView
from src.views.dashboard_view import DashboardView
from src.views.report_view import LaporanView
from src.views.transaction_view import TransaksiView

PALET_WARNA = {
    "navy": "#17365D",
    "navy2": "#244A73",
    "bg": "#F3F6FA",
    "surface": "#FFFFFF",
    "text": "#263445",
    "muted": "#718096",
    "green": "#16865B",
    "red": "#D94F4F",
    "border": "#E2E8F0",
}


def format_rupiah(nilai: int) -> str:
    """Mengubah bilangan bulat Rupiah menjadi format 'Rp1.000.000'."""
    tanda = "-" if nilai < 0 else ""
    angka = abs(int(nilai))
    return f"{tanda}Rp{angka:,.0f}".replace(",", ".")


class FinTrackWindow(tk.Tk):
    """Jendela utama aplikasi desktop FinTrack berbasis arsitektur MVC."""

    def __init__(
        self,
        app_ctrl: KontrolerAplikasi,
        trx_ctrl: KontrolerTransaksi,
        budget_ctrl: KontrolerAnggaran,
        report_ctrl: KontrolerLaporan,
    ) -> None:
        super().__init__()
        self.app_ctrl = app_ctrl
        self.trx_ctrl = trx_ctrl
        self.budget_ctrl = budget_ctrl
        self.report_ctrl = report_ctrl

        self.title("FinTrack – Personal Finance Manager")
        self.geometry("1180x760")
        self.minsize(980, 650)
        self.configure(bg=PALET_WARNA["bg"])

        self.nav_buttons: dict[str, tk.Button] = {}
        self._setup_style()
        self._build_shell()
        self.app_ctrl.daftarkan_callback_navigasi(self._render_halaman)
        self.app_ctrl.pindah_halaman("Dashboard")

    def _setup_style(self) -> None:
        """Mengonfigurasi gaya widget ttk."""
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            rowheight=34,
            font=("Segoe UI", 9),
            background=PALET_WARNA["surface"],
            fieldbackground=PALET_WARNA["surface"],
            foreground=PALET_WARNA["text"],
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background="#EAF0F6",
            foreground=PALET_WARNA["navy"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", "#DCEAF7")],
            foreground=[("selected", PALET_WARNA["navy"])],
        )
        style.configure("TButton", padding=(10, 7), font=("Segoe UI", 9))
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=5)

    def _build_shell(self) -> None:
        """Membangun sidebar navigasi, header, dan area konten utama."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = tk.Frame(self, bg=PALET_WARNA["navy"], width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(
            sidebar,
            text="FINTRACK",
            bg=PALET_WARNA["navy"],
            fg="white",
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor="w", padx=22, pady=(27, 0))

        tk.Label(
            sidebar,
            text="PERSONAL FINANCE",
            bg=PALET_WARNA["navy"],
            fg="#B9CBE0",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", padx=23, pady=(0, 28))

        tk.Label(
            sidebar,
            text="MENU UTAMA",
            bg=PALET_WARNA["navy"],
            fg="#AFC2D8",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", padx=22, pady=(0, 9))

        for label, icon in [
            ("Dashboard", "▦"),
            ("Transaksi", "↕"),
            ("Kategori", "▤"),
            ("Anggaran", "◷"),
            ("Laporan", "▥"),
        ]:
            tombol = tk.Button(
                sidebar,
                text=f"  {icon}     {label}",
                anchor="w",
                padx=16,
                pady=11,
                bd=0,
                cursor="hand2",
                bg=PALET_WARNA["navy"],
                fg="#E5EDF5",
                activebackground=PALET_WARNA["navy2"],
                activeforeground="white",
                font=("Segoe UI", 10),
                command=lambda halaman=label: self.app_ctrl.pindah_halaman(halaman),
            )
            tombol.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[label] = tombol

        tk.Label(
            sidebar,
            text="FinTrack Desktop\nMVC + SQLite Edition",
            justify="left",
            bg=PALET_WARNA["navy"],
            fg="#AFC2D8",
            font=("Segoe UI", 8),
        ).pack(side="bottom", anchor="w", padx=22, pady=22)

        main_area = tk.Frame(self, bg=PALET_WARNA["bg"])
        main_area.grid(row=0, column=1, sticky="nsew")
        main_area.grid_columnconfigure(0, weight=1)
        main_area.grid_rowconfigure(1, weight=1)

        header = tk.Frame(main_area, bg=PALET_WARNA["surface"], height=68)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)

        self.header_title = tk.Label(
            header,
            text="Dashboard",
            bg=PALET_WARNA["surface"],
            fg=PALET_WARNA["text"],
            font=("Segoe UI", 16, "bold"),
        )
        self.header_title.grid(row=0, column=0, sticky="w", padx=28, pady=18)

        tk.Label(
            header,
            text=date.today().strftime("%d %B %Y"),
            bg=PALET_WARNA["surface"],
            fg=PALET_WARNA["muted"],
            font=("Segoe UI", 9),
        ).grid(row=0, column=1, padx=28)

        self.content = tk.Frame(main_area, bg=PALET_WARNA["bg"])
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    def _render_halaman(self, nama_halaman: str) -> None:
        """Menampilkan view sesuai halaman aktif."""
        self.header_title.configure(text=nama_halaman)
        for nama, tombol in self.nav_buttons.items():
            tombol.configure(
                bg=PALET_WARNA["navy2"] if nama == nama_halaman else PALET_WARNA["navy"],
                fg="white" if nama == nama_halaman else "#E5EDF5",
            )

        for widget in self.content.winfo_children():
            widget.destroy()

        if nama_halaman == "Dashboard":
            view = DashboardView(
                self.content,
                app_ctrl=self.app_ctrl,
                trx_ctrl=self.trx_ctrl,
            )
        elif nama_halaman == "Transaksi":
            view = TransaksiView(
                self.content,
                app_ctrl=self.app_ctrl,
                trx_ctrl=self.trx_ctrl,
            )
        elif nama_halaman == "Kategori":
            view = KategoriView(self.content, app_ctrl=self.app_ctrl)
        elif nama_halaman == "Anggaran":
            view = AnggaranView(
                self.content,
                app_ctrl=self.app_ctrl,
                budget_ctrl=self.budget_ctrl,
            )
        else:
            view = LaporanView(self.content, report_ctrl=self.report_ctrl)

        view.grid(row=0, column=0, sticky="nsew")