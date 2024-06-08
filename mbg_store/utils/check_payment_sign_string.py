from hashlib import md5
from django.conf import settings


def encrypt(data):
    data_encode = md5(data.encode()).hexdigest()
    return data_encode


def check_sign_string(click_trans_id, merchant_trans_id, amount, action, sign_time, sign_string):
    print(action)
    payload = str(click_trans_id) + str(settings.SERVICE_ID) + settings.SECRET_KEY + str(merchant_trans_id) + str(
        amount) + str(action) + str(sign_time)
    encoded_payload = encrypt(payload)
    print(payload)
    print(encoded_payload)
    return encoded_payload == sign_string


def check_sign_string_complete(click_trans_id, merchant_trans_id, amount, action, sign_time, sign_string,
                               merchant_prepare_id):
    print(action)
    print(merchant_prepare_id)
    payload = str(click_trans_id) + str(settings.SERVICE_ID) + settings.SECRET_KEY + str(merchant_trans_id) + str(
        merchant_prepare_id) + str(amount) + str(action) + str(sign_time)
    encoded_payload = encrypt(payload)
    print(payload)
    print(encoded_payload)
    return encoded_payload == sign_string


data = "262569647134007J5LR2jvIAmA8n2862625696471100012024-06-08 16:50:12"
print(encrypt(data))
