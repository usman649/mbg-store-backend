from django.urls import path
from rest_framework import routers
from .views import UserViewSet, UserPasswordResetView

router = routers.DefaultRouter()

urlpatterns = [
    path('register/', UserViewSet.as_view({'post': 'create'}), name='register'),
    path('verify/', UserViewSet.as_view({'post': 'verify_token'}), name='verify'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='login'),
    path('resend/', UserViewSet.as_view({'post': "resend"}), name='resend'),

    path('me/', UserViewSet.as_view({'get': 'auth_me'})),

    path('update/', UserViewSet.as_view({'patch': 'user_edit'}), name='update'),

    path('reset/password/', UserPasswordResetView.as_view({'patch': 'reset_password'}), name='reset_password'),
    path('update/password/', UserPasswordResetView.as_view({'patch': 'update_password'}), name='update_password'),
    path('check/password/', UserPasswordResetView.as_view({'post': 'check_old_password'}), name='check_password')
]

urlpatterns += router.urls
