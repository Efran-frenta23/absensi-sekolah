from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .decorators import guru_required, murid_required
from .forms import AbsensiHadirForm, AbsensiIzinForm, LoginForm
from .models import Absensi


# ==================== AUTH ====================

def login_guru_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('dashboard_guru')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:
                login(request, user)
                messages.success(request, f'Selamat datang, {user.get_full_name() or user.username}!')
                return redirect('dashboard_guru')
            else:
                messages.error(request, 'Anda bukan guru! Silakan login sebagai murid.')
        else:
            messages.error(request, 'Username atau password salah!')
    else:
        form = LoginForm()
    return render(request, 'absensi/login_guru.html', {'form': form})


def login_murid_view(request):
    if request.user.is_authenticated and not request.user.is_staff:
        return redirect('dashboard_murid')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_staff:
                login(request, user)
                messages.success(request, f'Selamat datang, {user.get_full_name() or user.username}!')
                return redirect('dashboard_murid')
            else:
                messages.error(request, 'Anda adalah guru! Silakan login di halaman guru.')
        else:
            messages.error(request, 'Username atau password salah!')
    else:
        form = LoginForm()
    return render(request, 'absensi/login_murid.html', {'form': form})


def logout_view(request):
    is_guru = request.user.is_staff if request.user.is_authenticated else False
    logout(request)
    messages.success(request, 'Anda telah logout.')
    return redirect('login_guru' if is_guru else 'login_murid')


# ==================== DASHBOARD ====================

@guru_required
def dashboard_guru_view(request):
    today = timezone.localdate()
    total_murid = User.objects.filter(is_staff=False).count()
    absensi_hari_ini = Absensi.objects.filter(tanggal=today)

    hadir = absensi_hari_ini.filter(status_kehadiran='hadir').count()
    terlambat = absensi_hari_ini.filter(status_kehadiran='terlambat').count()
    izin = absensi_hari_ini.filter(status_kehadiran='izin').count()
    izin_menunggu = Absensi.objects.filter(status_kehadiran='izin', status_persetujuan='menunggu').count()
    belum_absen = total_murid - absensi_hari_ini.count()

    recent = absensi_hari_ini.select_related('user').order_by('-waktu')[:10]

    return render(request, 'absensi/dashboard_guru.html', {
        'total_murid': total_murid,
        'hadir': hadir,
        'terlambat': terlambat,
        'izin': izin,
        'izin_menunggu': izin_menunggu,
        'belum_absen': belum_absen,
        'recent': recent,
        'today': today,
    })


@murid_required
def dashboard_murid_view(request):
    today = timezone.localdate()
    absensi_hari_ini = Absensi.objects.filter(user=request.user, tanggal=today).first()

    bulan_ini = today.replace(day=1)
    stats = Absensi.objects.filter(user=request.user, tanggal__gte=bulan_ini)
    total_hadir = stats.filter(status_kehadiran='hadir').count()
    total_terlambat = stats.filter(status_kehadiran='terlambat').count()
    total_izin = stats.filter(status_kehadiran='izin').count()

    return render(request, 'absensi/dashboard_murid.html', {
        'absensi_hari_ini': absensi_hari_ini,
        'total_hadir': total_hadir,
        'total_terlambat': total_terlambat,
        'total_izin': total_izin,
        'today': today,
    })


# ==================== ABSENSI MURID ====================

@murid_required
def absensi_create_view(request):
    today = timezone.localdate()

    existing = Absensi.objects.filter(user=request.user, tanggal=today).first()
    if existing:
        messages.warning(request, 'Anda sudah melakukan absensi hari ini.')
        return redirect('dashboard_murid')

    now_local = timezone.localtime(timezone.now())
    batas_waktu = now_local.replace(hour=7, minute=0, second=0, microsecond=0)
    is_terlambat = now_local >= batas_waktu

    form_hadir = AbsensiHadirForm()
    form_izin = AbsensiIzinForm()

    if request.method == 'POST':
        tipe = request.POST.get('tipe_absensi', 'hadir')

        if tipe == 'izin':
            form_izin = AbsensiIzinForm(request.POST, request.FILES)
            if form_izin.is_valid():
                try:
                    absensi = form_izin.save(commit=False)
                    absensi.user = request.user
                    absensi.status_kehadiran = 'izin'
                    absensi.status_persetujuan = 'menunggu'
                    absensi.save()
                    messages.success(request, 'Izin berhasil diajukan! Menunggu persetujuan guru.')
                    return redirect('dashboard_murid')
                except IntegrityError:
                    messages.error(request, 'Anda sudah melakukan absensi hari ini.')
                    return redirect('dashboard_murid')
        else:
            form_hadir = AbsensiHadirForm(request.POST)
            if form_hadir.is_valid():
                if is_terlambat and not form_hadir.cleaned_data.get('alasan'):
                    messages.error(request, 'Alasan wajib diisi karena Anda terlambat!')
                else:
                    try:
                        absensi = form_hadir.save(commit=False)
                        absensi.user = request.user
                        absensi.status_kehadiran = 'terlambat' if is_terlambat else 'hadir'
                        absensi.status_persetujuan = 'disetujui'
                        absensi.save()
                        status_text = 'Terlambat' if is_terlambat else 'Hadir'
                        messages.success(request, f'Absensi berhasil! Status: {status_text}.')
                        return redirect('dashboard_murid')
                    except IntegrityError:
                        messages.error(request, 'Anda sudah melakukan absensi hari ini.')
                        return redirect('dashboard_murid')

    return render(request, 'absensi/absensi_form.html', {
        'form_hadir': form_hadir,
        'form_izin': form_izin,
        'is_terlambat': is_terlambat,
        'waktu_sekarang': now_local,
        'today': today,
    })


@murid_required
def riwayat_absensi_view(request):
    absensi_list = Absensi.objects.filter(user=request.user).order_by('-tanggal')
    return render(request, 'absensi/riwayat.html', {'absensi_list': absensi_list})


# ==================== APPROVAL GURU ====================

@guru_required
def approval_list_view(request):
    status_filter = request.GET.get('status', 'menunggu')
    absensi_list = Absensi.objects.filter(status_kehadiran='izin').select_related('user').order_by('-tanggal', '-waktu')
    if status_filter:
        absensi_list = absensi_list.filter(status_persetujuan=status_filter)
    return render(request, 'absensi/approval_list.html', {
        'absensi_list': absensi_list,
        'status_filter': status_filter,
    })


@guru_required
def approval_detail_view(request, pk):
    absensi = get_object_or_404(Absensi, pk=pk, status_kehadiran='izin')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ('disetujui', 'ditolak'):
            absensi.status_persetujuan = action
            absensi.save()
            nama = absensi.user.get_full_name() or absensi.user.username
            messages.success(request, f'Izin {nama} telah {action}.')
            return redirect('approval_list')

    return render(request, 'absensi/approval_detail.html', {'absensi': absensi})


# ==================== HOME ====================

def home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_guru' if request.user.is_staff else 'dashboard_murid')
    return redirect('login_murid')
