from rest_framework import serializers

from .models import PriceEntry, Product


class PriceEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceEntry
        fields = (
            "id",
            "website",
            "product_name",
            "price",
            "original_price",
            "discount_percentage",
            "product_link",
            "offers",
            "timestamp",
        )


class ProductSerializer(serializers.ModelSerializer):
    price_entries = PriceEntrySerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ("id", "name", "slug", "created_at", "last_searched_at", "price_entries")
