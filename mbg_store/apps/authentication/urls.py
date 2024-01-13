from django.urls import path
from rest_framework import routers
from .views import UserViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('auth/register/', UserViewSet.as_view({'post': 'create'})),
    path('auth/verify/', UserViewSet.as_view({'post': 'verify_token'})),
    path('auth/login/', UserViewSet.as_view({'post': 'login'}))
]

urlpatterns += router.urls
