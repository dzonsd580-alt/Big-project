from django import forms
from .models import Listing

class Listingform(forms.ModelForm):
    class Meta:
        model=Listing
        fields = ['title', 'description', 'price', 'category', 'city', 'condition', 'photo']
        labels = {
            'title': 'Title',
            'description': 'Description',
            'price': 'Price (in so\'m)',
            'category': 'Category',
            'city': 'City',
            'condition': 'Condition',
            'photo': 'Photo',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. iPhone 14 Pro 256GB'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your item in detail...'}),
            'price': forms.NumberInput(attrs={'placeholder': '0'}),
        }

        def clean_title(self):
            title=self.cleaned_data.get('title','').strip()
            if len(title)<5:
                raise forms.ValidationError('Title must be at least 5 characters long.')
            return title


        def clean_price(self):
            price=self.cleaned_data.get('price','')
            if price<0 and price is not None:
                raise forms.ValidationError('Price must be grater then 0')
            return price

        def clean_description(self):
            description=self.cleaned_data.get('description','').strip()
            if len(description)<20:
                raise forms.ValidationError('Description must be at least 20 characters long.')
            return description
        