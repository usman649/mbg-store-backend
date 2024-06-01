from rest_framework.viewsets import ViewSet
from .serializers import PrepareSerializer
from utils.check_payment_sign_string import check_sign_string, check_sign_string_complete
from ..store.models import Order
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema


class PaymentView(ViewSet):
    @swagger_auto_schema(
        request_body=PrepareSerializer,
        responses={200: PrepareSerializer()},
    )
    def prepare(self, request):
        data = request.data
        print(f'data: {data}')
        print(type(data))
        print('=' * 70)
        order = Order.objects.filter(id=request.data['merchant_trans_id'], status=0).first()
        if not order:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PrepareSerializer(data=request.data)
        print(serializer.is_valid())
        print(serializer.errors)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if order.total_price != serializer.validated_data['amount']:
            return Response({'error': order.total_price}, status=status.HTTP_400_BAD_REQUEST)

        if not check_sign_string(
                serializer.validated_data['click_trans_id'],
                serializer.validated_data['merchant_trans_id'],
                data['amount'],
                serializer.validated_data['action'],
                serializer.validated_data['sign_time'],
                serializer.validated_data['sign_string']):
            return Response({'error': 'Invalid signature'}, status=status.HTTP_400_BAD_REQUEST)

        # Save the serializer data after all checks
        prepare = serializer.save()

        return Response({
            'click_trans_id': serializer.validated_data['click_trans_id'],
            'merchant_trans_id': serializer.validated_data['merchant_trans_id'],
            'error': 0,
            'merchant_prepare_id': prepare.id,
            'error_note': serializer.validated_data['error']
        }, status=status.HTTP_200_OK)

    def complete(self, request):
        data = request.data
        print(f'complete data: {data}')
        print('=' * 70)

        serializer = PrepareSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if not check_sign_string_complete(
                serializer.validated_data['click_trans_id'],
                serializer.validated_data['merchant_trans_id'],
                data['amount'],
                serializer.validated_data['action'],
                serializer.validated_data['sign_time'],
                serializer.validated_data['sign_string'],
                merchant_prepare_id=data['merchant_prepare_id']):
            return Response({'error': 'Invalid signature'}, status=status.HTTP_400_BAD_REQUEST)

        if serializer.validated_data['error'] == 0 and serializer.validated_data['action'] == 1:
            order = Order.objects.filter(id=request.data['merchant_trans_id'], status=0).first()
            if not order:
                return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

            order.status = 1
            order.save()
            complete = serializer.save()

            return Response({
                'click_trans_id': serializer.validated_data['click_trans_id'],
                'merchant_trans_id': serializer.validated_data['merchant_trans_id'],
                'error': 0,
                'merchant_prepare_id': complete.id,
                'error_note': serializer.validated_data['error']
            }, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid amount or error code'}, status=status.HTTP_400_BAD_REQUEST)
