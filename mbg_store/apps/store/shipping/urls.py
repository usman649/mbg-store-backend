from django.urls import path
from .views import ShippingAddressViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

urlpatterns = [
    path('store/shipping/create/', ShippingAddressViewSet.as_view({'post': 'create'}))
]

urlpatterns += router.urls
