import datetime
import random
import string
from math import radians, cos, sin, sqrt, atan2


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


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # Yer radiusi (kilometrlar)
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    distance = R * c
    return distance
