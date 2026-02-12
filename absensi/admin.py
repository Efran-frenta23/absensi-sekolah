from django.contrib import admin
from .models import Absensi


@admin.register(Absensi)
class AbsensiAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'tanggal', 'waktu', 'status_kehadiran', 'status_persetujuan']
    list_filter = ['status_kehadiran', 'status_persetujuan', 'tanggal']
    search_fields = ['user__username', 'user__first_name']
