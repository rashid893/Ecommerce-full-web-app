from django.shortcuts import render, redirect
from django.contrib import messages
from catalog.models import Product, Category, Brand
from .forms import NewsletterForm, ContactForm
from .models import FAQ


def home(request):
    featured = Product.objects.filter(is_active=True, status='active', is_featured=True).prefetch_related('images')[:8]
    new_arrivals = Product.objects.filter(is_active=True, status='active', is_new_arrival=True).prefetch_related('images')[:8]
    best_sellers = Product.objects.filter(is_active=True, status='active', is_best_seller=True).prefetch_related('images')[:8]
    categories = Category.objects.filter(is_active=True, parent=None)[:8]
    on_sale = Product.objects.filter(is_active=True, status='active', compare_price__gt=0).prefetch_related('images')[:8]
    if not featured:
        featured = Product.objects.filter(is_active=True, status='active').prefetch_related('images')[:8]
    if not new_arrivals:
        new_arrivals = Product.objects.filter(is_active=True, status='active').prefetch_related('images').order_by('-created_at')[:8]
    if not best_sellers:
        best_sellers = Product.objects.filter(is_active=True, status='active').prefetch_related('images').order_by('-sales_count')[:8]
    return render(request, 'core/home.html', {
        'featured_products': featured,
        'new_arrivals': new_arrivals,
        'best_sellers': best_sellers,
        'categories': categories,
        'on_sale': on_sale,
    })


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! We'll get back to you soon.")
            return redirect('core:contact')
    else:
        form = ContactForm()
    return render(request, 'core/contact.html', {'form': form})


def faq(request):
    faqs = FAQ.objects.filter(is_active=True)
    return render(request, 'core/faq.html', {'faqs': faqs})


def newsletter_subscribe(request):
    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "You've been subscribed to our newsletter!")
        else:
            if 'email' in form.errors and 'already exists' in str(form.errors['email']).lower():
                messages.info(request, "You're already subscribed!")
            else:
                messages.error(request, "Please enter a valid email.")
    return redirect(request.META.get('HTTP_REFERER', 'core:home'))


def privacy_policy(request):
    return render(request, 'core/privacy_policy.html')


def terms(request):
    return render(request, 'core/terms.html')


def shipping_policy(request):
    return render(request, 'core/shipping_policy.html')


def returns_policy(request):
    return render(request, 'core/returns_policy.html')


def error_404(request, exception):
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    return render(request, 'errors/500.html', status=500)
