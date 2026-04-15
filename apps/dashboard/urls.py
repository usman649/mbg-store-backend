from django.urls import path
from apps.dashboard import views

urlpatterns = [
    path(
        'productset/',
        views.ProductSetView.as_view({'post': 'create_product', 'get': 'get_products'}),
        name='productset',
    ),
]