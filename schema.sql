-- Jalankan pada database db_laundry yang masih kosong.
CREATE TABLE pelanggan (
  id_pelanggan INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  nama_pelanggan VARCHAR(100) NOT NULL,
  no_hp VARCHAR(15) NOT NULL UNIQUE,
  alamat TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE users (
  id_user INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  nama_karyawan VARCHAR(100) NOT NULL,
  username VARCHAR(50) NOT NULL UNIQUE,
  password VARCHAR(255) NULL DEFAULT NULL,
  role VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE layanan (
  id_layanan INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  nama_layanan VARCHAR(100) NOT NULL,
  satuan VARCHAR(255) NOT NULL,
  harga DECIMAL(10,2) NOT NULL,
  estimasi_jam INT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE transaksi (
  id_transaksi INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  kode_nota VARCHAR(20) NOT NULL UNIQUE,
  id_pelanggan INT NOT NULL,
  id_user INT NOT NULL,
  tgl_masuk DATETIME,
  tgl_estimasi_selesai DATETIME NOT NULL,
  total_biaya DECIMAL(12,2),
  status_cucian VARCHAR(20),
  status_pembayaran VARCHAR(20),
  CONSTRAINT fk_transaksi_id_pelanggan FOREIGN KEY (id_pelanggan) REFERENCES pelanggan (id_pelanggan) ON DELETE RESTRICT,
  CONSTRAINT fk_transaksi_id_user FOREIGN KEY (id_user) REFERENCES users (id_user) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE detail_transaksi (
  id_detail INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id_transaksi INT NOT NULL,
  id_layanan INT NOT NULL,
  kuantitas DECIMAL(5,2) NOT NULL,
  subtotal DECIMAL(12,2) NOT NULL,
  catatan VARCHAR(255),
  CONSTRAINT fk_detail_transaksi_id_transaksi FOREIGN KEY (id_transaksi) REFERENCES transaksi (id_transaksi) ON DELETE RESTRICT,
  CONSTRAINT fk_detail_transaksi_id_layanan FOREIGN KEY (id_layanan) REFERENCES layanan (id_layanan) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE pembayaran (
  id_pembayaran INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id_transaksi INT NOT NULL,
  tgl_bayar DATETIME,
  metode VARCHAR(255) NOT NULL,
  nominal_bayar DECIMAL(12,2) NOT NULL,
  CONSTRAINT fk_pembayaran_id_transaksi FOREIGN KEY (id_transaksi) REFERENCES transaksi (id_transaksi) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE aturan_denda (
  id_aturan_denda INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  denda_per_hari DECIMAL(10,2) NOT NULL,
  masa_tenggang_hari INT NOT NULL DEFAULT 0,
  aktif BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE denda_transaksi (
  id_denda INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id_transaksi INT NOT NULL,
  jumlah_hari_terlambat INT NOT NULL,
  nominal_denda DECIMAL(12,2) NOT NULL,
  tgl_dikenakan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status_denda VARCHAR(20) NOT NULL DEFAULT 'belum_dibayar',
  CONSTRAINT fk_denda_transaksi FOREIGN KEY (id_transaksi) REFERENCES transaksi (id_transaksi) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
