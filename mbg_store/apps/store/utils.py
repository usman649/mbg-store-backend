import random
import string
import datetime


def generate_promo_code(length=10):
    prefix = random.choice(string.ascii_uppercase) + random.choice(string.digits)
    characters = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choice(characters) for i in range(length - 2))
    promo_code = prefix + suffix
    return promo_code


def price_with_discount_promocode(promocode, price=0):
    from .models import PromoCode
    promo_code = PromoCode.objects.filter(promocode=promocode, active=True).first()
    if promo_code is None:
        return {'response': f"Invalid {promocode} promo code", 'ok': False}
    elif not promo_code.active or not (promo_code.start_date <= datetime.datetime.now().date() <= promo_code.end_date):
        return {'response': f"Invalid {promocode} promo code", 'ok': False}
    else:
        return {'response': price - price * promo_code.discount / 100, 'ok': True, 'data': promo_code}
