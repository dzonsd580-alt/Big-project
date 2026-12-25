from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password


User=get_user_model()

class Registration(forms.ModelForm):
    password=forms.CharField(widget=forms.PasswordInput, label='Password')
    confirm_password=forms.CharField(widget=forms.PasswordInput, label='Confirms password')

    class Meta:
        model=User
        fields=['username', 'email']

    def clean(self):
        email=self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is buisy try another')
        return email

    def clean_code(self):
        cleaned_data=super().clean()
        password=self.cleaned_data.get('password')
        confirm_password=self.cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                raise forms.ValidationError('Passwords does not match')
            validate_password(password)

            return cleaned_data
        