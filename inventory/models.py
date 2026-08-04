from django.db import models

# Create your models here.
from product.models import Product

class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.product.name
    
    def is_low_stock(self):
        return self.quantity <= self.product.min_stock_level
