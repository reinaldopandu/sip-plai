# SIP-PLAI
**Sistem Informasi Perpustakaan PLAI**

Platform manajemen perpustakaan berbasis web untuk Politeknik Artificial Intelligence Budi Mulia Dua, dilengkapi katalog real-time, tracking peminjaman, dan manajemen kondisi fisik buku.

---

## Fitur

| Modul | Fitur | Status |
|---|---|---|
| Autentikasi | Login/logout berbasis peran (Mahasiswa, Pustakawan, Kepala Pustakawan) | ✅ |
| Katalog | Tampil koleksi buku dengan badge grade fisik (Baik/Perbaikan/Rusak) | ✅ |
| Katalog | Pencarian judul/penulis + filter grade fisik | ✅ |
| Katalog | Tampil nama peminjam aktif + estimasi tanggal kembali | ✅ |
| Inventaris | Input buku baru (IN) dengan validasi grade fisik wajib | ✅ |
| Inventaris | Edit data buku | ✅ |
| Inventaris | Keluarkan buku (OUT / soft-delete ke arsip) | ✅ |
| Sirkulasi | Proses peminjaman buku | 🔄 Fase 2 |
| Sirkulasi | Proses pengembalian + hitung keterlambatan otomatis | 🔄 Fase 2 |
| Mahasiswa | Riwayat peminjaman pribadi | 🔄 Fase 3 |
| Rekomendasi | Ajukan & approve/tolak rekomendasi buku baru | 🔄 Fase 4 |

---

## Tech Stack

- **Backend:** Python 3.11 + Django 5.2
- **Database:** SQLite (development)
- **Frontend:** Bootstrap 5.3
- **Auth:** Session-based (custom, bukan Django Auth)

---

## Struktur Proyek

```
sip-plai/
├── config/                  # Konfigurasi Django (settings, urls)
│   ├── settings.py
│   ├── urls.py
│   └── .env                 # SECRET_KEY & DEBUG (tidak di-commit)
├── perpustakaan/            # Aplikasi utama
│   ├── models.py            # 7 model: Pengguna, Buku, GradeFisik, Peminjaman, Pengembalian, RekomendasiBuku, Sesi
│   ├── views.py             # Logic view
│   ├── urls.py              # URL routing
│   ├── forms.py             # Form classes
│   ├── admin.py             # Django admin
│   └── migrations/          # Database migrations
├── templates/
│   └── perpustakaan/        # HTML templates (Bootstrap 5)
├── seed_users.py            # Seed 3 akun (Mahasiswa, Pustakawan, Kepala)
├── seed_buku.py             # Seed 5 buku sample dengan grade fisik
├── seed_peminjaman.py       # Seed 1 data peminjaman aktif
├── verify.py                # Script verifikasi query & URL
├── manage.py
└── requirements.txt
```

---

## Cara Menjalankan

### 1. Clone repo
```bash
git clone https://github.com/reinaldopandu/sip-plai.git
cd sip-plai
```

### 2. Buat virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Buat file `.env` di folder `config/`
```
SECRET_KEY=django-insecure-ganti-dengan-key-anda
DEBUG=True
```

### 5. Jalankan migrasi
```bash
python manage.py migrate
```

### 6. Isi data awal (seed)
```bash
python seed_users.py
python seed_buku.py
python seed_peminjaman.py
```

### 7. Jalankan server
```bash
python manage.py runserver
```

Akses di: `http://127.0.0.1:8000`

---

## Akun Default (Seed)

| NIM | Password | Peran |
|---|---|---|
| 2210001001 | password123 | Mahasiswa |
| 2210001002 | password123 | Pustakawan |
| 2210001003 | password123 | Kepala Pustakawan |

---

## Model Database

```
Pengguna ──< Peminjaman >── Buku
                │               │
                │               └──< GradeFisik
                └── Pengembalian
Pengguna ──< RekomendasiBuku
Pengguna ──< Sesi
```

---

## Referensi

- Dokumen SRS SIP-PLAI v1 (IEEE 830) — Kelompok 2, Rekayasa Keamanan Siber, 2026
- Django 5.2 Documentation
