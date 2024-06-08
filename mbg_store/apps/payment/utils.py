from .exceptions import BadRequestException


def validate_data(data):
    print(data)
    from utils.check_payment_sign_string import check_sign_string, check_sign_string_complete
    from ..store.models import Order
    from .serializers import PrepareSerializer, CompleteSerializer
    from .models import Payment
    order = Order.objects.filter(id=data['merchant_trans_id']).first()
    if int(data['error']) != 0:
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=data['error'],
            merchant_prepare_id='',
            detail=data['error_note'])
    if not order:
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=-5,
            merchant_prepare_id='',
            detail='Order does not exist')
    if order and order.status == 8:
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=-9,
            merchant_prepare_id='',
            detail='Transaction cancelled')
    if order and order.status >= 1:
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=-4,
            merchant_prepare_id='',
            detail='Already paid')
    if int(data['action']) == 0:
        serializer = PrepareSerializer(data=data)
        if not serializer.is_valid():
            print(serializer.errors)
            raise BadRequestException(
                click_trans_id=data['click_trans_id'],
                merchant_trans_id=data['merchant_trans_id'],
                error=-8,
                merchant_prepare_id='',
                detail='Error in request from click')
        if not check_sign_string(
                serializer.validated_data['click_trans_id'],
                serializer.validated_data['merchant_trans_id'],
                data['amount'],
                data['action'],
                serializer.validated_data['sign_time'],
                serializer.validated_data['sign_string']):
            raise BadRequestException(
                click_trans_id=data['click_trans_id'],
                merchant_trans_id=data['merchant_trans_id'],
                error=-1,
                merchant_prepare_id='',
                detail='SIGN CHECK FAILED!')
        prepare = serializer.save()
        payment = Payment.objects.create(click_trans_id=data['click_trans_id'], prepare_id=prepare.id)
        payment.save()
        return prepare.id
    serializer = CompleteSerializer(data=data)
    if not serializer.is_valid():
        print(serializer.errors())
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=-8,
            merchant_prepare_id='',
            detail='Error in request from click')
    if not check_sign_string_complete(
            serializer.validated_data['click_trans_id'],
            serializer.validated_data['merchant_trans_id'],
            data['amount'],
            serializer.validated_data['action'],
            serializer.validated_data['sign_time'],
            serializer.validated_data['sign_string'],
            serializer.validated_data['merchant_prepare_id']):
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=-1,
            merchant_prepare_id='',
            detail='SIGN CHECK FAILED!')
    payment = Payment.objects.filter(prepare_id=serializer.validated_data['prepare_id']).first()
    if not payment:
        raise BadRequestException(
            click_trans_id=data['click_trans_id'],
            merchant_trans_id=data['merchant_trans_id'],
            error=-4,
            merchant_prepare_id='',
            detail='Payment does not exist'
        )
    complete = serializer.save()
    payment.complete_id = complete.id
    payment.status = 1
    payment.save(update_fields=['complete_id', 'status'])
    return complete.id
