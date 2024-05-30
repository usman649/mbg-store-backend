from rest_framework.viewsets import ViewSet
from .serializers import PrepareSerializer
from utils.check_payment_sign_string import check_sign_string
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
        order = Order.objects.filter(id=request.data['merchant_trans_id'], status=0).first()
        if not order:
            return
        serializer = PrepareSerializer(data=request.data)
        if not serializer.is_valid():
            return

        if order.total_price != serializer.data['amount']:
            return
        if not check_sign_string(serializer.validated_data['click_trans_id'],
                                 serializer.validated_data['merchant_trans_id'], serializer.validated_data['amount'],
                                 serializer.validated_data['action'], serializer.validated_data['sign_time'],
                                 serializer.validated_data['sign_string']):
            return
        return Response({'click_trans_id': serializer.validated_data['click_trans_id'],
                         'merchant_trans_id': serializer.validated_data['merchant_trans_id'], 'error': 0,
                         'error_note': serializer.validated_data['error']}, status=status.HTTP_200_OK)

    def complete(self, request):
        serializer = PrepareSerializer(data=request.data)
        if not serializer.is_valid():
            return
        if not check_sign_string(serializer.validated_data['click_trans_id'],
                                 serializer.validated_data['merchant_trans_id'], serializer.validated_data['amount'],
                                 serializer.validated_data['action'], serializer.validated_data['sign_time'],
                                 serializer.validated_data['sign_string']):
            return
        if serializer.validated_data['error'] == 0 and serializer.validated_data['amount'] == 1:
            order = Order.objects.filter(id=request.data['merchant_trans_id'], status=0).first()
            order.status = 1
            order.save()
            return Response({'click_trans_id': serializer.validated_data['click_trans_id'],
                             'merchant_trans_id': serializer.validated_data['merchant_trans_id'], 'error': 0,
                             'error_note': serializer.validated_data['error']}, status=status.HTTP_200_OK)
