from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Pengguna(models.Model):
    PERAN_CHOICES = [
        ('Mahasiswa', 'Mahasiswa'),
        ('Pustakawan', 'Pustakawan'),
        ('Kepala Pustakawan', 'Kepala Pustakawan'),
    ]
    STATUS_CHOICES = [
        ('Aktif', 'Aktif'),
        ('Nonaktif', 'Nonaktif'),
    ]

    id_pengguna = models.AutoField(primary_key=True)
    nim = models.CharField(max_length=10, unique=True)
    nama_lengkap = models.CharField(max_length=100)
    email = models.EmailField(max_length=150, unique=True)
    password = models.CharField(max_length=128)
    peran = models.CharField(max_length=20, choices=PERAN_CHOICES)
    status_akun = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Aktif')
    dibuat_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'pengguna'
        verbose_name_plural = 'Pengguna'


class Buku(models.Model):
    id_buku = models.AutoField(primary_key=True)
    judul = models.TextField()
    pengarang = models.TextField()
    penerbit = models.CharField(max_length=255, null=True, blank=True)
    isbn = models.CharField(max_length=13, unique=True, null=True, blank=True)
    kategori = models.TextField(null=True, blank=True)
    kode_barcode = models.TextField(null=True, blank=True)
    stok_total = models.IntegerField(default=0)
    stok_tersedia = models.IntegerField(default=0)

    class Meta:
        db_table = 'buku'
        verbose_name_plural = 'Buku'


class GradeFisik(models.Model):
    GRADE_CHOICES = [
        ('Baik', 'Baik'),
        ('Perbaikan', 'Perbaikan'),
        ('Rusak', 'Rusak'),
    ]

    id_kondisi = models.AutoField(primary_key=True)
    id_buku = models.ForeignKey(Buku, on_delete=models.CASCADE, db_column='id_buku')
    id_pengguna = models.ForeignKey(Pengguna, on_delete=models.CASCADE, db_column='id_pengguna')
    grade = models.CharField(max_length=10, choices=GRADE_CHOICES)
    keterangan = models.TextField(null=True, blank=True)
    dicatat_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'grade_fisik'
        verbose_name_plural = 'Grade Fisik'


class Peminjaman(models.Model):
    TIPE_CHOICES = [
        ('Standar', 'Standar'),
        ('Extended', 'Extended'),
    ]
    STATUS_CHOICES = [
        ('Aktif', 'Aktif'),
        ('Selesai', 'Selesai'),
    ]

    id_transaksi = models.AutoField(primary_key=True)
    id_pengguna = models.ForeignKey(Pengguna, on_delete=models.CASCADE, db_column='id_pengguna')
    id_buku = models.ForeignKey(Buku, on_delete=models.CASCADE, db_column='id_buku')
    id_kondisi_awal = models.ForeignKey(GradeFisik, on_delete=models.SET_NULL, null=True, blank=True, db_column='id_kondisi_awal')
    tanggal_pinjam = models.DateTimeField(auto_now_add=True)
    estimasi_kembali = models.DateField()
    tipe_durasi = models.CharField(max_length=10, choices=TIPE_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Aktif')
    surat_komitmen = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'peminjaman'
        verbose_name_plural = 'Peminjaman'


class Pengembalian(models.Model):
    STATUS_CHOICES = [
        ('Tepat Waktu', 'Tepat Waktu'),
        ('Terlambat', 'Terlambat'),
    ]

    id_pengembalian = models.AutoField(primary_key=True)
    id_transaksi = models.OneToOneField(Peminjaman, on_delete=models.CASCADE, db_column='id_transaksi')
    id_kondisi_akhir = models.ForeignKey(GradeFisik, on_delete=models.SET_NULL, null=True, blank=True, db_column='id_kondisi_akhir')
    tanggal_kembali_aktual = models.DateTimeField(auto_now_add=True)
    hari_terlambat = models.IntegerField(default=0)
    status_keterlambatan = models.CharField(max_length=12, choices=STATUS_CHOICES)

    class Meta:
        db_table = 'pengembalian'
        verbose_name_plural = 'Pengembalian'


class RekomendasiBuku(models.Model):
    STATUS_CHOICES = [
        ('Menunggu', 'Menunggu'),
        ('Disetujui', 'Disetujui'),
        ('Ditolak', 'Ditolak'),
    ]

    id_rekomendasi = models.AutoField(primary_key=True)
    id_pengguna = models.ForeignKey(Pengguna, on_delete=models.CASCADE, db_column='id_pengguna')
    judul_usulan = models.CharField(max_length=200)
    pengarang_usulan = models.CharField(max_length=200, null=True, blank=True)
    alasan = models.TextField()
    status_persetujuan = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Menunggu')
    diajukan_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'rekomendasi_buku'
        verbose_name_plural = 'Rekomendasi Buku'


class Sesi(models.Model):
    STATUS_CHOICES = [
        ('Aktif', 'Aktif'),
        ('Berakhir', 'Berakhir'),
    ]

    id_sesi = models.AutoField(primary_key=True)
    id_pengguna = models.ForeignKey(Pengguna, on_delete=models.CASCADE, db_column='id_pengguna')
    login_pada = models.DateTimeField(auto_now_add=True)
    kadaluarsa_pada = models.DateTimeField()
    status_sesi = models.CharField(max_length=8, choices=STATUS_CHOICES, default='Aktif')

    class Meta:
        db_table = 'sesi'
        verbose_name_plural = 'Sesi'



@receiver(post_save, sender=Peminjaman)
def update_stok_peminjaman(sender, instance, created, **kwargs):
    buku = instance.id_buku
    # Hitung ulang stok_tersedia dari data aktual
    dipinjam = Peminjaman.objects.filter(id_buku=buku, status='Aktif').count()
    buku.stok_tersedia = max(0, buku.stok_total - dipinjam)
    buku.save(update_fields=['stok_tersedia'])
