# from django.urls import path
# 
# urlpatterns = [
#
#     """
#     # auth
#     /auth/user/register
#     /auth/user/login
#     /auth/user/reset
#     /auth/user/:id
#     /auth/user/:id
#     /auth/user/:id
#
#     # store
#     /store/products/page
#     /store/products/filter
#     /store/products/search
#     /store/products/:id
#     /store/products/rate
#     /store
#     /store/:id
#
#     #order
#     /order/create
#     /order/:user_id
#     /order/:id
#     /order/:id
#
#
#     """,
#     path('profile/', ({'post': 'create'})),
#
#     path('profile/verify/', ({'post': 'otp_code_verify'})),
#
#     path('profile/<int:pk>/', ({'get': 'retrieve'})),
#     path('profile/<int:pk>/', ({'patch': 'update'})),
#
#     path('profile/<int:pk>/', ({'delete': 'delete'})),
#
#     path('order/', ({'post': 'create'})),
#     path('order/<int:profile_id>', ({'get': 'all_orders'})),
#     path('order/<int:id>/', ({'get': 'retrieve'})),
#     path('order/<int:id>/', ({'delete': 'delete'})),
#
#     path('search/', ({'get': 'search'}))
# ]


from django.urls import path
from rest_framework import routers
from .views import StoreViewSet, ProductViewSet, CheckPromoCodeView, OrderViewSet, CategoryViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('store/', StoreViewSet.as_view({'get': 'list'}), name='store-list'),
    path('store/all/', StoreViewSet.as_view({'get': 'get_all_store'})),
    path('store/<int:pk>/', StoreViewSet.as_view({'get': 'retrieve'})),
    path('store/location/', StoreViewSet.as_view({'post': 'get_store_by_product_id'})),
    path('category/', CategoryViewSet.as_view({'get': 'get_all_categories'})),
    path('store/products/', ProductViewSet.as_view({'get': 'list'}), name='product-list'),
    path('store/products/location/', ProductViewSet.as_view({'get': 'get_products_nearby'})),
    path('store/stores/location/', ProductViewSet.as_view({'get': 'get_stores_nearby'})),
    path('store/products/discount/', ProductViewSet.as_view({'get': 'get_discount_product'})),
    path('store/products/popular/', ProductViewSet.as_view({'get': 'get_popular_products'})),
    path('store/products/<int:pk>/', ProductViewSet.as_view({'get': 'retrieve'})),
    path('store/products/feature/', ProductViewSet.as_view({'post': 'featured_add_or_update'})),
    path('store/products/feature-list/', ProductViewSet.as_view({'get': 'get_featured_products'})),

    path('store/products/filter/', ProductViewSet.as_view({'post': 'filter_'}), name='product-filter-list'),
    path('store/products/chace_name/', ProductViewSet.as_view({'get': "filter_products_name"})),
    path('store/check_promo_code/', CheckPromoCodeView.as_view({'post': 'check_promo_code'})),
    path('store/comment/', ProductViewSet.as_view({'post': 'create_comment'}), name='create_comment'),
    path('store/comments/<int:pk>/', ProductViewSet.as_view({'get': 'get_comments'})),

    path('store/order/', OrderViewSet.as_view({'post': 'create'}), name='order-create'),
    path('store/order/change_status/', OrderViewSet.as_view({'patch': 'change_status'})),
    path('store/orders/', OrderViewSet.as_view({'get': 'get_order_list'})),
    path('store/orders/last/', OrderViewSet.as_view({'get': 'get_last_order'})),
    path('store/order/<int:pk>/', OrderViewSet.as_view({'get': 'get_order_item'})),

]

urlpatterns += router.urls
