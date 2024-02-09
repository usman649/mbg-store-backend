from django.urls import path
from .views import FAQViewSet

urlpatterns = [
    path('base/faq/', FAQViewSet.as_view({'get': 'list'}))
]
