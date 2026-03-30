from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from orders.models import Order
from catalog.models import Product
from accounts.models import User


@login_required
def dashboard_home(request):
    user = request.user
    recent_orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
    from wishlist.models import Wishlist
    wishlist_count = 0
    try:
        wl = Wishlist.objects.get(user=user)
        wishlist_count = wl.product_count()
    except Exception:
        pass
    total_orders = Order.objects.filter(user=user).count()
    total_spent = Order.objects.filter(user=user, payment_status='paid').aggregate(
        total=Sum('grand_total'))['total'] or 0

    return render(request, 'dashboard/home.html', {
        'recent_orders': recent_orders,
        'wishlist_count': wishlist_count,
        'total_orders': total_orders,
        'total_spent': total_spent,
    })


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden()

    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)

    total_products = Product.objects.filter(is_active=True).count()
    total_orders = Order.objects.count()
    total_sales = Order.objects.filter(payment_status='paid').aggregate(
        total=Sum('grand_total'))['total'] or 0
    pending_orders = Order.objects.filter(status='pending').count()
    low_stock = Product.objects.filter(
        track_inventory=True, stock_quantity__lte=5, stock_quantity__gt=0).count()
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    recent_customers = User.objects.filter(is_staff=False).order_by('-date_joined')[:10]
    top_products = Product.objects.filter(is_active=True).order_by('-sales_count')[:5]
    monthly_sales = Order.objects.filter(
        payment_status='paid', created_at__gte=thirty_days_ago
    ).aggregate(total=Sum('grand_total'))['total'] or 0

    return render(request, 'dashboard/admin.html', {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_sales': total_sales,
        'pending_orders': pending_orders,
        'low_stock': low_stock,
        'recent_orders': recent_orders,
        'recent_customers': recent_customers,
        'top_products': top_products,
        'monthly_sales': monthly_sales,
    })
