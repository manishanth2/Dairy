from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator


# Simple product/order model. Consider splitting Product vs Order for larger apps.
class DairyOrder(models.Model):
    name = models.CharField(max_length=100)
    product = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    image = models.ImageField(upload_to='product_images/', null=True, blank=True)
    # Use DecimalField for currency to avoid floating point issues
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.name} - {self.product}"



class User(models.Model):
    name = models.CharField(max_length=75)
    email = models.EmailField(unique=True)
    # Allow storage of hashed passwords (length for Django's default hashes)
    password = models.CharField(max_length=128)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    # Use DecimalField for money and provide a default to avoid migration prompts
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=50, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} by {self.user.name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(DairyOrder, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.quantity} x {self.product.product} for Order {self.order.id}"