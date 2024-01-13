from django.urls import path
from rest_framework import routers
from .views import UserViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('user/register/', UserViewSet.as_view({'post': 'create'}))
]

urlpatterns += router.urls
