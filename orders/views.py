from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import CheckoutForm
from .models import Order, OrderItem
from cart.views import get_or_create_cart


def checkout_view(request):
    cart = get_or_create_cart(request)
    if not cart.items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    initial = {}
    if request.user.is_authenticated:
        initial['billing_full_name'] = request.user.get_full_name()
        initial['billing_email'] = request.user.email
        initial['billing_phone'] = request.user.phone

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            same = d.get('same_as_billing')

            order = Order(
                user=request.user if request.user.is_authenticated else None,
                email=d['billing_email'],
                billing_full_name=d['billing_full_name'],
                billing_email=d['billing_email'],
                billing_phone=d['billing_phone'],
                billing_address_line1=d['billing_address_line1'],
                billing_address_line2=d.get('billing_address_line2', ''),
                billing_city=d['billing_city'],
                billing_state=d['billing_state'],
                billing_postal_code=d['billing_postal_code'],
                billing_country=d['billing_country'],
                shipping_full_name=d['billing_full_name'] if same else d['shipping_full_name'],
                shipping_phone=d['billing_phone'] if same else d['shipping_phone'],
                shipping_address_line1=d['billing_address_line1'] if same else d['shipping_address_line1'],
                shipping_address_line2=d.get('billing_address_line2', '') if same else d.get('shipping_address_line2', ''),
                shipping_city=d['billing_city'] if same else d['shipping_city'],
                shipping_state=d['billing_state'] if same else d['shipping_state'],
                shipping_postal_code=d['billing_postal_code'] if same else d['shipping_postal_code'],
                shipping_country=d['billing_country'] if same else d['shipping_country'],
                subtotal=cart.get_subtotal(),
                discount_amount=cart.get_discount(),
                shipping_amount=cart.get_shipping(),
                tax_amount=cart.get_tax(),
                grand_total=cart.get_total(),
                coupon=cart.coupon,
                coupon_code=cart.coupon.code if cart.coupon else '',
                notes=d.get('notes', ''),
            )
            order.save()

            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    variant=item.variant,
                    product_name=item.product.name,
                    variant_name=str(item.variant) if item.variant else '',
                    sku=item.variant.sku if item.variant else item.product.sku,
                    unit_price=item.get_unit_price(),
                    quantity=item.quantity,
                )

            # Store order in session for payment
            request.session['pending_order_id'] = order.id
            return redirect('payments:checkout_payment', order_id=order.id)
    else:
        form = CheckoutForm(initial=initial)

    return render(request, 'orders/checkout.html', {
        'form': form,
        'cart': cart,
        'items': cart.items.select_related('product').prefetch_related('product__images'),
    })


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


def order_confirmation(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/order_confirmation.html', {'order': order})
