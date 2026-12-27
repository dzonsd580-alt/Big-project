from django.db import models
from django.contrib.auth.models import AbstractUser

CITY_CHOICES=[
    ('tashkent', 'Tashkent'),
    ('samarkand', 'Samarkand'),
    ('bukhara', 'Bukhara'),
    ('andijan', 'Andijan'),
    ('namangan', 'Namangan'),
    ('fergana', 'Fergana'),
    ('other', 'Other'),
    ]

class User(AbstractUser):
    avatar=models.ImageField(upload_to='avatars/', null=True, blank=True)
    email=models.EmailField(unique=True)
    phone=models.CharField(max_length=15, blank=True)
    city=models.CharField(max_length=20, choices=CITY_CHOICES, blank=True)
    bio=models.TextField(blank=True)

    def unread_count(self):
        return self.received_messages.filter(is_read=False).count()

    def __str__(self):
        return f'{self.email} {self.city}'


class Emailcode(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    code=models.CharField(max_length=6)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user} {self.code}'


class Review(models.Model):
    seller=models.ForeignKey(User,on_delete=models.CASCADE, related_name='reviews_received')
    author=models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_written')
    rating=models.PositiveSmallIntegerField(choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    text=models.TextField()
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.seller} {self.author}'