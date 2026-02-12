from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def guru_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login_guru')
        if not request.user.is_staff:
            messages.error(request, 'Anda tidak memiliki akses ke halaman guru!')
            return redirect('dashboard_murid')
        return view_func(request, *args, **kwargs)
    return wrapper


def murid_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login_murid')
        if request.user.is_staff:
            messages.error(request, 'Silakan gunakan halaman guru!')
            return redirect('dashboard_guru')
        return view_func(request, *args, **kwargs)
    return wrapper
