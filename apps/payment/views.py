from rest_framework.viewsets import ViewSet
from .serializers import PrepareSerializer, CompleteSerializer
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from .utils import validate_data
from ..store.models import Order
from apps.payment.utils import send_telegram_message


class PaymentView(ViewSet):
    @swagger_auto_schema(
        request_body=PrepareSerializer,
        responses={200: PrepareSerializer()},
    )
    def prepare(self, request):
        data = request.data
        validate = validate_data(data)
        print(validate)

        order = Order.objects.filter(id=data['merchant_trans_id']).first()
        if order:
            message = (
                f"💸 <b>Новая оплата!</b>\n\n"
                f"🧾 Заказ №{order.id}\n"
                f"💰 Сумма: {order.total_price if order.total_price else "0"} сум\n"
                f"💳 Метод оплаты: {order.payment_method if order.payment_method else "Нет данных"}\n"
                f"👤 Полное имя покупателя: {order.user.full_name if order.full_name else 'Гость'}"
                f"📱 Номер телефона покупателя: {order.user.full_name if order.full_name else 'Нет номера'}"
                f"🔗 <a href='{settings.DOMAIN}admin/store/order/{order.id}/change/'>Открыть в админке</a>"
            )
        else:
            message = "Нет сообщений"
        send_telegram_message(message)
        return Response({
            'click_trans_id': data['click_trans_id'],
            'merchant_trans_id': data['merchant_trans_id'],
            'error': 0,
            'merchant_prepare_id': validate,
            'error_note': data['error']
        }, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=CompleteSerializer,
        responses={200: CompleteSerializer()},
    )
    def complete(self, request):
        data = request.data
        validate = validate_data(data)
        order = Order.objects.filter(id=data['merchant_trans_id']).first()
        order.status = 1
        order.save(update_fields=['status'])

        return Response({
            'click_trans_id': data['click_trans_id'],
            'merchant_trans_id': data['merchant_trans_id'],
            'error': 0,
            'merchant_confirm_id': validate,
            'error_note': data['error']
        }, status=status.HTTP_200_OK)
