from django import forms
from .models import Buku, GradeFisik


class LoginForm(forms.Form):
    nim = forms.CharField(max_length=10, label='NIM')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')


class BukuForm(forms.ModelForm):
    GRADE_CHOICES = [('', '---------')] + list(GradeFisik.GRADE_CHOICES)
    grade_fisik = forms.ChoiceField(choices=GRADE_CHOICES, label='Grade Fisik')

    class Meta:
        model = Buku
        fields = ['judul', 'pengarang', 'penerbit', 'isbn', 'kategori', 'kode_barcode', 'stok_total']

    def clean_grade_fisik(self):
        grade = self.cleaned_data.get('grade_fisik')
        if not grade:
            raise forms.ValidationError('Grade fisik wajib dipilih.')
        return grade
