import random
from datetime import timedelta

from django.contrib.auth.hashers import check_password
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import OTP, User
from .serializers import UserCreateSerializer
from .utils import send_notify_telegram
from rest_framework_simplejwt.tokens import RefreshToken


class UserViewSet(ViewSet):
    @swagger_auto_schema(
        operation_description="Create User",
        request_body=UserCreateSerializer,
        responses={201: UserCreateSerializer()},
    )
    def create(self, request):
        data = request.data
        serializer = UserCreateSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            otp_code = random.randint(100000, 999999)
            otp = OTP.objects.create(user=user, otp_code=otp_code)
            otp.expires_at = otp.created_at + timedelta(minutes=3)
            otp.save()
            message = (
                f' Project: MBG \nuser: {user.id} \nphone_number: {user.phone_number}\ncode: {otp_code} \notp_key: {otp.otp_key} '
                f'\nexpires: {otp.expires_at}')
            send_notify_telegram(message=message)
            return Response({'result': {"OtpKey": otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
        else:
            return Response({'result': "", 'error': serializer.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    def verify_token(self, request):
        data = request.data
        otp_code = data.get('OtpCode')
        otp_key = data.get('OtpKey')
        if otp_code is None or otp_key is None:
            return Response({'result': '', "error": "Invalid data", 'ok': False}, status.HTTP_400_BAD_REQUEST)
        otp = OTP.objects.filter(otp_key=otp_key).first()
        if not otp:
            return Response({'result': "", 'errors': 'Invalid OtpKey', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        elif otp.expires_at < timezone.now():
            return Response({'result': '', 'errors': 'Expired OtpKey', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        elif otp.otp_code != otp_code:
            return Response({'result': "", 'errors': 'Invalid OtpCode', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        elif otp.expires_at > timezone.now() and otp.otp_code == data['OtpCode']:
            user = User.objects.filter(id=otp.user.id).first()
            if not user:
                return Response({'result': "", 'errors': 'User does not exist', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            else:
                user.is_verified = True
                user.save(update_fields=['is_verified'])
                otp.delete()
                message = f' Project: MBG \nuser: {user.id} \nDetail: User verified'
                send_notify_telegram(message=message)
                return Response({'result': 'User verified', 'ok': True}, status=status.HTTP_200_OK)

    def login(self, request):
        data = request.data
        password = data.get('password')
        phone_number = data.get('phone_number')
        if phone_number is None or password is None:
            return Response({'result': '', 'errors': 'Invalid data', 'ok': False}, status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.filter(phone_number=phone_number).first()
        if not user:
            return Response({'result': '', 'error': 'User does not exist', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        elif user.is_verified is False:
            return Response({'result': '', 'error': 'User not verified', 'ok': False})

        elif password is None or check_password(password, user.password) is False:
            return Response({'result': '', "error": "Password is wrong", 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return Response({'result': {'access_token': access_token, 'refresh_token': str(refresh)}, 'ok': True},
                        status=status.HTTP_200_OK)
