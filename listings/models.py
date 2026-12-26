from django.db import models
from django.conf import settings




class Category(models.Model):
    name=models.CharField(max_length=100, unique=True)

    def __str__(self):
        return f'{self.name}'


CITY_CHOICE=[
    ('tashkent', 'Tashkent'),
        ('samarkand', 'Samarkand'),
        ('bukhara', 'Bukhara'),
        ('andijan', 'Andijan'),
        ('namangan', 'Namangan'),
        ('fergana', 'Fergana'),
        ('other', 'Other'),
]

class Listing(models.Model):
    title=models.CharField(max_length=200)
    description=models.TextField()
    price=models.PositiveIntegerField()
    category=models.ForeignKey(Category, on_delete=models.CASCADE, related_name='listings')
    owner=models.ForeignKey(settings.AUTH_USER_MODEL, related_name='listings', on_delete=models.CASCADE)
    city=models.CharField(max_length=20,choices=CITY_CHOICE)
    condition=models.CharField(max_length=10,choices=[('new','New'), ('used','Used')])
    photo=models.ImageField(upload_to='listings/', blank=True)
    is_sold=models.BooleanField(default=False)
    views=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)



    def __str__(self):
        return f'{self.title} {self.owner} {self.city}'


class Favorite(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    listing=models.ForeignKey(Listing, related_name='favorited_by', on_delete=models.CASCADE)
    created_at=	models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user} {self.listing} {self.created_at}'