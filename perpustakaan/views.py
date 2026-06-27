from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.hashers import check_password
from django.contrib import messages
from .forms import LoginForm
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
