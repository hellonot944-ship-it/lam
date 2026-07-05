from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from shop.models import Category, Product, Coupon


class ProductAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.cat = Category.objects.create(name="Stitched")
        self.product = Product.objects.create(
            name="Test Frock", category=self.cat, gender="girls",
            age_min=2, age_max=8, price=Decimal("1000.00"),
            primary_image_url="https://example.com/a.jpg",
        )

    def test_product_list_returns_active_products(self):
        res = self.client.get("/api/v1/products/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["count"], 1)

    def test_inactive_products_are_hidden(self):
        self.product.is_active = False
        self.product.save()
        res = self.client.get("/api/v1/products/")
        self.assertEqual(res.json()["count"], 0)

    def test_product_detail_by_slug(self):
        res = self.client.get(f"/api/v1/products/{self.product.slug}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["name"], "Test Frock")

    def test_category_list(self):
        res = self.client.get("/api/v1/categories/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()), 1)


class CouponAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Coupon.objects.create(code="SAVE10", discount_type="percent", discount_value=10, min_subtotal=1000)

    def test_valid_coupon_returns_discount(self):
        res = self.client.post("/api/v1/coupons/validate/", {"code": "SAVE10", "order_subtotal": 2000}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["discount"], 200)

    def test_coupon_below_minimum_is_rejected(self):
        res = self.client.post("/api/v1/coupons/validate/", {"code": "SAVE10", "order_subtotal": 500}, format="json")
        self.assertEqual(res.status_code, 400)

    def test_unknown_coupon_is_rejected(self):
        res = self.client.post("/api/v1/coupons/validate/", {"code": "NOPE", "order_subtotal": 2000}, format="json")
        self.assertEqual(res.status_code, 400)
