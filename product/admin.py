from django.contrib import admin

# Register your models here.
from .models import Product

# admin.site.register(Product)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'price', 'min_stock_level')
    list_editable = ('min_stock_level',)