from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import Category, Product, Coupon, Wishlist, ContactMessage
from .serializers import CategorySerializer, ProductSerializer, CouponValidateSerializer
from lamlibaas_api.emails import send_contact_notification


class ProductPagination(PageNumberPagination):
    page_size = 24


@api_view(["GET"])
@permission_classes([AllowAny])
def category_list(request):
    return Response(CategorySerializer(Category.objects.all(), many=True).data)


@api_view(["GET"])
@permission_classes([AllowAny])
def product_list(request):
    qs = Product.objects.filter(is_active=True).select_related("category").prefetch_related("sizes")

    category = request.query_params.get("category")
    if category:
        qs = qs.filter(category__slug=category)
    gender = request.query_params.get("gender")
    if gender:
        qs = qs.filter(gender=gender)
    featured = request.query_params.get("featured")
    if featured in ("1", "true", "True"):
        qs = qs.filter(is_featured=True)

    paginator = ProductPagination()
    page = paginator.paginate_queryset(qs, request)
    serializer = ProductSerializer(page, many=True, context={"request": request})
    return paginator.get_paginated_response(serializer.data)


@api_view(["GET"])
@permission_classes([AllowAny])
def product_detail(request, slug):
    product = Product.objects.filter(slug=slug, is_active=True).first()
    if not product:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response(ProductSerializer(product, context={"request": request}).data)


@api_view(["POST"])
@permission_classes([AllowAny])
def coupon_validate(request):
    serializer = CouponValidateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    code = serializer.validated_data["code"]
    subtotal = serializer.validated_data["order_subtotal"]

    coupon = Coupon.objects.filter(code__iexact=code, is_active=True).first()
    if not coupon:
        return Response({"code": "Invalid or expired coupon code."}, status=status.HTTP_400_BAD_REQUEST)
    if subtotal < coupon.min_subtotal:
        return Response(
            {"code": f"This coupon needs a minimum order of Rs {coupon.min_subtotal}."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    discount = coupon.compute_discount(subtotal)
    return Response({"valid": True, "code": coupon.code, "discount": discount})


@api_view(["POST"])
@permission_classes([AllowAny])
def contact_submit(request):
    name = request.data.get("name", "").strip()
    email = request.data.get("email", "").strip()
    message = request.data.get("message", "").strip()
    if not (name and email and message):
        return Response({"detail": "name, email and message are all required."}, status=status.HTTP_400_BAD_REQUEST)
    msg = ContactMessage.objects.create(name=name, email=email, message=message)
    send_contact_notification(msg)
    return Response({"message": "Thanks — we'll get back to you soon."}, status=status.HTTP_201_CREATED)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def wishlist_collection(request):
    if request.method == "GET":
        items = Wishlist.objects.filter(user=request.user).select_related("product")
        products = [w.product for w in items]
        return Response({"results": ProductSerializer(products, many=True, context={"request": request}).data})

    product_id = request.data.get("product_id")
    product = Product.objects.filter(id=product_id).first()
    if not product:
        return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    return Response({"message": "Added to wishlist."}, status=status.HTTP_201_CREATED)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def wishlist_remove(request, product_id):
    Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
