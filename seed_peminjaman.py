import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from datetime import date, timedelta
from perpustakaan.models import Pengguna, Buku, GradeFisik, Peminjaman

mahasiswa = Pengguna.objects.get(nim='2210001001')
buku = Buku.objects.get(judul__icontains='Python')
grade_awal = GradeFisik.objects.filter(id_buku=buku).order_by('-dicatat_pada').first()

pinjam, created = Peminjaman.objects.get_or_create(
    id_pengguna=mahasiswa,
    id_buku=buku,
    status='Aktif',
    defaults={
        'id_kondisi_awal': grade_awal,
        'estimasi_kembali': date.today() + timedelta(days=7),
        'tipe_durasi': 'Standar',
    }
)

# Kurangi stok tersedia
if created:
    buku.stok_tersedia = max(0, buku.stok_tersedia - 1)
    buku.save()
    print(f'Dibuat: {mahasiswa.nama_lengkap} meminjam "{buku.judul}"')
    print(f'Estimasi kembali: {pinjam.estimasi_kembali}')
else:
    print('Data peminjaman sudah ada.')
