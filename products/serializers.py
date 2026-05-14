from rest_framework import serializers
from .models import Website, Product

class ProductSerializer(serializers.ModelSerializer):
    website_name = serializers.CharField(source='website.name', read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'website', 'website_name', 'title', 'sku', 'price', 'stock_status', 'last_scraped_at']



class WebsiteSerializer(serializers.ModelSerializer):
    avg_product_price = serializers.FloatField(read_only=True)

    class Meta:
        model = Website
        fields = ['id', 'name', 'base_url', 'avg_product_price']


class ScrapeInputSerializer(serializers.Serializer):
    website_id = serializers.IntegerField(required=True)