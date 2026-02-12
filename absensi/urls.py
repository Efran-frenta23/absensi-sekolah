from django.urls import path

from . import views

urlpatterns = [
    path('', views.home_view, name='home'),

    # Auth
    path('login-guru/', views.login_guru_view, name='login_guru'),
    path('login-murid/', views.login_murid_view, name='login_murid'),
    path('logout/', views.logout_view, name='logout'),

    # Guru
    path('guru/dashboard/', views.dashboard_guru_view, name='dashboard_guru'),
    path('guru/approval/', views.approval_list_view, name='approval_list'),
    path('guru/approval/<int:pk>/', views.approval_detail_view, name='approval_detail'),

    # Murid
    path('murid/dashboard/', views.dashboard_murid_view, name='dashboard_murid'),
    path('murid/absensi/', views.absensi_create_view, name='absensi_create'),
    path('murid/riwayat/', views.riwayat_absensi_view, name='riwayat_absensi'),
]
