from django.urls import path
from .views import BaseViewSet

urlpatterns = [
    path('base/faq/', BaseViewSet.as_view({'get': 'faq_list'})),
    path('base/about/', BaseViewSet.as_view({'get': 'about_us'})),
    path('base/banners/', BaseViewSet.as_view({'get': 'banners_list'}))
]
