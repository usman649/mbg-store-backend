from django.urls import path
from rest_framework import routers
from .views import UserViewSet, UserPasswordResetView, TokenRefreshView

router = routers.DefaultRouter()

urlpatterns = [
    path('register/', UserViewSet.as_view({'post': 'create'}), name='register'),
    path('verify/', UserViewSet.as_view({'post': 'verify_token'}), name='verify'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='login'),
    path('resend/', UserViewSet.as_view({'post': "resend"}), name='resend'),

    path('me/', UserViewSet.as_view({'get': 'auth_me'})),

    path('update/', UserViewSet.as_view({'patch': 'user_edit'}), name='update'),

    path('reset/password/', UserPasswordResetView.as_view({'post': 'reset_password'}), name='reset_password'),
    path('update/password/<uuid:token>', UserPasswordResetView.as_view({'post': 'change_password'}),
         name='update_password'),
    path('check/reset_token/', UserPasswordResetView.as_view({'post': 'reset_verify_token'}),
         name='check_password_reset_token'),
    path('refresh/', TokenRefreshView.as_view(), name='refresh_token'),
]

urlpatterns += router.urls
