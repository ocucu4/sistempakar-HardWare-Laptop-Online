# basis_pengetahuan.py

gejala = {
    "G1": "Komputer tidak menyala sama sekali",
    "G2": "Kipas power supply tidak berputar",
    "G3": "Bunyi beep panjang berulang",
    "G4": "Layar tidak tampil, indikator hidup",
    "G5": "Komputer restart sendiri",
    "G6": "Blue screen saat menjalankan program berat",
    "G7": "Bau gosong dari dalam casing",
    "G8": "Komputer sering hang atau freeze",
    "G9": "Waktu dan tanggal BIOS sering reset",
    "G10": "Komputer menyala tapi tidak masuk ke sistem operasi",
    "G11": "Tidak ada suara dari speaker bawaan",
    "G12": "Komputer berjalan lambat bahkan saat idle",
    "G13": "Keyboard tidak terdeteksi",
    "G14": "Mouse tidak bergerak meskipun lampu menyala",
    "G15": "USB port tidak berfungsi",
    "G16": "Komputer sering mati mendadak",
    "G17": "Layar menampilkan garis atau artefak aneh",
    "G18": "Tidak ada koneksi internet meski kabel LAN terpasang",
    "G19": "Komputer mengeluarkan suara beep pendek berulang",
    "G20": "Komputer menyala tapi tidak ada tampilan di monitor",
    "G21": "Harddisk terdengar bunyi klik berulang ('klik-klik')",
    "G22": "File sering korup atau error saat disimpan",
    "G23": "Aplikasi sering crash tiba-tiba",
    "G24": "Layar monitor berkedip-kedip",
    "G25": "CPU usage selalu tinggi tanpa aplikasi besar terbuka"
}

kerusakan = {
    "K1": "Power Supply rusak",
    "K2": "RAM bermasalah",
    "K3": "Harddisk rusak",
    "K4": "VGA/Monitor bermasalah",
    "K5": "Motherboard bermasalah",
    "K6": "Sistem operasi error",
    "K7": "Baterai CMOS habis"
}

aturan_cf = [
    # K1: Power Supply rusak (G1, G2, G7, G16)
    {"gejala": "G1", "kerusakan": "K1", "cf_pakar": 0.8},
    {"gejala": "G2", "kerusakan": "K1", "cf_pakar": 0.7},
    {"gejala": "G7", "kerusakan": "K1", "cf_pakar": 0.9},
    {"gejala": "G16", "kerusakan": "K1", "cf_pakar": 0.7},

    # K2: RAM bermasalah (G3, G8, G19, G20)
    {"gejala": "G3", "kerusakan": "K2", "cf_pakar": 0.6},
    {"gejala": "G8", "kerusakan": "K2", "cf_pakar": 0.6},
    {"gejala": "G19", "kerusakan": "K2", "cf_pakar": 0.7},
    {"gejala": "G20", "kerusakan": "K2", "cf_pakar": 0.8},

    # K3: Harddisk rusak (G21, G22, G23)
    {"gejala": "G21", "kerusakan": "K3", "cf_pakar": 0.9},
    {"gejala": "G22", "kerusakan": "K3", "cf_pakar": 0.7},
    {"gejala": "G23", "kerusakan": "K3", "cf_pakar": 0.6},

    # K4: VGA/Monitor bermasalah (G4, G17, G20, G24)
    {"gejala": "G4", "kerusakan": "K4", "cf_pakar": 0.7},
    {"gejala": "G17", "kerusakan": "K4", "cf_pakar": 0.6},
    {"gejala": "G20", "kerusakan": "K4", "cf_pakar": 0.8},
    {"gejala": "G24", "kerusakan": "K4", "cf_pakar": 0.6},

    # K5: Motherboard bermasalah (G1, G2, G3, G4, G9)
    {"gejala": "G1", "kerusakan": "K5", "cf_pakar": 0.8},
    {"gejala": "G2", "kerusakan": "K5", "cf_pakar": 0.7},
    {"gejala": "G3", "kerusakan": "K5", "cf_pakar": 0.6},
    {"gejala": "G4", "kerusakan": "K5", "cf_pakar": 0.7},
    {"gejala": "G9", "kerusakan": "K5", "cf_pakar": 0.8},

    # K6: Sistem operasi error (G5, G6, G12, G23, G25)
    {"gejala": "G5", "kerusakan": "K6", "cf_pakar": 0.5},
    {"gejala": "G6", "kerusakan": "K6", "cf_pakar": 0.6},
    {"gejala": "G12", "kerusakan": "K6", "cf_pakar": 0.6},
    {"gejala": "G23", "kerusakan": "K6", "cf_pakar": 0.6},
    {"gejala": "G25", "kerusakan": "K6", "cf_pakar": 0.5},

    # K7: Baterai CMOS habis (G9)
    {"gejala": "G9", "kerusakan": "K7", "cf_pakar": 0.8}
]