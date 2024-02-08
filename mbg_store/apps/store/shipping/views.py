from drf_yasg import openapi
from .models import ShippingAddress
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from drf_yasg.utils import swagger_auto_schema
from .serializers import ShippingSerializer, ShippingCreateSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework import status


class ShippingAddressViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Shipping Address create",
        request_body=ShippingSerializer,
        responses={201: openapi.Response(description="Shipping Address created")},
        tags=['Shipping']
    )
    def create(self, request):
        data = request.data

        data['user'] = request.user.id
        serializer = ShippingCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(data={'result': serializer.data, 'ok': True}, status=status.HTTP_201_CREATED)
        return Response(data={'result': '', 'errors': serializer.errors, 'ok': False},
                        status=status.HTTP_400_BAD_REQUEST)
