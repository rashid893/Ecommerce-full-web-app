def wishlist_context(request):
    wishlist_count = 0
    if request.user.is_authenticated:
        try:
            from .models import Wishlist
            wl = Wishlist.objects.filter(user=request.user).first()
            if wl:
                wishlist_count = wl.product_count()
        except Exception:
            pass
    return {'wishlist_count': wishlist_count}
