from catalog.models import Category


def site_context(request):
    categories = Category.objects.filter(is_active=True, parent=None).prefetch_related('subcategories')[:10]
    return {
        'site_name': 'LuxeShop',
        'nav_categories': categories,
    }
