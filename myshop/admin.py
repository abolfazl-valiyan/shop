from django.contrib import admin
from .models import *
# Register your models here.
class ImageInLine(admin.TabularInline):
    model = Image
    extra = 0
class FeatureInLine(admin.TabularInline):
    model = ProductFeature
    extra = 0

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug','image']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'inventory', 'new_price','created','updated']
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ['created','updated']
    inlines = [ImageInLine, FeatureInLine]

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'surname', 'email', 'subject', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'surname', 'email', 'subject', 'message')
    ordering = ('-created_at',)