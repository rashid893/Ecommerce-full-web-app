from django.contrib import admin
from .models import Category, Brand, Tag, Product, ProductImage, AttributeName, AttributeValue, ProductVariant


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'is_active', 'order']
    list_filter = ['is_active', 'parent']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'sku', 'category', 'price', 'stock_quantity', 'is_active', 'is_featured', 'created_at']
    list_filter = ['is_active', 'is_featured', 'is_best_seller', 'is_new_arrival', 'category', 'brand']
    search_fields = ['name', 'sku', 'description']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ProductVariantInline]
    list_editable = ['is_active', 'is_featured', 'price']
    readonly_fields = ['view_count', 'sales_count', 'created_at', 'updated_at']
    filter_horizontal = ['tags', 'related_products']
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'slug', 'sku', 'category', 'brand', 'tags')}),
        ('Description', {'fields': ('short_description', 'description', 'specifications')}),
        ('Pricing', {'fields': ('price', 'compare_price', 'cost_price')}),
        ('Inventory', {'fields': ('stock_quantity', 'low_stock_threshold', 'track_inventory')}),
        ('Status & Flags', {'fields': ('status', 'is_active', 'is_featured', 'is_best_seller', 'is_new_arrival', 'is_digital')}),
        ('SEO', {'fields': ('meta_title', 'meta_description')}),
        ('Stats', {'fields': ('view_count', 'sales_count', 'created_at', 'updated_at')}),
        ('Related', {'fields': ('related_products',)}),
    )


@admin.register(AttributeName)
class AttributeNameAdmin(admin.ModelAdmin):
    pass


@admin.register(AttributeValue)
class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ['attribute', 'value', 'color_hex']
    list_filter = ['attribute']
