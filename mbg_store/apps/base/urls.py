from django.urls import path
from .views import BaseViewSet, is_deleted_button

urlpatterns = [
    path('base/faq/', BaseViewSet.as_view({'get': 'faq_list'})),
    path('base/about/', BaseViewSet.as_view({'get': 'about_us'})),
    path('base/banner/', BaseViewSet.as_view({'get': 'list_banners'})),
    path('base/partner/', BaseViewSet.as_view({'get': 'list_partner'})),
    path('base/statistics/', BaseViewSet.as_view({'get': 'get_statistics'})),
    path('base/is_deleted_button/', is_deleted_button),
]
