# 📊 POS Kasir Modern (Red & White Theme + Face ID) - Progress Tracker

Dokumentasi checkpoint progres pengembangan aplikasi desktop POS Kasir berbasis Python.

---

## 🎯 Ringkasan Proyek
- **Target OS**: Windows Desktop (Modern UI Windows 11 style)
- **Tema Warna**: Merah & Putih (*Crimson Red, Soft White, Slate Dark*)
- **Author / Credit**: **[@wahyusmktel](https://github.com/wahyusmktel)**
- **GitHub Repository**: [`git@github.com:wahyusmktel/POS-MarvelMart.git`](https://github.com/wahyusmktel/POS-MarvelMart)
- **Release Aktif**: `v0.1.0-alpha` (Tag Alpha telah di-push ke GitHub)

---

## 📌 Checklist Tahapan Pengembangan

### [x] Tahap 1: Setup Lingkungan & Dependencies
- [x] Instalasi `customtkinter`, `Pillow`, `reportlab`, dan `opencv-python`.
- [x] Konfigurasi environment Windows & `requirements.txt`.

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
- [x] Buat modal pembayaran interaktif `ui/payment_modal.py` (Cash, QRIS, EDC).
- [x] Buat window dashboard kasir utama `ui/pos_dashboard.py` (Header, Katalog Grid, Filter Pills, Barcode Search, Live Cart).
- [x] Hubungkan alur login -> dashboard transaksi -> logout.

### [x] Tahap 6: Pengaturan Printer & Struk Digital PDF
- [x] Buat `core/printer.py` untuk manajemen printer thermal, format 58mm/80mm, dan auto-generate PDF struk.
- [x] Buat `ui/printer_settings_modal.py` untuk konfigurasi mesin printer, folder tujuan PDF, dan info toko.
- [x] Integrasi auto-save PDF struk setelah transaksi berhasil + tombol buka PDF & folder struk.

### [x] Tahap 7: Dokumentasi, Rilis Alpha & Git Sync
- [x] Buat dokumentasi komprehensif `README.md` dengan kredit pengembang **@wahyusmktel**.
- [x] Buat tag rilis Alpha `v0.1.0-alpha` dan push ke remote repository GitHub.
