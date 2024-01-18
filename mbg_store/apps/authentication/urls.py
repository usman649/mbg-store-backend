from django.urls import path
from rest_framework import routers
from .views import UserViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('register/', UserViewSet.as_view({'post': 'create'}), name='register'),
    path('verify/', UserViewSet.as_view({'post': 'verify_token'}), name='verify'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='login'),
    path('resend_code/', UserViewSet.as_view({'post':"resend_code"})),

    path('me/', UserViewSet.as_view({'get': 'auth_me'})),

]

urlpatterns += router.urls
