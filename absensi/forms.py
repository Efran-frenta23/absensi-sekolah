from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Absensi

TW = 'w-full px-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none'


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': TW, 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': TW, 'placeholder': 'Password'})
    )


class AbsensiHadirForm(forms.ModelForm):
    class Meta:
        model = Absensi
        fields = ['alasan']
        widgets = {
            'alasan': forms.Textarea(attrs={
                'class': TW,
                'placeholder': 'Alasan keterlambatan (wajib jika terlambat)',
                'rows': 3,
            }),
        }


class AbsensiIzinForm(forms.ModelForm):
    class Meta:
        model = Absensi
        fields = ['jenis_izin', 'alasan', 'bukti']
        widgets = {
            'jenis_izin': forms.Select(attrs={'class': TW}),
            'alasan': forms.Textarea(attrs={
                'class': TW,
                'placeholder': 'Jelaskan alasan izin Anda',
                'rows': 3,
            }),
            'bukti': forms.FileInput(attrs={
                'class': TW,
                'accept': 'image/*',
            }),
        }

    def clean_bukti(self):
        bukti = self.cleaned_data.get('bukti')
        if bukti:
            if bukti.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Ukuran file maksimal 5MB.')
        return bukti
