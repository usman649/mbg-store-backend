from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import Store
from .serializers import StoreSerializer


class StoreViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: StoreSerializer()},
        tags=['Store']
    )
    def list(self, request):
        stores = Store.objects.all()
        serializer = StoreSerializer(stores, many=True)
        return Response({"result": serializer.data, 'ok': True}, status=status.HTTP_200_OK)
