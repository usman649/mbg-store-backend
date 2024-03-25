from drf_yasg import openapi
from rest_framework import status
from .models import ShippingAddress
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from .serializers import ShippingSerializer, ShippingCreateSerializer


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
        return Response(data={'result': '', 'error': serializer.errors, 'ok': False},
                        status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Shipping Address list",
        responses={200: openapi.Response(description="Shipping Address list")},
        tags=['Shipping']
    )
    def list(self, request):
        shipping_list = ShippingAddress.objects.all()
        serializer = ShippingSerializer(shipping_list, many=True)
        return Response(
            data={'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK
        )

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'id': openapi.Schema(type=openapi.TYPE_STRING, description="Shipping Address id")
            },
            required=['id']
        ),
        operation_description="Shipping Address deleted",
        responses={200: openapi.Response(description="Shipping Address deleted")},
        tags=['Shipping']
    )
    def delete(self, request):
        pk = request.data.get('id')
        if pk:
            deleted = ShippingAddress.objects.filter(id=pk).first()
            if deleted:
                deleted.delete()
                return Response(
                    data={'result': 'Shipping Address deleted', 'ok': True}, status=status.HTTP_200_OK
                )
            return Response(
                data={'result': '', 'error': 'Shipping Address not fount', 'ok': False},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(
            data={'result': '', 'error': 'Location id not sent', 'ok': False}, status=status.HTTP_400_BAD_REQUEST
        )

    @swagger_auto_schema(
        operation_description="Shipping Address Update",
        request_body=ShippingSerializer,
        responses={200: ShippingSerializer()},
        tags=['Shipping']
    )
    def updateview(self, request, pk):
        shipping_address = ShippingAddress.objects.filter(id=pk).first()
        if shipping_address:
            serializer = ShippingSerializer(shipping_address, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK)
            else:
                return Response({'error': serializer.errors, 'ok': False}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'Shipping Address not found', 'ok': False}, status=status.HTTP_404_NOT_FOUND)
