from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.hashers import check_password
from django.contrib import messages
from .forms import LoginForm, BukuForm
from .models import Pengguna, Buku, GradeFisik, Peminjaman

DASHBOARD_MAP = {
    'Mahasiswa': 'dashboard_mahasiswa',
    'Pustakawan': 'dashboard_pustakawan',
    'Kepala Pustakawan': 'dashboard_kepala',
}


def login_required_custom(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('id_pengguna'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


def login_view(request):
    if request.session.get('id_pengguna'):
        peran = request.session.get('peran', '')
        return redirect(DASHBOARD_MAP.get(peran, 'login'))

    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        nim = form.cleaned_data['nim']
        password = form.cleaned_data['password']
        try:
            pengguna = Pengguna.objects.get(nim=nim, status_akun='Aktif')
        except Pengguna.DoesNotExist:
            messages.error(request, 'NIM atau password salah.')
            return render(request, 'perpustakaan/login.html', {'form': form})

        if not check_password(password, pengguna.password):
            messages.error(request, 'NIM atau password salah.')
            return render(request, 'perpustakaan/login.html', {'form': form})

        request.session['id_pengguna'] = pengguna.id_pengguna
        request.session['nama'] = pengguna.nama_lengkap
        request.session['peran'] = pengguna.peran
        return redirect(DASHBOARD_MAP.get(pengguna.peran, 'login'))

    return render(request, 'perpustakaan/login.html', {'form': form})


def logout_view(request):
    request.session.flush()
    return redirect('login')


@login_required_custom
def dashboard_mahasiswa(request):
    if request.session.get('peran') != 'Mahasiswa':
        return redirect('login')
    return render(request, 'perpustakaan/dashboard_mahasiswa.html')


@login_required_custom
def dashboard_pustakawan(request):
    if request.session.get('peran') != 'Pustakawan':
        return redirect('login')
    return render(request, 'perpustakaan/dashboard_pustakawan.html')


@login_required_custom
def dashboard_kepala(request):
    if request.session.get('peran') != 'Kepala Pustakawan':
        return redirect('login')
    return render(request, 'perpustakaan/dashboard_kepala.html')



@login_required_custom
def katalog(request):
    q = request.GET.get('q', '').strip()
    grade_filter = request.GET.get('grade', '').strip()

    buku_list = Buku.objects.all()

    if q:
        buku_list = buku_list.filter(
            Q(judul__icontains=q) | Q(pengarang__icontains=q)
        )

    # Annotasi grade terbaru dan peminjaman aktif per buku
    hasil = []
    for buku in buku_list:
        grade_terbaru = (
            GradeFisik.objects.filter(id_buku=buku)
            .order_by('-dicatat_pada')
            .first()
        )
        grade_val = grade_terbaru.grade if grade_terbaru else None

        # Filter grade (FR-05)
        if grade_filter and grade_val != grade_filter:
            continue

        peminjaman_aktif = Peminjaman.objects.filter(
            id_buku=buku, status='Aktif'
        ).select_related('id_pengguna').first()

        hasil.append({
            'buku': buku,
            'grade': grade_val,
            'peminjaman_aktif': peminjaman_aktif,
        })

    context = {
        'hasil': hasil,
        'q': q,
        'grade_filter': grade_filter,
        'grade_choices': ['Baik', 'Perbaikan', 'Rusak'],
    }
    return render(request, 'perpustakaan/katalog.html', context)


@login_required_custom
def detail_buku(request, id_buku):
    buku = get_object_or_404(Buku, pk=id_buku)

    grade_terbaru = (
        GradeFisik.objects.filter(id_buku=buku)
        .order_by('-dicatat_pada')
        .first()
    )

    peminjaman_aktif = (
        Peminjaman.objects.filter(id_buku=buku, status='Aktif')
        .select_related('id_pengguna')
        .first()
    )

    context = {
        'buku': buku,
        'grade': grade_terbaru,
        'peminjaman_aktif': peminjaman_aktif,
    }
    return render(request, 'perpustakaan/detail_buku.html', context)


# ── Helper: hanya Pustakawan yang boleh akses ─────────────────────────────────
def pustakawan_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.session.get('peran') not in ('Pustakawan', 'Kepala Pustakawan'):
            messages.error(request, 'Akses ditolak.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


# ── FR-12: Daftar & kelola buku ───────────────────────────────────────────────
@login_required_custom
@pustakawan_required
def kelola_buku(request):
    buku_list = Buku.objects.all().order_by('judul')
    hasil = []
    for buku in buku_list:
        grade = GradeFisik.objects.filter(id_buku=buku).order_by('-dicatat_pada').first()
        hasil.append({'buku': buku, 'grade': grade})
    return render(request, 'perpustakaan/kelola_buku.html', {'hasil': hasil})


# ── FR-13 + FR-11: Input buku baru (IN) ──────────────────────────────────────
@login_required_custom
@pustakawan_required
def input_buku(request):
    form = BukuForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        # Cek duplikat ISBN
        isbn = form.cleaned_data.get('isbn')
        if isbn and Buku.objects.filter(isbn=isbn).exists():
            form.add_error('isbn', 'ISBN sudah terdaftar di database.')
            return render(request, 'perpustakaan/form_buku.html', {'form': form, 'judul_halaman': 'Input Buku Baru (IN)'})

        buku = form.save(commit=False)
        buku.stok_tersedia = buku.stok_total
        buku.save()

        # Catat grade fisik wajib (FR-11)
        pengguna = Pengguna.objects.get(pk=request.session['id_pengguna'])
        GradeFisik.objects.create(
            id_buku=buku,
            id_pengguna=pengguna,
            grade=form.cleaned_data['grade_fisik'],
        )

        messages.success(request, f'Buku "{buku.judul}" berhasil ditambahkan.')
        return redirect('kelola_buku')

    return render(request, 'perpustakaan/form_buku.html', {'form': form, 'judul_halaman': 'Input Buku Baru (IN)'})


# ── FR-12: Edit buku ──────────────────────────────────────────────────────────
@login_required_custom
@pustakawan_required
def edit_buku(request, id_buku):
    buku = get_object_or_404(Buku, pk=id_buku)
    grade_terbaru = GradeFisik.objects.filter(id_buku=buku).order_by('-dicatat_pada').first()

    initial = {'grade_fisik': grade_terbaru.grade if grade_terbaru else ''}
    form = BukuForm(request.POST or None, instance=buku, initial=initial)

    if request.method == 'POST' and form.is_valid():
        buku = form.save(commit=False)
        # Jaga stok_tersedia tidak melebihi stok_total baru
        buku.stok_tersedia = min(buku.stok_tersedia, buku.stok_total)
        buku.save()

        # Catat grade baru jika berubah
        grade_baru = form.cleaned_data['grade_fisik']
        if not grade_terbaru or grade_terbaru.grade != grade_baru:
            pengguna = Pengguna.objects.get(pk=request.session['id_pengguna'])
            GradeFisik.objects.create(id_buku=buku, id_pengguna=pengguna, grade=grade_baru)

        messages.success(request, f'Data buku "{buku.judul}" berhasil diperbarui.')
        return redirect('kelola_buku')

    return render(request, 'perpustakaan/form_buku.html', {
        'form': form,
        'judul_halaman': 'Edit Buku',
        'buku': buku,
    })


# ── FR-14: Keluarkan buku (OUT / soft-delete) ─────────────────────────────────
@login_required_custom
@pustakawan_required
def keluarkan_buku(request, id_buku):
    buku = get_object_or_404(Buku, pk=id_buku)

    # Verifikasi tidak sedang dipinjam
    if Peminjaman.objects.filter(id_buku=buku, status='Aktif').exists():
        messages.error(request, f'Buku "{buku.judul}" masih sedang dipinjam. Selesaikan pengembalian terlebih dahulu.')
        return redirect('kelola_buku')

    ALASAN_CHOICES = ['Rusak Total', 'Hilang', 'Lainnya']

    if request.method == 'POST':
        alasan = request.POST.get('alasan', '').strip()
        catatan = request.POST.get('catatan', '').strip()

        if alasan not in ALASAN_CHOICES:
            messages.error(request, 'Alasan pengeluaran wajib dipilih.')
            return render(request, 'perpustakaan/keluarkan_buku.html', {'buku': buku, 'alasan_choices': ALASAN_CHOICES})

        if len(catatan) < 10:
            messages.error(request, 'Catatan minimal 10 karakter.')
            return render(request, 'perpustakaan/keluarkan_buku.html', {'buku': buku, 'alasan_choices': ALASAN_CHOICES})

        # Catat grade Rusak sebagai dokumentasi akhir
        pengguna = Pengguna.objects.get(pk=request.session['id_pengguna'])
        GradeFisik.objects.create(
            id_buku=buku,
            id_pengguna=pengguna,
            grade='Rusak',
            keterangan=f'[OUT] {alasan}: {catatan}',
        )

        # Soft-delete: tandai dengan kode_barcode prefix 'ARSIP-'
        buku.stok_total = 0
        buku.stok_tersedia = 0
        buku.kode_barcode = f'ARSIP-{buku.id_buku}-{alasan}'
        buku.save()

        messages.success(request, f'Buku "{buku.judul}" berhasil dikeluarkan dari katalog.')
        return redirect('kelola_buku')

    grade_terbaru = GradeFisik.objects.filter(id_buku=buku).order_by('-dicatat_pada').first()
    return render(request, 'perpustakaan/keluarkan_buku.html', {
        'buku': buku,
        'grade': grade_terbaru,
        'alasan_choices': ALASAN_CHOICES,
    })
