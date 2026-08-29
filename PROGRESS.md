# 📊 POS Kasir Modern (Red & White Theme + Face ID) - Progress Tracker

Dokumentasi checkpoint progres pengembangan aplikasi desktop POS Kasir berbasis Python.

---

## 🎯 Ringkasan Proyek
- **Target OS**: Windows Desktop (Modern UI Windows 11 style)
- **Tema Warna**: Merah & Putih (*Crimson Red, Soft White, Slate Dark*)
- **Fitur Utama yang Telah Tersedia**:
  - **Halaman Login Kasir**: Multi-Authentication (Face ID Kamera Scan Wajah, PIN Kasir 4 Digit, dan Username/Password).
  - **Dashboard Kasir Penjualan (POS)**:
    - Header kasir terintegrasi (Jam live, Profil Kasir, Status Toko & Terminal).
    - Katalog produk responsif dengan filter kategori dan pencarian nama/SKU/barcode instan.
    - Keranjang belanja dinamis dengan penyesuai kuantitas `[-] [qty] [+]`, subtotal, diskon member/karyawan, dan kalkulasi PPN 11%.
    - Modal pembayaran multi-metode (**Tunai / Cash** dengan tombol pecahan kilat & hitung kembalian otomatis, **QRIS Dinamis**, dan **Kartu EDC**).
    - Modal preview & cetak Struk Kasir Thermal realistis (58mm/80mm format).
    - Alur navigasi lengkap: Login -> Dashboard POS -> Selesai Shift / Logout -> Kembali ke Login.

---

## 🛠️ Stack & Dependencies
- `Python 3.10+`
- `customtkinter`: Modern UI Windows Framework
- `Pillow`: Image rendering & asset management
- `opencv-python (cv2)`: Laptop Camera streaming & Face Detection (Haar Cascade / DNN)
- `numpy`: Image buffer manipulation

---

## 📌 Checklist Tahapan Pengembangan

### [x] Tahap 1: Setup Lingkungan & Dependencies
- [x] Instalasi `customtkinter`, `Pillow`, dan pengecekan `opencv-python`.
- [x] Konfigurasi environment Windows.

### [x] Tahap 2: Arsitektur & Desain Sistem (Tema Merah-Putih)
- [x] Buat file konfigurasi tema `config.py` (Palet warna, Fonts, Geometri window).
- [x] Buat sistem data mock kasir & autentikasi `core/auth.py`.

### [x] Tahap 3: Modul Kamera & Deteksi Face ID
- [x] Buat controller kamera laptop `core/camera.py` (Multithreaded, no UI freeze).
- [x] Implementasi Haar Cascade Face Detection & visual HUD scanner futuristik (garis merah scan, target box, status deteksi).
- [x] Fallback simulator kamera otomatis jika perangkat tidak memiliki webcam fisik.

### [x] Tahap 4: Desain UI Login Kasir Modern
- [x] Buat `ui/face_id_scanner.py` (Widget kamera live feed + HUD overlay + status pill + role selector).
- [x] Buat `ui/login_window.py` (Split-Screen Modern Windows 11 Card Layout).
- [x] Panel Kiri: Branding POS Kasir Merah-Putih, Jam Live, Status Terminal.
- [x] Panel Kanan:
  - Tab 1: Live Face ID Camera Scanner & Verifikasi Otomatis.
  - Tab 2: Form Login PIN (Numpad Digital) & Kredensial Akun.
- [x] Toast notification / status feedback banner (Sukses/Gagal).
- [x] Modal popup profil kasir saat login berhasil.

### [x] Tahap 5: Layar Kasir Utama / Dashboard Transaksi POS
- [x] Buat modul katalog produk & inventaris `core/products.py` (Kategori: Makanan, Minuman, Sembako, Perawatan, Rumah).
- [x] Buat engine keranjang belanja `core/cart.py` (Kalkulasi subtotal, diskon, PPN 11%, generator struk thermal).
- [x] Buat komponen kartu produk modern `ui/components/product_card.py`.
- [x] Buat modal pembayaran interaktif & struk thermal `ui/payment_modal.py` (Cash, QRIS, EDC).
- [x] Buat window dashboard kasir utama `ui/pos_dashboard.py` (Header, Katalog Grid, Filter Pills, Barcode Search, Live Cart).
- [x] Hubungkan alur login -> dashboard transaksi -> logout.

### [x] Tahap 6: Entry Point & Pengujian
- [x] Entry point `app.py`.
- [x] Pengujian otomatis komprehensif `test_smoke.py`.

---

## 🚀 Cara Menjalankan Aplikasi
```bash
python app.py
```

### Akun Demo untuk Pengujian:
1. **Budi Santoso (Kasir Utama)**
   - PIN: `1234`
   - Username/Password: `budi` / `password123`
2. **Siti Rahmawati (Kasir)**
   - PIN: `2580`
   - Username/Password: `siti` / `password123`
3. **Ahmad Hidayat (Supervisor)**
   - PIN: `9988`
   - Username/Password: `ahmad` / `admin123`

---

## 🔜 Rencana Tahap Selanjutnya (Opsional / Masa Depan)
- [ ] Modul Laporan Penjualan Harian & Tutup Buku Shift Kasir (*Z-Report*)
- [ ] Manajemen Tambah/Edit Produk & Manajemen Stok Masuk (Restock)
- [ ] Ekspor Laporan ke Excel / PDF
