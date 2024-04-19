from django.urls import path
from rest_framework import routers

from .views import RoomViewSet, SupportViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('chat/create/', RoomViewSet.as_view({'post': 'create_room'})),
    path('chat/', RoomViewSet.as_view({'post': 'crate_message', 'get': 'get_room'})),
    path('support/', SupportViewSet.as_view({'post': 'create', 'get': 'list'})),

]

urlpatterns += router.urls
