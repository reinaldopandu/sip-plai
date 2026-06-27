from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard-mahasiswa/', views.dashboard_mahasiswa, name='dashboard_mahasiswa'),
    path('dashboard-pustakawan/', views.dashboard_pustakawan, name='dashboard_pustakawan'),
    path('dashboard-kepala/', views.dashboard_kepala, name='dashboard_kepala'),
    path('katalog/', views.katalog, name='katalog'),
    path('katalog/<int:id_buku>/', views.detail_buku, name='detail_buku'),
]
