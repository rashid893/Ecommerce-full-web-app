from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Cart, CartItem, Coupon
from catalog.models import Product, ProductVariant


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def cart_detail(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'variant').prefetch_related('product__images')
    return render(request, 'cart/cart.html', {
        'cart': cart,
        'items': items,
    })


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    variant_id = request.POST.get('variant_id')
    quantity = int(request.POST.get('quantity', 1))
    variant = None

    if variant_id:
        variant = get_object_or_404(ProductVariant, id=variant_id, product=product)

    cart = get_or_create_cart(request)

    # Check stock
    stock = variant.stock_quantity if variant else product.stock_quantity
    if product.track_inventory and stock < quantity:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Not enough stock available.'})
        messages.error(request, 'Not enough stock available.')
        return redirect('catalog:product_detail', slug=product.slug)

    item, created = CartItem.objects.get_or_create(
        cart=cart, product=product, variant=variant,
        defaults={'quantity': quantity}
    )
    if not created:
        item.quantity += quantity
        item.save()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart!',
            'cart_count': cart.get_item_count(),
        })
    messages.success(request, f'{product.name} added to cart!')
    return redirect('cart:cart_detail')


@require_POST
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart=get_or_create_cart(request))
    quantity = int(request.POST.get('quantity', 1))
    if quantity > 0:
        item.quantity = quantity
        item.save()
    else:
        item.delete()
    return redirect('cart:cart_detail')


@require_POST
def remove_from_cart(request, item_id):
    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart:cart_detail')


@require_POST
def apply_coupon(request):
    code = request.POST.get('coupon_code', '').strip().upper()
    cart = get_or_create_cart(request)
    try:
        coupon = Coupon.objects.get(code=code)
        valid, msg = coupon.is_valid(cart.get_subtotal())
        if valid:
            cart.coupon = coupon
            cart.save()
            messages.success(request, f'Coupon "{code}" applied! You saved ${coupon.calculate_discount(cart.get_subtotal()):.2f}')
        else:
            messages.error(request, msg)
    except Coupon.DoesNotExist:
        messages.error(request, 'Invalid coupon code.')
    return redirect('cart:cart_detail')


@require_POST
def remove_coupon(request):
    cart = get_or_create_cart(request)
    cart.coupon = None
    cart.save()
    messages.success(request, 'Coupon removed.')
    return redirect('cart:cart_detail')
