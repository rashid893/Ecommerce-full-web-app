from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from .models import Product, Category, Brand
from .forms import ProductSearchForm


def product_list(request):
    """Main product listing / search page."""
    form = ProductSearchForm(request.GET)
    products = Product.objects.filter(is_active=True, status='active').prefetch_related('images')

    q = request.GET.get('q', '')
    category_slug = request.GET.get('category', '')
    brand_slug = request.GET.get('brand', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    sort = request.GET.get('sort', '')
    in_stock = request.GET.get('in_stock', '')
    on_sale = request.GET.get('on_sale', '')

    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(sku__icontains=q))
    if category_slug:
        cat = Category.objects.filter(slug=category_slug).first()
        if cat:
            subcats = list(cat.subcategories.values_list('id', flat=True))
            products = products.filter(category__in=[cat.id] + subcats)
    if brand_slug:
        products = products.filter(brand__slug=brand_slug)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    if in_stock:
        products = products.filter(stock_quantity__gt=0)
    if on_sale:
        products = products.filter(compare_price__gt=0)

    if sort == 'newest':
        products = products.order_by('-created_at')
    elif sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'best_selling':
        products = products.order_by('-sales_count')
    elif sort == 'top_rated':
        products = products.annotate(avg_rating=Avg('reviews__rating')).order_by('-avg_rating')
    else:
        products = products.order_by('-created_at')

    paginator = Paginator(products, 24)
    page = request.GET.get('page', 1)
    products_page = paginator.get_page(page)

    categories = Category.objects.filter(is_active=True, parent=None)
    brands = Brand.objects.filter(is_active=True)

    return render(request, 'catalog/product_list.html', {
        'products': products_page,
        'form': form,
        'categories': categories,
        'brands': brands,
        'q': q,
        'category_slug': category_slug,
        'total_count': paginator.count,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True, status='active')
    product.view_count += 1
    product.save(update_fields=['view_count'])

    images = product.images.all()
    variants = product.variants.filter(is_active=True).prefetch_related('attributes')
    reviews = product.reviews.filter(is_approved=True).select_related('user').order_by('-created_at')
    related = product.related_products.filter(is_active=True, status='active')[:8]
    if not related:
        related = Product.objects.filter(
            category=product.category, is_active=True, status='active'
        ).exclude(pk=product.pk)[:8]

    return render(request, 'catalog/product_detail.html', {
        'product': product,
        'images': images,
        'variants': variants,
        'reviews': reviews,
        'related_products': related,
        'stripe_key': __import__('django.conf', fromlist=['settings']).settings.STRIPE_PUBLISHABLE_KEY,
    })


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_active=True, status='active').prefetch_related('images')

    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'best_selling':
        products = products.order_by('-sales_count')
    else:
        products = products.order_by('-created_at')

    paginator = Paginator(products, 24)
    page = request.GET.get('page', 1)
    products_page = paginator.get_page(page)
    subcategories = category.subcategories.filter(is_active=True)

    return render(request, 'catalog/category.html', {
        'category': category,
        'products': products_page,
        'subcategories': subcategories,
        'sort': sort,
    })


def search_view(request):
    """Quick search redirect to product list."""
    q = request.GET.get('q', '')
    return product_list(request)
