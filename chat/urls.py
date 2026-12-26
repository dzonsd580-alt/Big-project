from django.urls import path
from . import views

urlpatterns = [
    path('message-send/<int:pk>/', views.message_send_view, name='message-send'),
    path('inbox/', views.inbox_view, name='inbox'),
    path('message/<int:pk>/', views.message_detail_view, name='message-detail'),
]
