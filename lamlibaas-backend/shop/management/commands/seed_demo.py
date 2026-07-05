from django.core.management.base import BaseCommand
from shop.models import Category, Product, ProductSize, Coupon


DEMO_PRODUCTS = [
    dict(name="Rosalind Embroidered Frock", cat="Stitched", sub="girls", age=(2, 8),
         price=6490, was=8990, rating=4.8, reviews=62, featured=False,
         img="https://images.unsplash.com/photo-1622290291468-a28f7a7dc6a8?w=900&q=85",
         img2="https://images.unsplash.com/photo-1503454537195-1dcabb73ffb9?w=900&q=85",
         desc="Hand-finished embroidery on premium lawn, fully lined, with a hidden back-zip closure. Designed for all-day comfort at parties and Eid."),
    dict(name="Hanley Prince Waistcoat Suit", cat="Stitched", sub="boys", age=(3, 10),
         price=7290, was=None, rating=4.9, reviews=48, featured=True,
         img="https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?w=900&q=85",
         img2="https://images.unsplash.com/photo-1503454537195-1dcabb73ffb9?w=900&q=85",
         desc="A three-piece waistcoat set in textured jacquard, tailored for a sharp silhouette. Includes matching trousers and pocket square."),
    dict(name="Amaya Unstitched Lawn (3pc)", cat="Unstitched", sub="girls", age=(4, 12),
         price=4290, was=5490, rating=4.7, reviews=91, featured=False,
         img="https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=900&q=85",
         img2="https://images.unsplash.com/photo-1622290291468-a28f7a7dc6a8?w=900&q=85",
         desc="Three-piece unstitched lawn set with digital print shirt, dyed trouser, and printed dupatta. Get it tailored to an exact fit."),
    dict(name="Zayan Khaddar Unstitched (2pc)", cat="Unstitched", sub="boys", age=(5, 12),
         price=3690, was=None, rating=4.6, reviews=37, featured=True,
         img="https://images.unsplash.com/photo-1503944168849-5e3f0b25e8a5?w=900&q=85",
         img2="https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?w=900&q=85",
         desc="Soft khaddar two-piece, breathable for daily wear, with a self-stripe texture. Easy to tailor at your preferred shop."),
    dict(name="Liora Velvet Party Gown", cat="Stitched", sub="girls", age=(3, 9),
         price=9990, was=12990, rating=5.0, reviews=29, featured=False,
         img="https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=900&q=85",
         img2="https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=900&q=85",
         desc="Plush velvet gown with a flared skirt and pearl detailing at the waist. Our most-loved piece for winter celebrations."),
    dict(name="Rayyan Linen Kurta Set", cat="Stitched", sub="boys", age=(2, 9),
         price=5290, was=None, rating=4.7, reviews=54, featured=False,
         img="https://images.unsplash.com/photo-1622445275576-721325763afe?w=900&q=85",
         img2="https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=900&q=85",
         desc="Breathable linen kurta with matching shalwar, finished with delicate thread embroidery along the placket."),
    dict(name="Noor Chikankari Unstitched", cat="Unstitched", sub="girls", age=(6, 12),
         price=5490, was=6990, rating=4.8, reviews=43, featured=False,
         img="https://images.unsplash.com/photo-1622445275576-721325763afe?w=900&q=85",
         img2="https://images.unsplash.com/photo-1503944168849-5e3f0b25e8a5?w=900&q=85",
         desc="Fine chikankari embroidered lawn, three-piece, sourced from heritage artisan looms. Tailor to your daughter's exact measurements."),
    dict(name="Eli Denim Co-ord Set", cat="Stitched", sub="boys", age=(4, 10),
         price=4990, was=None, rating=4.5, reviews=21, featured=True,
         img="https://images.unsplash.com/photo-1503454537195-1dcabb73ffb9?w=900&q=85",
         img2="https://images.unsplash.com/photo-1622445275576-721325763afe?w=900&q=85",
         desc="Comfort-stretch denim shirt and shorts co-ord, built for play with reinforced seams and soft inner lining."),
]


class Command(BaseCommand):
    help = "Seeds the database with the same 8 demo products already used in the frontend's data.js, plus 2 starter coupons. Safe to re-run — it skips products that already exist by name."

    def handle(self, *args, **options):
        stitched, _ = Category.objects.get_or_create(name="Stitched")
        unstitched, _ = Category.objects.get_or_create(name="Unstitched")
        cat_map = {"Stitched": stitched, "Unstitched": unstitched}

        created = 0
        for p in DEMO_PRODUCTS:
            if Product.objects.filter(name=p["name"]).exists():
                continue
            product = Product.objects.create(
                name=p["name"],
                category=cat_map[p["cat"]],
                gender=p["sub"],
                age_min=p["age"][0],
                age_max=p["age"][1],
                price=p["price"],
                compare_at_price=p["was"],
                rating_avg=p["rating"],
                rating_count=p["reviews"],
                is_featured=p["featured"],
                stock_quantity=25,
                primary_image_url=p["img"],
                secondary_image_url=p["img2"],
                description=p["desc"],
            )
            for size_label in ["S", "M", "L"]:
                ProductSize.objects.create(product=product, size_label=size_label, stock_quantity=8)
            created += 1

        if not Coupon.objects.filter(code="WELCOME10").exists():
            Coupon.objects.create(code="WELCOME10", discount_type="percent", discount_value=10, min_subtotal=2000)
        if not Coupon.objects.filter(code="FREESHIP").exists():
            Coupon.objects.create(code="FREESHIP", discount_type="fixed", discount_value=200, min_subtotal=1500)

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new product(s). Coupons WELCOME10 and FREESHIP are ready."))
