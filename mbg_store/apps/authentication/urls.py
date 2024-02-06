from django.urls import path
from rest_framework import routers
from .views import UserViewSet, UserPasswordResetView

router = routers.DefaultRouter()

urlpatterns = [
    path('register/', UserViewSet.as_view({'post': 'create'}), name='register'),
    path('verify/', UserViewSet.as_view({'post': 'verify_token'}), name='verify'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='login'),
    path('resend/', UserViewSet.as_view({'post': "resend"})),

    path('me/', UserViewSet.as_view({'get': 'auth_me'})),

    path('update/', UserViewSet.as_view({'patch': 'user_edit'})),

    path('reset/verify/', UserPasswordResetView.as_view({'post': 'otp'})),
    path('reset/done/', UserPasswordResetView.as_view({'post': 'verify_otp'})),
    path('reset/password/', UserPasswordResetView.as_view({'post': 'reset_password'}))
]

urlpatterns += router.urls
