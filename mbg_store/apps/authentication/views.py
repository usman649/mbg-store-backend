from django.shortcuts import render
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from .serializers import UserCreateSerializer
from .models import OTP
import random
from .utils import send_notify_telegram
from datetime import timedelta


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
            message = (f' Project: MBG \nuser: {user.id} \nphone_number: {user.phone_number}\ncode: {otp_code} \notp_key: {otp.otp_key} '
                       f'\nexpires: {otp.expires_at}')
            send_notify_telegram(message=message)
            return Response({'result': {"OtpKey": otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
        else:
            return Response({'request': "", 'error': serializer.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
