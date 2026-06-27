import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db.models import Q
from perpustakaan.models import Buku, GradeFisik, Pengguna, Peminjaman

errors = []

# 1. Data buku & grade ada
buku_count = Buku.objects.count()
grade_count = GradeFisik.objects.count()
if buku_count == 0:
    errors.append('GAGAL: Tidak ada data buku')
else:
    print(f'[OK] Data buku: {buku_count} buku, {grade_count} grade fisik')

# 2. Query katalog (logika sama dengan view)
hasil = []
for buku in Buku.objects.all():
    grade = GradeFisik.objects.filter(id_buku=buku).order_by('-dicatat_pada').first()
    peminjaman = Peminjaman.objects.filter(id_buku=buku, status='Aktif').select_related('id_pengguna').first()
    hasil.append({'buku': buku, 'grade': grade, 'peminjaman': peminjaman})

print(f'[OK] Query katalog: {len(hasil)} buku')
for h in hasil:
    grade_val = h['grade'].grade if h['grade'] else 'Belum dicatat'
    print(f'     [{grade_val}] {h["buku"].judul}')

# 3. Pencarian judul
cari = Buku.objects.filter(Q(judul__icontains='python') | Q(pengarang__icontains='python'))
print(f'[OK] Pencarian "python": {cari.count()} hasil')

# 4. Filter grade 'Baik'
baik = [h for h in hasil if h['grade'] and h['grade'].grade == 'Baik']
print(f'[OK] Filter grade Baik: {len(baik)} buku')

# 5. Detail buku pertama
buku1 = Buku.objects.first()
grade1 = GradeFisik.objects.filter(id_buku=buku1).order_by('-dicatat_pada').first()
print(f'[OK] Detail buku: "{buku1.judul}" | grade={grade1.grade if grade1 else None}')

# 6. URL patterns terdaftar
from django.urls import reverse
urls_to_check = [
    ('login', []),
    ('logout', []),
    ('katalog', []),
    ('dashboard_mahasiswa', []),
    ('dashboard_pustakawan', []),
    ('dashboard_kepala', []),
    ('detail_buku', [buku1.id_buku]),
]
for name, args in urls_to_check:
    try:
        url = reverse(name, args=args)
        print(f'[OK] URL "{name}": {url}')
    except Exception as e:
        errors.append(f'GAGAL URL "{name}": {e}')

# 7. Template bisa di-load
from django.template.loader import get_template
templates = [
    'perpustakaan/base.html',
    'perpustakaan/login.html',
    'perpustakaan/katalog.html',
    'perpustakaan/detail_buku.html',
    'perpustakaan/dashboard_mahasiswa.html',
    'perpustakaan/dashboard_pustakawan.html',
    'perpustakaan/dashboard_kepala.html',
]
for t in templates:
    try:
        get_template(t)
        print(f'[OK] Template: {t}')
    except Exception as e:
        errors.append(f'GAGAL template "{t}": {e}')

# Ringkasan
print()
if errors:
    print('=== ADA ERROR ===')
    for e in errors:
        print(' ', e)
else:
    print('=== SEMUA PENGECEKAN LULUS ===')
