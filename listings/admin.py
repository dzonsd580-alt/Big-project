from django.contrib import admin
from .models import Category, Listing, Favorite

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'category', 'owner', 'city', 'condition', 'is_sold', 'views', 'created_at')
    list_filter = ('category', 'city', 'is_sold')  
    search_fields = ('title',) 

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'listings', 'created_at')
    search_fields = ('user__username', 'listing__title')
