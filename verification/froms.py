from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import Review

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



class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'city', 'avatar', 'bio']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': '+998901234567'}),
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell about yourself...'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            if not phone.startswith('+998') or len(phone) != 13:
                raise forms.ValidationError('Phone must start with +992 and be 13 characters long.')
        return phone

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write your review about this seller'}),
        }

    def clean_text(self):
        text = self.cleaned_data.get('text', '').strip()
        if len(text) < 10:
            raise forms.ValidationError('Review text must be at least 10 characters long.')
        return text
   