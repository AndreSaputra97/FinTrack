# FinTrack – Personal Finance Manager

Aplikasi desktop pencatat keuangan pribadi berbasis **Python**, **Tkinter**, dan **SQLite** yang dirancang untuk memenuhi ketentuan Tugas Kelompok Proyek Akhir Mata Kuliah Pemrograman Berorientasi Objek (PBO).

## Fitur Utama

- **Dashboard Keuangan**: menampilkan total saldo lintas akun, total pemasukan, total pengeluaran, dan daftar transaksi terbaru.
- **Manajemen Transaksi**: mencatat pemasukan/pengeluaran, memfilter berdasarkan jenis atau periode (`YYYY-MM`), serta menghapus transaksi dengan pemulihan saldo otomatis.
- **Kategori & Akun**: mengelola kategori pemasukan/pengeluaran serta akun/dompet (`Tunai`, `Bank`, `E-Wallet`).
- **Anggaran Bulanan**: menetapkan batas pengeluaran bulanan per kategori dan memantau persentase serta sisa anggaran.
- **Laporan & File I/O**: meninjau rekap keuangan, mengekspor laporan ke **CSV** atau **JSON**, dan mencatat aktivitas ke berkas log.

## Struktur Proyek

- `src/models/`: kelas domain, ABC (`EntitasKeuangan`), `Protocol` (`DapatDiekspor`), pewarisan & polimorfisme (`Transaksi`), serta enkapsulasi (`@property`).
- `src/repositories/`: koneksi `sqlite3`, inisialisasi skema, transaksi (`commit`/`rollback`), dan operasi CRUD berbasis _parameterized query_.
- `src/services/`: logika layanan keuangan (`LayananKeuangan`), _observer_ perubahan data, serta ekspor laporan (`Strategy`) dan pencatatan log.
- `src/controllers/`: jembatan MVC antara View dan Service tanpa SQL langsung.
- `src/views/`: antarmuka pengguna Tkinter (`FinTrackWindow`, `DashboardView`, `TransaksiView`, `KategoriView`, `AnggaranView`, `LaporanView`).
- `data/`: skrip `seed.sql`, basis data SQLite lokal, hasil ekspor, dan berkas log.
- `tests/`: rangkaian _unit test_ menggunakan `pytest`.

## Cara Instalasi & Menjalankan

1. Buat dan aktifkan _virtual environment_ (opsional namun disarankan):
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```
2. Pasang alat bantu pengembangan dan pengujian:
   `pip install -r requirements.txt`

3. Jalankan aplikasi:
   `python -m src.main`
