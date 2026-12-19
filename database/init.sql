-- Untuk schema MySQL baru yang kosong.

SET NAMES utf8mb4;

CREATE TABLE `gejala` (
  `kode_gejala` varchar(5) NOT NULL,
  `nama_gejala` varchar(255) NOT NULL,
  PRIMARY KEY (`kode_gejala`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `gejala` VALUES ('G1','Komputer tidak menyala sama sekali'),('G10','Komputer menyala tapi tidak masuk ke sistem operasi'),('G11','Tidak ada suara dari speaker bawaan'),('G12','Komputer berjalan lambat bahkan saat idle'),('G13','Keyboard tidak terdeteksi'),('G14','Mouse tidak bergerak meskipun lampu menyala'),('G15','USB port tidak berfungsi'),('G16','Komputer sering mati mendadak'),('G17','Layar menampilkan garis atau artefak aneh'),('G18','Tidak ada koneksi internet meski kabel LAN terpasang'),('G19','Komputer mengeluarkan suara beep pendek berulang'),('G2','Kipas power supply tidak berputar'),('G20','Komputer menyala tapi tidak ada tampilan di monitor'),('G21','Harddisk terdengar bunyi klik berulang (\"klik-klik\")'),('G22','File sering korup atau error saat disimpan'),('G23','Aplikasi sering crash tiba-tiba'),('G24','Layar monitor berkedip-kedip'),('G25','CPU usage selalu tinggi tanpa aplikasi besar terbuka'),('G3','Bunyi beep panjang berulang'),('G4','Layar tidak tampil, indikator hidup'),('G5','Komputer restart sendiri'),('G6','Blue screen saat menjalankan program berat'),('G7','Bau gosong dari dalam casing'),('G8','Komputer sering hang atau freeze'),('G9','Waktu dan tanggal BIOS sering reset');

CREATE TABLE `kerusakan` (
  `kode_kerusakan` varchar(5) NOT NULL,
  `nama_kerusakan` varchar(100) NOT NULL,
  `solusi` text DEFAULT NULL,
  PRIMARY KEY (`kode_kerusakan`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `kerusakan` VALUES ('K1','Power Supply rusak','Periksa kabel power, pastikan tegangan stabil. Jika kipas mati total atau bau gosong, segera ganti Power Supply dengan kapasitas daya (Watt) yang memadai.'),('K2','RAM bermasalah','Cabut RAM, bersihkan pin kuningan dengan penghapus karet, lalu pasang kembali dengan kencang. Jika masih bunyi beep berulang, coba pindahkan ke slot lain atau ganti RAM.'),('K3','Harddisk rusak','Segera backup data penting jika masih bisa masuk OS. Periksa kabel SATA. Jika terdengar bunyi klik kasar (mechanical failure) atau sering bad sector, ganti Harddisk/SSD.'),('K4','VGA/Monitor bermasalah','Periksa koneksi kabel VGA/HDMI ke monitor. Bersihkan pin VGA Card jika menggunakan GPU eksternal. Jika artefak masih muncul, kemungkinan chip memori VGA rusak.'),('K5','Motherboard bermasalah','Periksa apakah ada kapasitor yang menggelembung atau jalur yang terbakar. Cabut semua komponen eksternal lalu coba nyalakan. Kerusakan IC chipset biasanya membutuhkan penggantian Motherboard.'),('K6','Sistem operasi error','Lakukan System Restore atau Repair OS menggunakan flashdisk bootable. Scan menggunakan antivirus. Jika file sistem sudah terlalu korup, lakukan instal ulang (Install Windows/OS).'),('K7','Baterai CMOS habis','Ganti baterai CMOS (tipe CR2032) yang ada di motherboard. Setelah diganti, masuk ke BIOS lalu atur kembali tanggal, waktu, dan urutan booting.');

CREATE TABLE `aturan_cf` (
  `id_aturan` int(11) NOT NULL AUTO_INCREMENT,
  `kode_gejala` varchar(5) NOT NULL,
  `kode_kerusakan` varchar(5) NOT NULL,
  `cf_pakar` decimal(3,2) NOT NULL,
  PRIMARY KEY (`id_aturan`),
  KEY `kode_gejala` (`kode_gejala`),
  KEY `kode_kerusakan` (`kode_kerusakan`),
  CONSTRAINT `aturan_cf_ibfk_1` FOREIGN KEY (`kode_gejala`) REFERENCES `gejala` (`kode_gejala`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `aturan_cf_ibfk_2` FOREIGN KEY (`kode_kerusakan`) REFERENCES `kerusakan` (`kode_kerusakan`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `aturan_cf` VALUES (1,'G1','K1',0.80),(2,'G2','K1',0.70),(3,'G7','K1',0.90),(4,'G16','K1',0.70),(5,'G3','K2',0.60),(6,'G8','K2',0.60),(7,'G19','K2',0.70),(8,'G20','K2',0.80),(9,'G21','K3',0.90),(10,'G22','K3',0.70),(11,'G23','K3',0.60),(12,'G4','K4',0.70),(13,'G17','K4',0.60),(14,'G20','K4',0.80),(15,'G24','K4',0.60),(16,'G1','K5',0.80),(17,'G2','K5',0.70),(18,'G3','K5',0.60),(19,'G4','K5',0.70),(20,'G9','K5',0.80),(21,'G5','K6',0.50),(22,'G6','K6',0.60),(23,'G12','K6',0.60),(24,'G23','K6',0.60),(25,'G25','K6',0.50),(26,'G9','K7',0.80),(27,'G10','K6',0.70),(28,'G11','K5',0.60),(29,'G13','K5',0.60),(30,'G14','K5',0.50),(31,'G15','K5',0.70),(32,'G18','K5',0.50);

CREATE TABLE `users` (
  `email` varchar(100) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `telepon` varchar(20) DEFAULT NULL,
  `password_hash` varchar(255) NOT NULL,
  PRIMARY KEY (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `riwayat_konsultasi` (
  `id_riwayat` int(11) NOT NULL AUTO_INCREMENT,
  `email` varchar(100) NOT NULL,
  `waktu` datetime NOT NULL,
  `kode_kerusakan` varchar(5) NOT NULL,
  `nilai_cf` decimal(5,4) NOT NULL,
  `persentase` decimal(5,2) NOT NULL,
  PRIMARY KEY (`id_riwayat`),
  KEY `email` (`email`),
  KEY `kode_kerusakan` (`kode_kerusakan`),
  CONSTRAINT `riwayat_konsultasi_ibfk_1` FOREIGN KEY (`email`) REFERENCES `users` (`email`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `riwayat_konsultasi_ibfk_2` FOREIGN KEY (`kode_kerusakan`) REFERENCES `kerusakan` (`kode_kerusakan`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
