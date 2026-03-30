from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import BlogPost, BlogCategory, BlogTag


def post_list(request):
    posts = BlogPost.objects.filter(is_published=True).select_related('author', 'category')
    q = request.GET.get('q', '')
    category_slug = request.GET.get('category', '')
    if q:
        posts = posts.filter(title__icontains=q)
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
    paginator = Paginator(posts, 9)
    page = paginator.get_page(request.GET.get('page', 1))
    categories = BlogCategory.objects.all()
    recent_posts = BlogPost.objects.filter(is_published=True)[:5]
    return render(request, 'blog/post_list.html', {
        'posts': page, 'categories': categories,
        'recent_posts': recent_posts, 'q': q,
    })


def post_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    post.view_count += 1
    post.save(update_fields=['view_count'])
    related = BlogPost.objects.filter(is_published=True, category=post.category).exclude(pk=post.pk)[:3]
    return render(request, 'blog/post_detail.html', {'post': post, 'related_posts': related})
