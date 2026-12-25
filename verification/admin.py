from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Emailcode, Review

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'phone', 'city', 'is_active', 'is_staff')
    list_filter = ('city', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'phone')
    
   
    fieldsets = UserAdmin.fieldsets + (
        ('Extra', {'fields': ('phone', 'city', 'avatar', 'bio')}),
    )

@admin.register(Emailcode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'created_at')
    search_fields = ('user__username', 'user__email', 'code')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('seller', 'author', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('seller__username', 'author__username', 'text')
