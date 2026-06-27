import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.hashers import make_password
from perpustakaan.models import Pengguna

users = [
    {'nim': '2210001001', 'nama_lengkap': 'Budi Mahasiswa',  'email': 'budi@sip.ac.id',  'peran': 'Mahasiswa'},
    {'nim': '2210001002', 'nama_lengkap': 'Sari Pustakawan', 'email': 'sari@sip.ac.id',  'peran': 'Pustakawan'},
    {'nim': '2210001003', 'nama_lengkap': 'Ahmad Kepala',    'email': 'ahmad@sip.ac.id', 'peran': 'Kepala Pustakawan'},
]

for u in users:
    obj, created = Pengguna.objects.get_or_create(
        nim=u['nim'],
        defaults={**u, 'password': make_password('password123')}
    )
    print(f"{'Dibuat' if created else 'Sudah ada'}: {u['nim']} ({u['peran']})")
