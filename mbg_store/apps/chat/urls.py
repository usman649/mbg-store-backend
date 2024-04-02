from django.urls import path
from rest_framework import routers

from .views import RoomViewSet

router = routers.DefaultRouter()

urlpatterns = [
    path('chat/create/', RoomViewSet.as_view({'post': 'create_room'})),
    path('chat/', RoomViewSet.as_view({'post': 'crate_message', 'get': 'get_room'})),

    # path('chat/', RoomViewSet.as_view({'post': 'crate_message'})),
    # path('chat/', RoomViewSet.as_view({'get': 'get_room'})),

]

urlpatterns += router.urls
