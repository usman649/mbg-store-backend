from django.urls import path
from rest_framework import routers
from .views import UserViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('register/', UserViewSet.as_view({'post': 'create'})),
    path('verify/', UserViewSet.as_view({'post': 'verify_token'})),
    path('login/', UserViewSet.as_view({'post': 'login'}))
]

urlpatterns += router.urls
