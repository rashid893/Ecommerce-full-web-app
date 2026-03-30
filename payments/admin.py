from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order', 'amount', 'status', 'stripe_session_id', 'created_at']
    list_filter = ['status']
    readonly_fields = ['created_at', 'updated_at']
