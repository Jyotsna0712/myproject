from django.db import models
from django.utils import timezone


class Product(models.Model):
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_searched_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class PriceEntry(models.Model):
    WEBSITE_CHOICES = (
        ("Amazon", "Amazon"),
        ("Flipkart", "Flipkart"),
        ("Other", "Other"),
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="price_entries",
    )
    website = models.CharField(max_length=50, choices=WEBSITE_CHOICES)
    product_name = models.CharField(max_length=500)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    discount_percentage = models.PositiveIntegerField(null=True, blank=True)
    product_link = models.URLField(max_length=1000)
    offers = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.website} - {self.product_name} ({self.price})"
