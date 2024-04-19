import re
import random
import requests
from django.conf import settings
from django.core.validators import ValidationError


def validate_uz_number(value):
    if re.match('^\+998\d{9}$', value):
        return value
    else:
        raise ValidationError("Iltimos O'zbekiston telefon raqamini kiriting!")


def _send_notification(message: str) -> None:
    try:
        print(requests.get(settings.TELEGRAM_API_URL + message))
    except Exception as e:
        print(f"Failed while sending request to telegram client: {e}")


def _get_user_by_otp_key(otp_key):
    from .models import OTP
    user_otp = OTP.objects.filter(otp_key=otp_key).first()
    if not user_otp:
        return None
    return user_otp.user


def _delete_recent_otps(user_id, reset=False):
    from .models import OTP
    recent_otps = OTP.objects.filter(user_id=user_id, reset=reset)
    recent_otps.delete()


def _generate_otp_code():
    return random.randint(10000, 99999)
