from ..models import PromoCode
import datetime


def price_with_discount_promocode(promocode, price=0):
    promo_code = PromoCode.objects.filter(promocode=promocode, active=True).first()
    if promo_code is None:
        return {'response': f"Invalid {promocode} promo code", 'ok': False}
    elif not promo_code.active or not (promo_code.start_date <= datetime.datetime.now().date() <= promo_code.end_date):
        return {'response': f"Invalid {promocode} promo code", 'ok': False}
    else:
        return {'response': price - price * promo_code.discount / 100, 'ok': True, 'data': promo_code}
