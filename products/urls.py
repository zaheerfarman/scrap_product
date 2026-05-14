from django.urls import path, include
from asgiref.sync import async_to_sync
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, ScrapeAutomationView, AnalyticsReportView

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')

urlpatterns = [
    path('', include(router.urls)),
    path('scrape/', ScrapeAutomationView.as_view(), name='scrape-products'),
    path('analytics/', AnalyticsReportView.as_view(), name='analytics-report'),
]