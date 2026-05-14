from django.db.models import Count, Avg, Subquery, OuterRef, Exists, Max, Min
from django.utils import timezone
from datetime import timedelta
from .models import Product, PriceHistory, Website

def get_task3_analytics():
    global_stats = Product.objects.aggregate(
        total_market_avg=Avg('price'),
        highest_price=Max('price'),
        lowest_price=Min('price')
    )

    base_queryset = Product.objects.select_related('website').prefetch_related('price_history')

    top_changed = base_queryset.annotate(
        change_count=Count('price_history')
    ).filter(change_count__gt=0).order_by('-change_count')[:5]

    yesterday = timezone.now() - timedelta(hours=24)
    stale_products = base_queryset.filter(last_scraped_at__lt=yesterday)

    expensive_websites = Website.objects.annotate(
        avg_product_price=Avg('products__price')
    ).order_by('-avg_product_price')

    avg_price_subquery = PriceHistory.objects.filter(
        product=OuterRef('pk')
    ).values('product').annotate(
        avg_val=Avg('new_price')
    ).values('avg_val')

    bargain_products = base_queryset.annotate(
        historical_avg=Subquery(avg_price_subquery)
    ).filter(price__lt=Subquery(avg_price_subquery))

    other_sites_same_title = Product.objects.filter(
        title=OuterRef('title')
    ).exclude(website=OuterRef('website'))

    duplicate_titles = base_queryset.annotate(
        is_duplicate=Exists(other_sites_same_title)
    ).filter(is_duplicate=True)

    return {
        "global_stats": global_stats,
        "most_changed": top_changed,
        "stale_products": stale_products,
        "website_averages": expensive_websites,
        "bargains": bargain_products,
        "duplicates": duplicate_titles
    }