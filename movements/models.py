from django.db import models

# Create your models here.

from django.contrib.auth.models import User
from product.models import Product


class Movement(models.Model):
    MOVEMENT_TYPES = (
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    movement_type = models.CharField(max_length=3, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()
    
    #17/12/25
    party_name = models.CharField(max_length=100, null=True, blank=True)   # Supplier / Customer
    invoice_number = models.CharField(max_length=50, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    #17/12/25
    
    note = models.TextField(blank=True, null=True)

    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requested_movements')
    status = models.CharField(max_length=20, default="PENDING")  # PENDING / APPROVED / REJECTED

    approved_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='approved_movements')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.product.name} - {self.movement_type} - {self.status}"

