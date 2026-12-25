from django.urls import path
from . import views

urlpatterns = [
    path('', views.register , name='register'),
    path('verify_code/<int:pk>/', views.send_mail, name='verify-code'),
    path('resend_code/<int:pk>/', views.resend_code, name='resend_code'),
    path('login/', views.login_, name='login'),
    path('logout/',views.logout_, name='logout'),   
    path('reset-password/', views.reset_password, name='passwors-reset'),
    path('confirm_passwors/<int:pk>/', views.password_confirm , name='password-reset-confirm'),
]
