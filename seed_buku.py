import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from perpustakaan.models import Buku, GradeFisik, Pengguna

pustakawan = Pengguna.objects.filter(peran='Pustakawan').first()

buku_data = [
    {'judul': 'Pemrograman Python Dasar', 'pengarang': 'Budi Raharjo', 'penerbit': 'Informatika', 'isbn': '9786020432010', 'kategori': 'Pemrograman', 'stok_total': 3, 'stok_tersedia': 3, 'grade': 'Baik'},
    {'judul': 'Jaringan Komputer', 'pengarang': 'Andrew Tanenbaum', 'penerbit': 'Andi', 'isbn': '9786020432011', 'kategori': 'Jaringan', 'stok_total': 2, 'stok_tersedia': 2, 'grade': 'Baik'},
    {'judul': 'Basis Data Relasional', 'pengarang': 'Ramez Elmasri', 'penerbit': 'Erlangga', 'isbn': '9786020432012', 'kategori': 'Basis Data', 'stok_total': 2, 'stok_tersedia': 0, 'grade': 'Perbaikan'},
    {'judul': 'Keamanan Siber Modern', 'pengarang': 'William Stallings', 'penerbit': 'Gramedia', 'isbn': '9786020432013', 'kategori': 'Keamanan', 'stok_total': 1, 'stok_tersedia': 0, 'grade': 'Rusak'},
    {'judul': 'Kecerdasan Buatan', 'pengarang': 'Stuart Russell', 'penerbit': 'Informatika', 'isbn': '9786020432014', 'kategori': 'AI', 'stok_total': 4, 'stok_tersedia': 4, 'grade': 'Baik'},
]

for data in buku_data:
    grade = data.pop('grade')
    buku, created = Buku.objects.get_or_create(isbn=data['isbn'], defaults=data)
    if created and pustakawan:
        GradeFisik.objects.create(id_buku=buku, id_pengguna=pustakawan, grade=grade)
    print(f"{'Dibuat' if created else 'Sudah ada'}: {buku.judul} [{grade}]")
