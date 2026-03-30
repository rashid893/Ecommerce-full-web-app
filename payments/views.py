import stripe
import json
import logging
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from orders.models import Order, OrderItem
from .models import Payment
from catalog.models import Product

logger = logging.getLogger(__name__)
def _setup_stripe():
    stripe.api_key = settings.STRIPE_SECRET_KEY


def checkout_payment(request, order_id):
    _setup_stripe()
    order = get_object_or_404(Order, id=order_id)

    # Security: only owner or session can view
    if order.user and order.user != request.user:
        return redirect('core:home')
    if not order.user and request.session.get('pending_order_id') != order.id:
        return redirect('core:home')

    if request.method == 'POST':
        try:
            line_items = []
            for item in order.items.all():
                line_items.append({
                    'price_data': {
                        'currency': 'usd',
                        'unit_amount': int(item.unit_price * 100),
                        'product_data': {
                            'name': item.product_name,
                        },
                    },
                    'quantity': item.quantity,
                })

            # Add shipping
            if order.shipping_amount > 0:
                line_items.append({
                    'price_data': {
                        'currency': 'usd',
                        'unit_amount': int(order.shipping_amount * 100),
                        'product_data': {'name': 'Shipping'},
                    },
                    'quantity': 1,
                })

            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                customer_email=order.billing_email,
                success_url=request.build_absolute_uri(f'/payments/success/{order.order_number}/'),
                cancel_url=request.build_absolute_uri(f'/payments/cancel/{order.order_number}/'),
                metadata={'order_number': order.order_number},
            )

            order.stripe_session_id = session.id
            order.save(update_fields=['stripe_session_id'])

            Payment.objects.get_or_create(
                order=order,
                defaults={
                    'stripe_session_id': session.id,
                    'amount': order.grand_total,
                    'status': 'pending',
                }
            )

            return redirect(session.url, code=303)

        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {e}")
            return render(request, 'payments/payment_error.html', {'error': str(e)})

    return render(request, 'payments/checkout_payment.html', {
        'order': order,
        'stripe_key': settings.STRIPE_PUBLISHABLE_KEY,
    })


def payment_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)

    # Mark as paid if session confirms (webhook will also do this)
    if order.payment_status == 'pending':
        order.payment_status = 'paid'
        order.status = 'processing'
        order.paid_at = timezone.now()
        order.save(update_fields=['payment_status', 'status', 'paid_at'])

        # Reduce stock
        for item in order.items.all():
            if item.product and item.product.track_inventory:
                if item.variant:
                    item.variant.stock_quantity = max(0, item.variant.stock_quantity - item.quantity)
                    item.variant.save(update_fields=['stock_quantity'])
                else:
                    item.product.stock_quantity = max(0, item.product.stock_quantity - item.quantity)
                    item.product.sales_count += item.quantity
                    item.product.save(update_fields=['stock_quantity', 'sales_count'])

        # Update coupon usage
        if order.coupon:
            order.coupon.used_count += 1
            order.coupon.save(update_fields=['used_count'])

        # Clear cart
        from cart.views import get_or_create_cart
        cart = get_or_create_cart(request)
        cart.clear()
        if 'pending_order_id' in request.session:
            del request.session['pending_order_id']

    return render(request, 'payments/payment_success.html', {'order': order})


def payment_cancel(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    order.payment_status = 'failed'
    order.save(update_fields=['payment_status'])
    return render(request, 'payments/payment_cancel.html', {'order': order})


@csrf_exempt
@require_POST
def stripe_webhook(request):
    _setup_stripe()
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.error.SignatureVerificationError) as e:
        logger.error(f"Webhook error: {e}")
        return HttpResponse(status=400)

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        order_number = session.get('metadata', {}).get('order_number')
        if order_number:
            try:
                order = Order.objects.get(order_number=order_number)
                order.payment_status = 'paid'
                order.status = 'processing'
                order.stripe_payment_intent = session.get('payment_intent', '')
                order.paid_at = timezone.now()
                order.save()

                Payment.objects.filter(order=order).update(
                    stripe_payment_intent=session.get('payment_intent', ''),
                    status='succeeded',
                )
            except Order.DoesNotExist:
                logger.error(f"Order {order_number} not found during webhook.")

    elif event['type'] == 'payment_intent.payment_failed':
        intent = event['data']['object']
        Payment.objects.filter(stripe_payment_intent=intent['id']).update(status='failed')

    return HttpResponse(status=200)
