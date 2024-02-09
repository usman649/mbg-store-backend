from django.urls import path
from .views import ShippingAddressViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

urlpatterns = [
    path('store/shipping/', ShippingAddressViewSet.as_view({'post': 'create'})),
    path('store/shipping/<int:pk>/', ShippingAddressViewSet.as_view({'delete': 'delete'}))
]

urlpatterns += router.urls
