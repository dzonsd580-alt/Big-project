from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register , name='register'),
    path('verify_code/<int:pk>/', views.send_mail, name='verify-code'),
    path('resend_code/<int:pk>/', views.resend_code, name='resend_code'),
    path('login/', views.login_, name='login'),
    path('logout/',views.logout_, name='logout'),   
    path('reset-password/', views.reset_password, name='passwors-reset'),
    path('confirm_passwors/<int:pk>/', views.password_confirm , name='password-reset-confirm'), 
    path('profile/', views.profile_view, name='profile'),
    path('profile-edit/', views.profile_edit_view, name='profile-edit'),
    path('seller/<int:pk>/', views.seller_detail_view, name='seller-detail'),
    path('review-create/<int:pk>/', views.review_create_view, name='review-create'),
    path('review-delete/<int:pk>/', views.review_delete_view, name='review-delete'),

]
