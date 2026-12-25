from django.db import models
from django.conf import settings
from listings.models import Listing



class Message(models.Model):
    listing=models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='messages')
    sender=models.ForeignKey(settings.AUTH_USER_MODEL,related_name='sent_messages')
    receiver=models.ForeignKey(settings.AUTH_USER_MODEL,related_name='received_message')
    text=models.TextField()
    is_read=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)