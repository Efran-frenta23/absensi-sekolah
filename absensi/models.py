from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class Absensi(models.Model):
    STATUS_KEHADIRAN_CHOICES = [
        ('hadir', 'Hadir'),
        ('terlambat', 'Terlambat'),
        ('izin', 'Izin'),
    ]

    JENIS_IZIN_CHOICES = [
        ('sakit', 'Sakit'),
        ('keluar_sekolah', 'Keluar Sekolah'),
        ('ada_acara', 'Ada Acara'),
    ]

    STATUS_PERSETUJUAN_CHOICES = [
        ('menunggu', 'Menunggu'),
        ('disetujui', 'Disetujui'),
        ('ditolak', 'Ditolak'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='absensi')
    tanggal = models.DateField(auto_now_add=True)
    waktu = models.TimeField(auto_now_add=True)
    status_kehadiran = models.CharField(max_length=20, choices=STATUS_KEHADIRAN_CHOICES)
    jenis_izin = models.CharField(max_length=20, choices=JENIS_IZIN_CHOICES, null=True, blank=True)
    alasan = models.TextField(null=True, blank=True)
    bukti = models.ImageField(upload_to='absensi/', null=True, blank=True)
    status_persetujuan = models.CharField(
        max_length=20,
        choices=STATUS_PERSETUJUAN_CHOICES,
        default='menunggu',
    )

    class Meta:
        verbose_name = 'Absensi'
        verbose_name_plural = 'Absensi'
        unique_together = ('user', 'tanggal')
        ordering = ['-tanggal', '-waktu']

    def __str__(self):
        return f'{self.user.username} - {self.tanggal} - {self.get_status_kehadiran_display()}'

    def clean(self):
        if self.status_kehadiran == 'terlambat':
            if not self.alasan:
                raise ValidationError({'alasan': 'Alasan wajib diisi untuk keterlambatan.'})
        elif self.status_kehadiran == 'izin':
            errors = {}
            if not self.jenis_izin:
                errors['jenis_izin'] = 'Jenis izin wajib dipilih.'
            if not self.alasan:
                errors['alasan'] = 'Alasan wajib diisi untuk izin.'
            if not self.bukti:
                errors['bukti'] = 'Bukti wajib diupload untuk izin.'
            if errors:
                raise ValidationError(errors)
