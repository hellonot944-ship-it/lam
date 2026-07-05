from django.urls import path
from . import views

urlpatterns = [
    path("categories/", views.category_list, name="category-list"),
    path("products/", views.product_list, name="product-list"),
    path("products/<slug:slug>/", views.product_detail, name="product-detail"),
    path("coupons/validate/", views.coupon_validate, name="coupon-validate"),
    path("contact/", views.contact_submit, name="contact-submit"),
    path("wishlist/", views.wishlist_collection, name="wishlist-collection"),
    path("wishlist/<int:product_id>/", views.wishlist_remove, name="wishlist-remove"),
]
