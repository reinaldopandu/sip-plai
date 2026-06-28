from django.urls import path
from django.shortcuts import redirect
from . import views

urlpatterns = [
    path('', lambda request: redirect('login')),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard-mahasiswa/', views.dashboard_mahasiswa, name='dashboard_mahasiswa'),
    path('dashboard-pustakawan/', views.dashboard_pustakawan, name='dashboard_pustakawan'),
    path('dashboard-kepala/', views.dashboard_kepala, name='dashboard_kepala'),
    path('katalog/', views.katalog, name='katalog'),
    path('katalog/<int:id_buku>/', views.detail_buku, name='detail_buku'),
    # Inventaris
    path('kelola-buku/', views.kelola_buku, name='kelola_buku'),
    path('kelola-buku/tambah/', views.input_buku, name='input_buku'),
    path('kelola-buku/<int:id_buku>/edit/', views.edit_buku, name='edit_buku'),
    path('kelola-buku/<int:id_buku>/keluarkan/', views.keluarkan_buku, name='keluarkan_buku'),
]
