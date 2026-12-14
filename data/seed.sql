-- Data contoh awal (seed) untuk FinTrack
-- Dijalankan secara idempotent menggunakan INSERT OR IGNORE

INSERT OR IGNORE INTO akun (id, nama, jenis, saldo) VALUES
    (1, 'Dompet Tunai', 'Tunai', 1000000),
    (2, 'Rekening Bank Utama', 'Bank', 2500000);

INSERT OR IGNORE INTO kategori (id, nama, jenis, deskripsi) VALUES
    (1, 'Pekerjaan', 'Pemasukan', 'Gaji, honor, dan pendapatan utama'),
    (2, 'Makanan', 'Pengeluaran', 'Makan sehari-hari, kopi, dan jajan'),
    (3, 'Transportasi', 'Pengeluaran', 'Bahan bakar, parkir, dan ongkos perjalanan'),
    (4, 'Kebutuhan', 'Pengeluaran', 'Kebutuhan bulanan rumah tangga atau kuliah'),
    (5, 'Hiburan', 'Pengeluaran', 'ReKreasi, game, dan hiburan santai');

INSERT OR IGNORE INTO transaksi (id, akun_id, kategori_id, tanggal, keterangan, jenis, nominal) VALUES
    (1, 2, 1, '2026-12-01', 'Gaji bulanan', 'Pemasukan', 3000000),
    (2, 1, 2, '2026-12-02', 'Makan siang', 'Pengeluaran', 25000),
    (3, 1, 3, '2026-12-03', 'Bensin', 'Pengeluaran', 50000),
    (4, 1, 4, '2026-12-04', 'Belanja bulanan', 'Pengeluaran', 100000);

INSERT OR IGNORE INTO anggaran (id, kategori_id, periode, batas_nominal) VALUES
    (1, 2, '2026-12', 600000),
    (2, 3, '2026-12', 300000),
    (3, 4, '2026-12', 500000);