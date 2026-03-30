from django.contrib import admin
from .models import BlogPost, BlogCategory, BlogTag

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'is_published', 'created_at']
    prepopulated_fields = {'slug': ('title',)}
    list_filter = ['is_published', 'category']
    filter_horizontal = ['tags']

admin.site.register(BlogCategory)
admin.site.register(BlogTag)
