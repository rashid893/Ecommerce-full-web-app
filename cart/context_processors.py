def cart_context(request):
    from .models import Cart
    cart = None
    cart_count = 0
    try:
        if request.user.is_authenticated:
            cart = Cart.objects.filter(user=request.user).first()
        elif request.session.session_key:
            cart = Cart.objects.filter(session_key=request.session.session_key, user=None).first()
        if cart:
            cart_count = cart.get_item_count()
    except Exception:
        pass
    return {'cart': cart, 'cart_count': cart_count}
