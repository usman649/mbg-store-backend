from django.urls import path
from .views import PaymentView

urlpatterns = [
    path('prepare/', PaymentView.as_view({'post': 'prepare'}), name='payment'),
    path('Complete/', PaymentView.as_view(), name='payment'),
]
