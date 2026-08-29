# 🛒 RedPOS Pro - MarvelMart (Windows Desktop POS)

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%2011%20%7C%2010-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![UI Framework](https://img.shields.io/badge/UI-CustomTkinter-DC2626?style=for-the-badge)
![Computer Vision](https://img.shields.io/badge/Face%20ID-OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![PDF Engine](https://img.shields.io/badge/Struk%20PDF-ReportLab-16A34A?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-red?style=for-the-badge)

**Aplikasi Desktop Kasir Modern (Point of Sale) untuk Windows dengan Tema Elegan Merah & Putih, Autentikasi Face ID via Kamera Laptop, Pengaturan Mesin Thermal Printer, dan Auto-Download Struk Digital PDF.**

Created & Maintained with ❤️ by **[@wahyusmktel](https://github.com/wahyusmktel)**

</div>

---

## 📸 Fitur Utama

### 1. 🔐 Autentikasi Ganda Kasir (Modern Login System)
- **Face ID Scanner Real-Time**: Integrasi kamera webcam laptop menggunakan `OpenCV` (multithreading tanpa lag/freeze UI). Dilengkapi HUD laser scan futuristik, corner brackets, dan deteksi wajah otomatis (*Haar Cascade*).
- **Virtual Camera Fallback**: Jika perangkat tidak terhubung ke webcam fisik, otomatis beralih ke simulasi video live.
- **PIN Numpad Kasir 4 Digit**: Digital Touch/Click Numpad (1-9, C, 0, ⌫) dengan fitur *auto-submit*.
- **Kredensial Tradisional**: Dukungan login Username & Password.
- **Multi-Role & Shift Staff**: Kasir Utama, Kasir Reguler, dan Supervisor Toko.

### 2. ⚡ Layar Transaksi Penjualan (POS Dashboard)
- **Katalog Produk Responsif**:
  - Filter kategori cepat (*Makanan & Snack, Minuman Segar, Sembako & Dapur, Perawatan Diri, Kebutuhan Rumah*).
  - Kolom pencarian instan nama produk, SKU, atau input scanner barcode otomatis (`F2`).
  - Kartu produk modern dengan sisa stok real-time, format harga Rupiah (`Rp XX.XXX`), dan tombol 1-klik `+` Tambah ke Keranjang.
- **Keranjang Belanja Dinamis**:
  - Nomor nota transaksi otomatis (`TRX-YYYYMMDD-XXXX`).
  - Pemilih tipe pelanggan (*Umum, Member VIP Diskon 5%, Karyawan Diskon 10%*).
  - Kontrol kuantitas instan `[-] [qty] [+]`, subtotal per item, dan tombol hapus `✕`.
  - Kalkulasi *Subtotal*, *Potongan Diskon Promo*, dan *PPN (11%)* otomatis.
  - Banner **TOTAL AKHIR** beraksen Merah Elegan (`#DC2626`).

### 3. 💳 Modal Pembayaran Multi-Metode (`F12`)
- 💵 **Tunai (Cash)**: Input nominal diterima, tombol pecahan uang kilat (`Uang Pas`, `Rp 20.000`, `Rp 50.000`, `Rp 100.000`, `Rp 200.000`, `Rp 500.000`), dan kalkulasi kembalian *real-time*.
- 📱 **QRIS Dinamis**: Tampilan simulasi QR Code dinamis untuk scan e-wallet (GoPay, OVO, DANA, ShopeePay, BCA).
- 💳 **Kartu Debit / Kredit (EDC)**: Pilihan mesin EDC bank (*BCA, Mandiri, BRI, BNI*) dan nomor *trace ID*.

### 4. 🖨️ Pengaturan Printer Kasir & Struk Digital PDF
- **Modal Pengaturan Printer (`⚙️ Setting Printer`)**:
  - Pilihan printer Windows terpasang secara otomatis.
  - Format kertas thermal kasir **58mm** (kertas kecil) atau **80mm** (kertas standar).
  - Konfigurasi cetak otomatis ke mesin fisik vs auto-save PDF.
  - Folder kustom tujuan struk PDF dengan File Browser Windows.
  - Kustomisasi Nama Toko, Alamat, No. Telepon, dan Catatan Footer Struk.
  - Tombol *"🖨️ Cetak Struk Test (PDF)"* untuk simulasi cepat.
- **Auto-Download Struk PDF (`core/printer.py`)**:
  - Setiap transaksi berhasil, sistem otomatis men-generate file PDF struk thermal beresolusi tinggi ke folder `receipts/` (contoh: `STRUK_TRX-20260829-0101.pdf`).
  - Tombol aksi langsung di layar struk: **`📄 Buka PDF`**, **`📁 Folder Struk`**, dan **`🖨️ Cetak Fisik`**.

---

## 📁 Struktur Direktori Proyek

```text
POS-MarvelMart/
├── README.md                      # Dokumentasi lengkap proyek
├── PROGRESS.md                    # Checkpoint status & tracker tahapan
├── requirements.txt               # Daftar dependency Python
├── app.py                         # Entry point aplikasi utama
├── config.py                      # Sistem desain (Palet warna Merah-Putih, fonts, window)
├── test_smoke.py                  # Script pengujian otomatis terpadu
├── receipts/                      # Folder penyimpanan otomatis struk digital PDF
├── core/
│   ├── auth.py                    # Service autentikasi kasir & profil staff
│   ├── camera.py                  # Engine kamera OpenCV, deteksi wajah & HUD laser scan
│   ├── products.py                # Katalog produk, inventaris stok & pencarian barcode
│   ├── cart.py                    # Engine keranjang belanja, kalkulasi PPN/diskon & struk
│   └── printer.py                 # Service printer thermal & generator struk PDF
└── ui/
    ├── login_window.py            # Window login kasir modern (Split-screen Red & White)
    ├── face_id_scanner.py         # Widget kamera scanner Face ID
    ├── pos_dashboard.py           # Window dashboard kasir transaksi utama
    ├── payment_modal.py           # Modal pembayaran interaktif & struk thermal
    ├── printer_settings_modal.py  # Modal konfigurasi mesin printer & struk
    └── components/
        └── product_card.py        # Komponen kartu produk grid
```

---

## 🚀 Instalasi & Cara Menjalankan

### 1. Clone Repositori
```bash
git clone git@github.com:wahyusmktel/POS-MarvelMart.git
cd POS-MarvelMart
```

### 2. Pasang Dependencies
Pastikan Anda memiliki Python 3.10 atau versi lebih baru:
```bash
pip install -r requirements.txt
```

### 3. Jalankan Aplikasi
```bash
python app.py
```

### 4. Jalankan Pengujian Otomatis
```bash
python test_smoke.py
```

---

## 👥 Akun Demo Kasir untuk Uji Coba

| Nama Kasir | Role / Shift | PIN (4 Digit) | Username | Password |
|:---|:---|:---:|:---:|:---:|
| **Budi Santoso** | Kasir Utama (Shift Pagi) | `1234` | `budi` | `password123` |
| **Siti Rahmawati** | Kasir (Shift Siang) | `2580` | `siti` | `password123` |
| **Ahmad Hidayat** | Supervisor Toko (Full Day) | `9988` | `ahmad` | `admin123` |

*Tips: Pada tab PIN kasir, tersedia tombol **Quick Fill** untuk langsung mengisi PIN dengan 1-klik!*

---

## ⚡ Shortcut Keyboard

| Shortcut | Fungsi |
|:---:|:---|
| **`F2`** | Fokus instan ke kolom Pencarian Produk / Scan Barcode |
| **`F12`** | Buka Modal Pembayaran (Checkout Transaksi) |
| **`Enter`** | Submit PIN / Konfirmasi Pembayaran |
| **`Esc`** | Menutup dialog modal yang sedang aktif |

---

## 📜 Lisensi & Kredit

- **Pembuat & Pengembang**: **[@wahyusmktel](https://github.com/wahyusmktel)**
- **Lisensi**: Proyek ini dilisensikan di bawah [MIT License](LICENSE).
