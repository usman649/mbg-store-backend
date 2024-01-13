from django.urls import path
from rest_framework import routers
from .views import UserViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('user/register/', UserViewSet.as_view({'post': 'create'})),
    path('user/verify/', UserViewSet.as_view({'post': 'verify_token'})),
    path('user/login/', UserViewSet.as_view({'post': 'login'}))
]

urlpatterns += router.urls
