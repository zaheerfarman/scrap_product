from asgiref.sync import sync_to_async
from rest_framework import filters
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, Website, PriceHistory
from .serializers import ProductSerializer, WebsiteSerializer, ScrapeInputSerializer
from .dummy_script import scrape_products
from rest_framework import status
from django.utils import timezone
from .selectors import get_task3_analytics
from adrf.views import APIView
from adrf.viewsets import ModelViewSet



class ProductViewSet(ModelViewSet):
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        'website': ['exact'], 
        'stock_status': ['exact'], 
        'price': ['gte', 'lte']
    }
    search_fields = ['title', 'sku']
    ordering_fields = ['last_scraped_at', 'price']

    def get_queryset(self):
        return Product.objects.select_related('website').all()

    
    async def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        
        serializer = self.get_serializer(queryset, many=True)
        
        return Response(serializer.data)

class ScrapeAutomationView(APIView):
    
    async def post(self, request, *args, **kwargs):
        serializer = ScrapeInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        website_id = serializer.validated_data['website_id']
        
        try:
            website = await Website.objects.aget(id=website_id)
        except Website.DoesNotExist:
            return Response({"error": "Website not found"}, status=status.HTTP_404_NOT_FOUND)

        scraped_items = await scrape_products(website.base_url)

        created_count = 0
        updated_count = 0

        for item in scraped_items:
            product, created = await Product.objects.aget_or_create(
                sku=item['sku'],
                defaults={
                    'website': website,
                    'title': item['title'][:500],
                    'price': item['price'],
                    'stock_status': item['stock_status'],
                    'last_scraped_at': timezone.now()
                }
            )

            if created:
                created_count += 1
            else:
                if float(product.price) != float(item['price']):
                    await PriceHistory.objects.acreate(
                        product=product,
                        old_price=product.price,
                        new_price=item['price'],
                        changed_at=timezone.now()
                    )
                    product.price = item['price']
                
                product.title = item['title'][:500]
                product.stock_status = item['stock_status']
                product.last_scraped_at = timezone.now()
                await product.asave() 
                updated_count += 1

        return Response({
            "status": "success", 
            "summary": {"created": created_count, "updated": updated_count}
        }, status=status.HTTP_200_OK)

class AnalyticsReportView(APIView):
    async def get(self, request):
        results = await sync_to_async(get_task3_analytics)()
        
        return Response({
            "top_5_most_changed": ProductSerializer(results['most_changed'], many=True).data,
            "not_updated_24h": ProductSerializer(results['stale_products'], many=True).data,
            "website_avg_prices": WebsiteSerializer(results['website_averages'], many=True).data,
            "price_drops_below_avg": ProductSerializer(results['bargains'], many=True).data,
            "duplicate_titles_cross_site": ProductSerializer(results['duplicates'], many=True).data,
        })