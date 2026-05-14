from django.db import models

class Website(models.Model):
    name = models.CharField(max_length=255)
    base_url = models.URLField()
    is_active = models.BooleanField(default=True)

class Product(models.Model):
    website = models.ForeignKey(Website, on_delete=models.CASCADE, related_name='products')
    title = models.CharField(max_length=500)
    sku = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_status = models.BooleanField(default=True)
    last_scraped_at = models.DateTimeField()

    class Meta:
        ordering = ['-last_scraped_at']

class PriceHistory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='price_history')
    old_price = models.DecimalField(max_digits=10, decimal_places=2)
    new_price = models.DecimalField(max_digits=10, decimal_places=2)
    changed_at = models.DateTimeField()