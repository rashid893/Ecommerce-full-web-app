from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from catalog.models import Product
from .models import Wishlist


def get_or_create_wishlist(user):
    wishlist, _ = Wishlist.objects.get_or_create(user=user)
    return wishlist


@login_required
def wishlist_view(request):
    wishlist = get_or_create_wishlist(request.user)
    products = wishlist.products.filter(is_active=True).prefetch_related('images')
    return render(request, 'wishlist/wishlist.html', {'wishlist': wishlist, 'products': products})


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist = get_or_create_wishlist(request.user)
    in_wishlist = product in wishlist.products.all()
    if in_wishlist:
        wishlist.products.remove(product)
        added = False
        msg = f'{product.name} removed from wishlist.'
    else:
        wishlist.products.add(product)
        added = True
        msg = f'{product.name} added to wishlist!'

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'added': added, 'message': msg})
    messages.success(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'wishlist:wishlist'))


@login_required
def move_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist = get_or_create_wishlist(request.user)
    wishlist.products.remove(product)

    from cart.views import get_or_create_cart
    from cart.models import CartItem
    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product, variant=None,
                                                    defaults={'quantity': 1})
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f'{product.name} moved to cart!')
    return redirect('wishlist:wishlist')
