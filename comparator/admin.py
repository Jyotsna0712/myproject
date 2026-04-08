from django.contrib import admin
from .models import PriceEntry, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "last_searched_at", "created_at")
    search_fields = ("name",)


@admin.register(PriceEntry)
class PriceEntryAdmin(admin.ModelAdmin):
    list_display = ("product", "website", "price", "discount_percentage", "timestamp")
    list_filter = ("website", "timestamp")
    search_fields = ("product__name", "product_name")
