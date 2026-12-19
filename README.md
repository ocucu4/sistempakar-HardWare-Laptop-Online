# Sistem Pakar Hardware Laptop — Flask dan MySQL

Folder ini merupakan salinan khusus deployment. Folder asli dan MySQL di laptop tetap terpisah. Gunakan folder ini saja sebagai root repositori GitHub. Jangan unggah ZIP atau dump MySQL asli.

## 1. Siapkan MySQL cloud

1. Siapkan layanan MySQL 8 yang dapat dijangkau dari Vercel melalui TLS. Catat hostname, port, nama database, pengguna, dan sandi dari panel penyedia. Pilih region dekat aplikasi.
2. Hubungkan MySQL Workbench ke **server cloud** dengan SSL dan sertifikat CA sesuai penyedia. Gunakan akun migrasi yang boleh membuat tabel. Pilih schema kosong, misalnya db_sistem_pakar. Bila penyedia hanya mengizinkan defaultdb, gunakan nama itu.
3. Buka database/init.sql melalui File → Open SQL Script. Pastikan schema aktif benar dengan SELECT DATABASE(). Jalankan seluruh skrip satu kali. Jangan gunakan database lama. Skrip tidak menghapus tabel yang sudah ada dan memerlukan schema kosong.
4. Periksa isi tabel. Hasil awal harus 25 gejala, 7 kerusakan, 32 aturan_cf, 0 users dan 0 riwayat_konsultasi. Jika data pengetahuan telah berubah setelah dump dibuat, perbarui tiga tabel referensi dari sumber terbaru sebelum digunakan.
5. Siapkan pengguna aplikasi terpisah dengan izin SELECT pada kelima tabel serta INSERT pada users dan riwayat_konsultasi. Gunakan kredensial ini di Vercel. Jangan gunakan root. Jangan membuka port MySQL laptop ke internet.

Pengguna versi cloud mendaftar ulang dengan kata sandi minimal 10 karakter. Akun dan riwayat asli tidak ikut. Skema baru memerlukan users.password_hash. Jangan memakai dump lama langsung karena skemanya belum memiliki kolom ini.

## 2. Unggah ke GitHub

Buat repositori privat kosong lalu buka PowerShell di folder salinan ini. Ganti URL contoh.

```powershell
git init
git add .
git status --short
```

Periksa daftar file. Sertakan database/init.sql yang tersaring. Jangan lanjut jika ada sandi, .env asli, dump pribadi, file .pem, atau folder virtual environment.

```powershell
git commit -m "Siapkan aplikasi Flask dan MySQL untuk Vercel"
git branch -M main
git remote add origin https://github.com/NAMA/REPO.git
git push -u origin main
```

## 3. Konfigurasi Vercel

Impor repositori dari GitHub. Root Directory adalah direktori yang langsung memuat app.py, requirements.txt, public, dan templates. Pilih Flask dan biarkan Build Command, Install Command dan Output Directory mengikuti pengaturan bawaan. Isi Environment Variables sebelum menekan Deploy.

| Variabel | Isi |
|---|---|
| FLASK_SECRET_KEY | Kunci sesi acak privat minimal 32 karakter. Pertahankan nilainya antar-deployment. |
| MYSQL_HOST | Nama DNS MySQL cloud tanpa protokol atau port. Jangan gunakan localhost. |
| MYSQL_PORT | Port dari penyedia, bisa berbeda dari 3306. |
| MYSQL_DATABASE | Nama schema yang dipakai saat impor. |
| MYSQL_USER | Username MySQL aplikasi. |
| MYSQL_PASSWORD | Sandi pengguna MySQL tersebut. |
| MYSQL_CA_PEM | Opsional untuk CA publik. Jika penyedia memberi CA privat, salin teks sertifikat CA lengkap termasuk baris BEGIN dan END. Jangan unggah private key. |

Buat FLASK_SECRET_KEY sendiri di terminal lokal dan simpan hasilnya hanya di pengaturan rahasia Vercel.

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Gunakan database dan kunci sesi terpisah untuk Preview. Deploy ulang setelah mengubah variabel. Template .env.example hanya daftar nama variabel. Aplikasi membaca environment proses, tidak memuat .env otomatis.

## 4. Verifikasi setelah deploy

- Pastikan halaman login dan /static/style.css terbuka melalui HTTPS.
- Buka [Sistem Pakar](https://sistempakar-hard-ware-laptop-online.vercel.app/) dan pilih **Daftar Sekarang**. Gunakan akun uji masing-masing dengan data fiktif dan kata sandi unik minimal 10 karakter. Jangan cantumkan kredensial aktif di repositori.
- Pilih hanya G1 dan G2 dengan tingkat **Sangat Yakin (1,0)**, lalu jalankan diagnosis satu kali. Dengan data awal, Power Supply rusak dan Motherboard bermasalah sama-sama mendapat 94%.
- Riwayat menyimpan satu hasil teratas per pemeriksaan. Jika nilainya seri, hanya hasil pertama yang disimpan. Pada pengujian online, entri yang muncul adalah Power Supply rusak.
- Pastikan hasil masuk riwayat setelah keluar dan masuk lagi. Coba akun kedua untuk memeriksa isolasi riwayat.
- Jika muncul 503, periksa kode di runtime logs. 1045 terkait kredensial, 1049 terkait schema, 1146 terkait tabel, 1054 terkait kolom, 2003 terkait jaringan. Periksa CA dan hostname bila TLS gagal. Jangan menonaktifkan verifikasi TLS.
- Login lama hanya memeriksa email. Salinan ini memakai hash kata sandi Werkzeug, cookie sesi HttpOnly, Secure di Vercel dan token CSRF. Tidak ada verifikasi kepemilikan email, reset sandi atau pembatasan laju khusus. Gunakan data fiktif selama uji kelas dan tambahkan kontrol tersebut sebelum penggunaan publik luas.

## 5. Uji di Windows

Gunakan Python dengan virtual environment baru dan schema MySQL uji terpisah yang sudah diisi init.sql. Server memakai port 5001 agar tidak mengganggu aplikasi asli.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
$env:MYSQL_HOST='127.0.0.1'
$env:MYSQL_PORT='3306'
$env:MYSQL_DATABASE='db_pakar_uji'
$env:MYSQL_USER='pengguna_uji'
$env:MYSQL_PASSWORD=(Get-Credential -UserName $env:MYSQL_USER -Message 'MySQL lokal').GetNetworkCredential().Password
.\.venv\Scripts\python.exe app.py
```

Buka http://127.0.0.1:5001. Setelah selesai tekan Ctrl+C dan tutup terminal. Tanpa FLASK_SECRET_KEY lokal, sesi berakhir setiap restart.

Dua tes dasar berjalan tanpa MySQL. Untuk tes integrasi, gunakan **hanya database sekali pakai**. Setelah mengatur variabel di atas, isi `$env:TEST_DISPOSABLE_MYSQL='yes'` lalu ulang perintah unittest. Tes ini menambahkan akun dan riwayat fiktif.

## Hasil pemeriksaan

Instalasi requirements.txt, impor init.sql pada instance MySQL 8 lokal terpisah, pemeriksaan route dan CSS, registrasi, penolakan sandi salah, login, diagnosis, riwayat dan logout berhasil. Pengaturan verifikasi TLS diuji dengan koneksi tiruan. Server cloud dan deployment Vercel belum diuji.

Referensi teknis [Flask di Vercel](https://vercel.com/docs/frameworks/backend/flask) dan [parameter MySQL Connector/Python](https://dev.mysql.com/doc/connector-python/en/connector-python-connectargs.html).
