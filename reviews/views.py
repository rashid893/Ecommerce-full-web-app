from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from catalog.models import Product
from .models import Review
from .forms import ReviewForm


@login_required
def add_review(request, product_slug):
    product = get_object_or_404(Product, slug=product_slug, is_active=True)
    existing = Review.objects.filter(product=product, user=request.user).first()
    if existing:
        messages.warning(request, 'You have already reviewed this product.')
        return redirect('catalog:product_detail', slug=product_slug)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Review submitted! Thank you.')
        else:
            messages.error(request, 'Please correct the form errors.')
    return redirect('catalog:product_detail', slug=product_slug)


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    product_slug = review.product.slug
    review.delete()
    messages.success(request, 'Review deleted.')
    return redirect('catalog:product_detail', slug=product_slug)
