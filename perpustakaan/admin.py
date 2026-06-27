from django.contrib import admin
from .models import Buku, Pengguna, GradeFisik, Peminjaman, Pengembalian, RekomendasiBuku, Sesi

admin.site.register(Buku)
admin.site.register(Pengguna)
admin.site.register(GradeFisik)
admin.site.register(Peminjaman)
admin.site.register(Pengembalian)
admin.site.register(RekomendasiBuku)
admin.site.register(Sesi)