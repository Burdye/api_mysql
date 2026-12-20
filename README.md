# API Laundry MySQL

API Flask dengan pola endpoint seperti `api_mongo`. Endpoint tanpa nama tabel memakai tabel `pelanggan`.

## Menjalankan

1. Buat database dan tabel jika belum tersedia. Contoh dari folder ini

   ```sh
   mysql -u root -p -e "CREATE DATABASE db_laundry CHARACTER SET utf8mb4"
   mysql -u root -p db_laundry < schema.sql
   ```

   Jika tabel sudah ada, lewati impor dan gunakan nama database yang sesuai.
2. Salin `.env.example` menjadi `.env`, lalu sesuaikan host, port, pengguna, password dan nama database.
3. Pasang dependensi dan jalankan

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python app.py
   ```

API tersedia di `http://127.0.0.1:5000`. Impor `api_mysql.postman_collection.json` ke Postman untuk mencoba request.

## Endpoint

| Method | URL | Fungsi |
| --- | --- | --- |
| GET | /check | Memeriksa koneksi MySQL |
| POST | /create | Menambah pelanggan |
| GET | /read | Membaca semua pelanggan |
| PUT | /update/1 | Mengubah pelanggan dengan ID 1 |
| DELETE | /delete/1 | Menghapus pelanggan dengan ID 1 |

Untuk tabel lain, tambahkan nama tabel di depan jalur, misalnya `POST /layanan/create`, `GET /layanan/read`, `PUT /layanan/update/1`, dan `DELETE /layanan/delete/1`.

Tabel yang tersedia adalah `users`, `pelanggan`, `layanan`, `transaksi`, `detail_transaksi`, `pembayaran`, `aturan_denda`, dan `denda_transaksi`. ID relasi harus sudah ada. Penghapusan data yang masih dirujuk akan ditolak oleh database.

### API users

Gunakan `POST /users/create`, `GET /users/read`, `PUT /users/update/1`, dan `DELETE /users/delete/1`. Contoh body untuk create

```json
{
  "nama_karyawan": "Andi",
  "username": "andi",
  "role": "kasir"
}
```

API ini mengelola data karyawan. Fitur login dan password belum tersedia. Kolom password pada skema baru boleh bernilai NULL.

Jika database dibuat dengan skema lama yang mewajibkan password, jalankan migrasi berikut sekali dari folder ini sebelum membuat karyawan melalui API

```sh
mysql -u root -p db_laundry < migration_users_metadata.sql
```

Sesuaikan nama database dan pengguna MySQL. Migrasi mengizinkan nilai NULL pada kolom password dan mempertahankan nilai yang sudah tersimpan.

## Contoh JSON

Untuk `POST /create` gunakan body JSON berikut.

```json
{
  "nama_pelanggan": "Andi",
  "no_hp": "081234567890",
  "alamat": "Makassar"
}
```

Untuk `PUT /update/1`, kirim field yang ingin diubah.

```json
{
  "alamat": "Gowa"
}
```

Untuk `POST /layanan/create`

```json
{
  "nama_layanan": "Cuci Setrika",
  "satuan": "kg",
  "harga": 8000,
  "estimasi_jam": 24
}
```

Nilai DECIMAL pada respons dikirim sebagai string agar presisi tetap terjaga. Tanggal pada respons memakai format ISO. Untuk input DATETIME gunakan format `YYYY-MM-DD HH:MM:SS`. API ini menyimpan nilai transaksi yang dikirim klien dan belum menghitung total atau denda otomatis.

## Pengujian

Jalankan `python -m unittest -v` dari folder `api_mysql` setelah memasang dependensi. Tes menggunakan SQLite dalam memori untuk memeriksa alur route dan validasi. Untuk memastikan kompatibilitas dengan server, jalankan `GET /check` dan coba request Postman pada database MySQL yang sudah disiapkan.
