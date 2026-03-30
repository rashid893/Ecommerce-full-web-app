"""
Cart models: Cart, CartItem (session-based for guests, DB-based for logged-in users)
"""
from django.db import models
from django.conf import settings
from catalog.models import Product, ProductVariant
import uuid


class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = [
        ('fixed', 'Fixed Amount'),
        ('percentage', 'Percentage'),
    ]
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES, default='percentage')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_uses = models.PositiveIntegerField(null=True, blank=True)
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.code

    def is_valid(self, cart_total=0):
        from django.utils import timezone
        now = timezone.now()
        if not self.is_active:
            return False, "This coupon is not active."
        if self.start_date and now < self.start_date:
            return False, "This coupon is not yet valid."
        if self.end_date and now > self.end_date:
            return False, "This coupon has expired."
        if self.max_uses and self.used_count >= self.max_uses:
            return False, "This coupon has reached its usage limit."
        if cart_total < self.minimum_order_amount:
            return False, f"Minimum order amount is ${self.minimum_order_amount}."
        return True, "Valid"

    def calculate_discount(self, subtotal):
        if self.discount_type == 'percentage':
            return min(subtotal * self.discount_value / 100, subtotal)
        else:
            return min(self.discount_value, subtotal)


class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 null=True, blank=True, related_name='cart')
    session_key = models.CharField(max_length=40, blank=True)
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart ({self.user or self.session_key})"

    def get_subtotal(self):
        return sum(item.get_total_price() for item in self.items.all())

    def get_discount(self):
        if self.coupon:
            return self.coupon.calculate_discount(self.get_subtotal())
        return 0

    def get_shipping(self):
        subtotal = self.get_subtotal()
        if subtotal >= 100:
            return 0
        return 9.99

    def get_tax(self):
        return round(self.get_subtotal() * 0.08, 2)  # 8% tax placeholder

    def get_total(self):
        return self.get_subtotal() - self.get_discount() + self.get_shipping() + self.get_tax()

    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())

    def clear(self):
        self.items.all().delete()
        self.coupon = None
        self.save()


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['cart', 'product', 'variant']

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"

    def get_unit_price(self):
        if self.variant and self.variant.price:
            return self.variant.price
        return self.product.price

    def get_total_price(self):
        return self.get_unit_price() * self.quantity
