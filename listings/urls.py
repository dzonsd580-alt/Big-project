from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('listing/<int:pk>/', views.listing_detail_view, name='listing-detail'),
    path('listing-create/', views.listing_create_view, name='listing-create'),
    path('listing-update/<int:pk>/', views.listing_update_view, name='listing-update'),
    path('listing-delete/<int:pk>/', views.listing_delete_view, name='listing-delete'),
    path('listing-sold/<int:pk>/', views.listing_sold_view, name='listing-sold'),
    path('my-listings/', views.my_listings_view, name='my-listings'),
]
