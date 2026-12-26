from django.db import models
from django.conf import settings
from listings.models import Listing



class Message(models.Model):
    listing=models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='messages')
    sender=models.ForeignKey(settings.AUTH_USER_MODEL,related_name='sent_messages', on_delete=models.CASCADE)
    receiver=models.ForeignKey(settings.AUTH_USER_MODEL,related_name='received_messages',on_delete=models.CASCADE)
    text=models.TextField()
    is_read=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'From {self.sender.username} to {self.receiver.username} ({self.listing.title})'