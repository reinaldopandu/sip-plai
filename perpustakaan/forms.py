from django import forms


class LoginForm(forms.Form):
    nim = forms.CharField(max_length=10, label='NIM')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')
