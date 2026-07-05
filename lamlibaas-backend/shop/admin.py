from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductSize, Coupon, Wishlist, ContactMessage


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "parent")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "gender", "price", "compare_at_price", "stock_quantity", "is_active", "is_featured", "image_preview")
    list_filter = ("category", "gender", "is_active", "is_featured")
    search_fields = ("name", "sku")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductSizeInline]
    fieldsets = (
        (None, {"fields": ("name", "slug", "category", "gender", "age_min", "age_max", "description")}),
        ("Pricing & stock", {"fields": ("price", "compare_at_price", "sku", "stock_quantity", "is_active", "is_featured")}),
        ("Photos", {
            "fields": ("primary_image", "secondary_image", "primary_image_url", "secondary_image_url"),
            "description": "Upload real photos here — that's the recommended path. The "
                           "two URL fields below are only a fallback for quickly seeding "
                           "a product before you have real photography ready.",
        }),
        ("Ratings (read-only display fields)", {"fields": ("rating_avg", "rating_count")}),
    )

    def image_preview(self, obj):
        if obj.primary_image:
            return format_html('<img src="{}" style="height:40px;border-radius:6px;">', obj.primary_image.url)
        if obj.primary_image_url:
            return format_html('<img src="{}" style="height:40px;border-radius:6px;">', obj.primary_image_url)
        return "—"
    image_preview.short_description = "Preview"


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_type", "discount_value", "min_subtotal", "is_active", "expires_at")


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "created_at")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "created_at", "is_read")
    readonly_fields = ("name", "email", "message", "created_at")
