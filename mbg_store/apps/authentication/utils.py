import logging
import re
import random
import requests
from django.conf import settings
from django.core.validators import ValidationError
from django.utils import timezone
from datetime import timedelta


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
    _sof_delete(recent_otps)


def _generate_otp_code():
    return random.randint(10000, 99999)


def _validate_request_data(data):
    key = data.get('otp_key')
    if key is None:
        return {'result': '', 'error': 'Invalid data', 'ok': False}
    user = _get_user_by_otp_key(key)
    if not user:
        return {'result': '', 'error': 'Invalid otp_key', 'ok': False}
    return key, user


def _check_max_reset_limit(resent_otps):
    if (len(resent_otps) >= 3 and resent_otps.order_by('-created_at').first().created_at > timezone.now() - timedelta(
            minutes=1)):
        return {'result': '',
                'error': f'Maximum resend limit exceeded for the last '
                         f'{resent_otps.order_by("-created_at").first().created_at + timedelta(minutes=1)} '
                         f'hours', 'ok': False}
    return None


def _check_max_resend_limit(resent_otps, reset_password):
    if (len(resent_otps) >= 3 and resent_otps.order_by('-created_at').first().created_at > timezone.now() - timedelta(
            minutes=1) or
            len(reset_password) >= 3 and reset_password.order_by(
                '-created_at').first().created_at > timezone.now() - timedelta(minutes=1)):
        if resent_otps:
            time = resent_otps
        else:
            time = reset_password
        return {'result': '',
                'error': f'Maximum resend limit exceeded for the last '
                         f'{time.order_by("-created_at").first().created_at + timedelta(minutes=1)} hours', 'ok': False}
    return None


def _check_expired(resent_otps, reset_password):
    resent_first = resent_otps.order_by('-created_at').first()
    reset_first = reset_password.order_by('-created_at').first()

    if (resent_first and resent_first.expires_at > timezone.now()) or (
            reset_first and reset_first.expires_at > timezone.now()):
        return {'result': '', 'error': 'A verification code has been sent and has not expired', 'ok': False}
    return None


def _validate_reset_password(otp, otp_code, otp_key):
    if not otp:
        return {'result': "", 'error': 'Invalid OtpKey', 'ok': False},
    elif otp.expires_at < timezone.now():
        return {'result': '', 'error': 'Expired OtpKey', 'ok': False},

    elif otp.otp_code != otp_code:
        return {'result': "", 'error': 'Invalid OtpCode', 'ok': False},

    elif otp.expires_at > timezone.now() and otp.otp_code == otp_code:
        user = _get_user_by_otp_key(otp_key)
        if not user:
            return {'result': "", 'error': 'User does not exist', 'ok': False},
    return None


def _validate_user_by_phone_numer(phone_number):
    from .models import User

    user = User.objects.filter(phone_number=phone_number, is_verified=True, is_active=True).first()
    if user:
        return {'result': "", 'error': "User already exists", "ok": False}
    return None


def _sof_delete(objs: list):
    try:
        for obj in objs:
            obj.deleted()
    except Exception as e:
        print(str(e))
