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
            return Response({'request': "", 'error': serializer.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    def verify_token(self, request):
        data = request.data
        otp = OTP.objects.filter(otp_key=data['OtpKey']).first()
        if otp is None:
            return Response({'request': "", 'errors': 'Invalid OtpKey', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        elif otp.expires_at < timezone.now():
            return Response({'request': '', 'errors': 'Expired OtpKey', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        elif otp.otp_code != data['OtpCode']:
            return Response({'request': "", 'errors': 'Invalid OtpCode', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        elif otp.expires_at > timezone.now() and otp.otp_code == data['OtpCode']:
            user = User.objects.filter(id=otp.user.id).first()
            if user is None:
                return Response({'request': "", 'errors': 'User does not exist', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            else:
                user.is_verified = True
                user.save(update_fields=['is_verified'])
                otp.delete()
                message = f' Project: MBG \nuser: {user.id} \nDetail: User verified'
                send_notify_telegram(message=message)
                return Response({'request': 'User verified', 'ok': True}, status=status.HTTP_200_OK)
        else:
            return Response(
                {"error": "Smth is wrong"}, status.HTTP_400_BAD_REQUEST)

    def login(self, request):
        data = request.data
        user = User.objects.filter(phone_number=data['phone_number']).first()
        if not user:
            return Response({'request': '', 'error': 'User does not exist', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        elif user.is_verified is False:
            return Response({'request': '', 'error': 'User not verified', 'ok': False})

        elif check_password(data['password'], user.password) is False:
            return Response({'request': '', "error": "Password is wrong", 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return Response({'request': {'access_token': access_token, 'refresh_token': str(refresh)}, 'ok': True},
                        status=status.HTTP_200_OK)
