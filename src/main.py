"""
FinTrack - Personal Finance Manager
Prototype GUI entry point. Run: python main.py

Note: current data is temporary (in memory), not yet stored in SQLite.
The next development step is to move these views into src/views and connect
Controllers, Services and Repositories. SQL must stay outside the View layer.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

APP_NAME = "FinTrack"
C = {
    "navy": "#17365D", "navy2": "#244A73", "bg": "#F3F6FA",
    "surface": "#FFFFFF", "text": "#263445", "muted": "#718096",
    "green": "#16865B", "red": "#D94F4F", "border": "#E2E8F0",
}


def rupiah(value: int) -> str:
    return f"Rp{value:,.0f}".replace(",", ".")


class FinTrackApp(tk.Tk):
    """Main application window and navigation."""

    def __init__(self) -> None:
        super().__init__()
        self.title("FinTrack – Personal Finance Manager")
        self.geometry("1180x760")
        self.minsize(980, 650)
        self.configure(bg=C["bg"])

        # Sample data only; replace with Controller/Repository data later.
        self.initial_balance = 1_000_000
        self.transactions: list[dict[str, object]] = [
            {"date": "2026-12-01", "description": "Gaji bulanan",
             "category": "Pekerjaan", "type": "Pemasukan", "amount": 3_000_000},
            {"date": "2026-12-02", "description": "Makan siang",
             "category": "Makanan", "type": "Pengeluaran", "amount": 25_000},
            {"date": "2026-12-03", "description": "Bensin",
             "category": "Transportasi", "type": "Pengeluaran", "amount": 50_000},
            {"date": "2026-12-04", "description": "Belanja bulanan",
             "category": "Kebutuhan", "type": "Pengeluaran", "amount": 100_000},
        ]
        self.nav_buttons: dict[str, tk.Button] = {}
        self._setup_style()
        self._build_shell()
        self.show_page("Dashboard")

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=34, font=("Segoe UI", 9),
                        background=C["surface"], fieldbackground=C["surface"],
                        foreground=C["text"], borderwidth=0)
        style.configure("Treeview.Heading", background="#EAF0F6",
                        foreground=C["navy"], font=("Segoe UI", 9, "bold"),
                        relief="flat")
        style.map("Treeview", background=[("selected", "#DCEAF7")],
                  foreground=[("selected", C["navy"])])
        style.configure("TButton", padding=(10, 7), font=("Segoe UI", 9))
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=6)

    def _build_shell(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = tk.Frame(self, bg=C["navy"], width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(sidebar, text="FINTRACK", bg=C["navy"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=22, pady=(27, 0))
        tk.Label(sidebar, text="PERSONAL FINANCE", bg=C["navy"], fg="#B9CBE0",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=23, pady=(0, 28))
        tk.Label(sidebar, text="MENU UTAMA", bg=C["navy"], fg="#AFC2D8",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=22, pady=(0, 9))

        for label, icon in [
            ("Dashboard", "▦"), ("Transaksi", "↕"), ("Kategori", "▤"),
            ("Anggaran", "◷"), ("Laporan", "▥"),
        ]:
            button = tk.Button(
                sidebar, text=f"  {icon}     {label}", anchor="w",
                padx=16, pady=11, bd=0, cursor="hand2",
                bg=C["navy"], fg="#E5EDF5", activebackground=C["navy2"],
                activeforeground="white", font=("Segoe UI", 10),
                command=lambda p=label: self.show_page(p),
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[label] = button

        tk.Label(sidebar, text="FinTrack Desktop\nPrototype 0.1",
                 justify="left", bg=C["navy"], fg="#AFC2D8",
                 font=("Segoe UI", 8)).pack(side="bottom", anchor="w", padx=22, pady=22)

        main = tk.Frame(self, bg=C["bg"])
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        header = tk.Frame(main, bg=C["surface"], height=68)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)
        self.header_title = tk.Label(header, text="Dashboard", bg=C["surface"],
                                     fg=C["text"], font=("Segoe UI", 16, "bold"))
        self.header_title.grid(row=0, column=0, sticky="w", padx=28, pady=18)
        tk.Label(header, text=date.today().strftime("%d %B %Y"),
                 bg=C["surface"], fg=C["muted"],
                 font=("Segoe UI", 9)).grid(row=0, column=1, padx=28)

        self.content = tk.Frame(main, bg=C["bg"])
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    def show_page(self, page: str) -> None:
        self.header_title.configure(text=page)
        for name, button in self.nav_buttons.items():
            button.configure(bg=C["navy2"] if name == page else C["navy"],
                             fg="white" if name == page else "#E5EDF5")
        for widget in self.content.winfo_children():
            widget.destroy()

        frame = ttk.Frame(self.content, padding=(26, 22))
        frame.grid(row=0, column=0, sticky="nsew")
        frame.grid_columnconfigure(0, weight=1)
        if page == "Dashboard":
            self._dashboard(frame)
        elif page == "Transaksi":
            self._transactions_page(frame)
        else:
            self._placeholder(frame, page)

    def _title(self, parent: ttk.Frame, title: str, subtitle: str) -> None:
        ttk.Label(parent, text=title, font=("Segoe UI", 15, "bold"),
                  foreground=C["text"]).pack(anchor="w")
        ttk.Label(parent, text=subtitle, foreground=C["muted"],
                  font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 15))

    def _summary(self) -> tuple[int, int, int]:
        income = sum(int(t["amount"]) for t in self.transactions
                     if t["type"] == "Pemasukan")
        expense = sum(int(t["amount"]) for t in self.transactions
                      if t["type"] == "Pengeluaran")
        return self.initial_balance + income - expense, income, expense

    def _card(self, parent: tk.Widget, title: str, value: str,
              color: str, note: str) -> tk.Frame:
        card = tk.Frame(parent, bg=C["surface"], padx=18, pady=16,
                        highlightbackground=C["border"], highlightthickness=1)
        tk.Label(card, text=title, bg=C["surface"], fg=C["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(card, text=value, bg=C["surface"], fg=color,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(8, 4))
        tk.Label(card, text=note, bg=C["surface"], fg=C["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w")
        return card

    def _tree(self, parent: tk.Widget, height: int = 9) -> ttk.Treeview:
        columns = ("date", "description", "category", "type", "amount")
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=height)
        specs = [
            ("date", "Tanggal", 105, "center"),
            ("description", "Keterangan", 230, "w"),
            ("category", "Kategori", 145, "w"),
            ("type", "Jenis", 110, "center"),
            ("amount", "Nominal", 145, "e"),
        ]
        for key, heading, width, anchor in specs:
            tree.heading(key, text=heading)
            tree.column(key, width=width, anchor=anchor)
        tree.tag_configure("income", foreground=C["green"])
        tree.tag_configure("expense", foreground=C["red"])
        return tree

    def _fill_tree(self, tree: ttk.Treeview) -> None:
        for item in reversed(self.transactions):
            tag = "income" if item["type"] == "Pemasukan" else "expense"
            tree.insert("", "end", values=(
                item["date"], item["description"], item["category"],
                item["type"], rupiah(int(item["amount"]))
            ), tags=(tag,))

    def _dashboard(self, parent: ttk.Frame) -> None:
        self._title(parent, "Ringkasan Keuangan",
                    "Pantau kondisi keuangan pribadi Anda dalam satu tampilan.")
        balance, income, expense = self._summary()
        cards = tk.Frame(parent, bg=C["bg"])
        cards.pack(fill="x", pady=(0, 21))
        for i in range(3):
            cards.grid_columnconfigure(i, weight=1)
        data = [
            ("Total Saldo", rupiah(balance), C["navy"],
             "Saldo awal + pemasukan - pengeluaran"),
            ("Total Pemasukan", rupiah(income), C["green"], "Akumulasi pemasukan"),
            ("Total Pengeluaran", rupiah(expense), C["red"], "Akumulasi pengeluaran"),
        ]
        for i, item in enumerate(data):
            self._card(cards, *item).grid(row=0, column=i, sticky="ew",
                                          padx=(0 if i == 0 else 8, 8 if i < 2 else 0))

        row = tk.Frame(parent, bg=C["bg"])
        row.pack(fill="x", pady=(0, 9))
        tk.Label(row, text="Transaksi Terbaru", bg=C["bg"], fg=C["text"],
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(row, text="Lihat Semua",
                   command=lambda: self.show_page("Transaksi")).pack(side="right")
        tree = self._tree(parent, 9)
        tree.pack(fill="both", expand=True)
        self._fill_tree(tree)
        ttk.Label(parent,
                  text="Data saat ini adalah data contoh dan belum tersimpan permanen.",
                  foreground=C["muted"], font=("Segoe UI", 8)).pack(anchor="w", pady=(10, 0))

    def _transactions_page(self, parent: ttk.Frame) -> None:
        self._title(parent, "Daftar Transaksi",
                    "Kelola catatan pemasukan dan pengeluaran.")
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Button(toolbar, text="+ Tambah Transaksi",
                   command=self._add_transaction).pack(side="left")
        ttk.Label(toolbar, text="  Data prototipe (sementara)",
                  foreground=C["muted"]).pack(side="left", padx=8)

        table = ttk.Frame(parent)
        table.pack(fill="both", expand=True)
        table.grid_columnconfigure(0, weight=1)
        table.grid_rowconfigure(0, weight=1)
        tree = self._tree(table, 15)
        tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(table, orient="vertical", command=tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        tree.configure(yscrollcommand=scroll.set)
        self._fill_tree(tree)

    def _add_transaction(self) -> None:
        dialog = tk.Toplevel(self)
        dialog.title("Tambah Transaksi")
        dialog.geometry("420x450")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=22)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="Transaksi Baru",
                  font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(body, text="Lengkapi informasi transaksi.",
                  foreground=C["muted"]).pack(anchor="w", pady=(3, 14))

        def field(label: str, widget: tk.Widget) -> None:
            ttk.Label(body, text=label).pack(anchor="w", pady=(7, 4))
            widget.pack(fill="x")

        date_entry = ttk.Entry(body)
        date_entry.insert(0, date.today().isoformat())
        field("Tanggal (YYYY-MM-DD)", date_entry)

        description = ttk.Entry(body)
        field("Keterangan", description)

        category = ttk.Combobox(body, values=(
            "Gaji", "Makanan", "Transportasi", "Kebutuhan", "Hiburan"
        ))
        category.set("Makanan")
        field("Kategori", category)

        trans_type = ttk.Combobox(body, values=("Pemasukan", "Pengeluaran"),
                                  state="readonly")
        trans_type.set("Pengeluaran")
        field("Jenis transaksi", trans_type)

        amount = ttk.Entry(body)
        field("Nominal (angka Rupiah)", amount)

        def save() -> None:
            try:
                datetime.strptime(date_entry.get().strip(), "%Y-%m-%d")
                value = int(amount.get().strip().replace(".", "").replace(",", ""))
                if value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Input tidak valid",
                    "Tanggal harus YYYY-MM-DD dan nominal harus angka lebih dari 0.",
                    parent=dialog)
                return

            if not description.get().strip() or not category.get().strip():
                messagebox.showerror("Input tidak lengkap",
                                     "Keterangan dan kategori wajib diisi.",
                                     parent=dialog)
                return

            self.transactions.append({
                "date": date_entry.get().strip(),
                "description": description.get().strip(),
                "category": category.get().strip(),
                "type": trans_type.get(),
                "amount": value,
            })
            dialog.destroy()
            self.show_page("Transaksi")
            messagebox.showinfo(
                "Berhasil",
                "Transaksi ditambahkan ke data sementara. Penyimpanan SQLite "
                "akan diintegrasikan pada tahap backend.",
                parent=self)

        actions = ttk.Frame(body)
        actions.pack(fill="x", pady=(20, 0))
        ttk.Button(actions, text="Batal", command=dialog.destroy).pack(side="right")
        ttk.Button(actions, text="Simpan", command=save).pack(side="right", padx=8)

    def _placeholder(self, parent: ttk.Frame, page: str) -> None:
        descriptions = {
            "Kategori": "Kelola kategori pemasukan dan pengeluaran.",
            "Anggaran": "Tetapkan batas pengeluaran bulanan per kategori.",
            "Laporan": "Tinjau ringkasan keuangan dan ekspor CSV/JSON.",
        }
        self._title(parent, page, descriptions.get(page, "Pengaturan aplikasi."))
        panel = tk.Frame(parent, bg=C["surface"], padx=24, pady=24,
                         highlightbackground=C["border"], highlightthickness=1)
        panel.pack(fill="x")
        tk.Label(panel, text=f"Modul {page} belum diimplementasikan",
                 bg=C["surface"], fg=C["navy"],
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(
            panel,
            text=("Navigasi halaman sudah disiapkan. Pada tahap berikutnya, "
                  "modul ini akan dihubungkan ke Controller, Service, Repository, dan SQLite."),
            bg=C["surface"], fg=C["muted"], font=("Segoe UI", 9),
            wraplength=720, justify="left"
        ).pack(anchor="w", pady=(8, 0))


def main() -> None:
    app = FinTrackApp()
    app.mainloop()


if __name__ == "__main__":
    main()
