import random
from drf_yasg import openapi
from .models import User, OTP
from datetime import timedelta
from rest_framework import status
from django.utils import timezone
from .utils import send_notify_telegram
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from django.utils.crypto import get_random_string
from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserCreateSerializer, UserGetSerializer, UserUpdateSerializer


class UserViewSet(ViewSet):

    # ---------------------------------------------- CREATE USER -------------------------------------------------------
    @swagger_auto_schema(
        operation_description="Create User",
        request_body=UserCreateSerializer,
        responses={201: UserGetSerializer()},
        tags=['User Authentication']
    )
    def create(self, request):
        data = request.data
        phone_number = User.objects.filter(phone_number=data['phone_number'], is_verified=False).first()
        if phone_number:
            phone_number.delete()
        serializer = UserCreateSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            otp_code = random.randint(10000, 99999)
            otp = OTP.objects.create(user=user, otp_code=otp_code)
            otp.expires_at = otp.created_at + timedelta(minutes=1)
            otp.save()
            message = (
                f' Project: MBG \nuser: {user.id} \nphone_number: {user.phone_number}\ncode: {otp_code} '
                f'\notp_key: {otp.otp_key} '
                f'\nexpires: {otp.expires_at}')
            send_notify_telegram(message=message)
            return Response({'result': {"otp_key": otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
        else:
            return Response({'result': "", 'error': serializer.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    # ---------------------------------------------- USER VERIFY -------------------------------------------------------
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'otp_key': openapi.Schema(type=openapi.TYPE_STRING,
                                          description='OTP key received during user creation'),
                'otp_code': openapi.Schema(type=openapi.TYPE_STRING,
                                           description='OTP code received during user creation'),
            },
            required=['otp_key', 'otp_code'],
        ),
        responses={200: openapi.Response('User verified')},
        tags=['User Authentication']
    )
    def verify_token(self, request):
        data = request.data
        otp_code = data.get('otp_code')
        otp_key = data.get('otp_key')
        if otp_code is None or otp_key is None:
            return Response({'result': '', "error": "Invalid data", 'ok': False}, status.HTTP_400_BAD_REQUEST)
        otp = OTP.objects.filter(otp_key=otp_key, reset=False).first()
        if not otp:
            return Response({'result': "", 'errors': 'Invalid OtpKey', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        elif otp.expires_at < timezone.now():
            return Response({'result': '', 'errors': 'Expired OtpKey', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        elif otp.otp_code != otp_code:
            return Response({'result': "", 'errors': 'Invalid OtpCode', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        elif otp.expires_at > timezone.now() and otp.otp_code == otp_code:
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

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={'phone_number': openapi.Schema(type=openapi.TYPE_STRING, description='User phone number'),
                        'password': openapi.Schema(type=openapi.TYPE_STRING, description='User password'), },
            required=['phone_number', 'password'],
        ),
        responses={200: openapi.Response(description='Successful login',
                                         schema=openapi.Schema(type=openapi.TYPE_OBJECT, properties={
                                             'access_token': openapi.Schema(type=openapi.TYPE_STRING,
                                                                            description='access token'),
                                             'refresh_token': openapi.Schema(type=openapi.TYPE_STRING,
                                                                             description='refresh token')}))},
        tags=['User Authentication'])
    # ---------------------------------------------- USER LOGIN -------------------------------------------------------
    def login(self, request):
        data = request.data
        password = data.get('password')
        phone_number = data.get('phone_number')
        if phone_number is None or password is None:
            return Response({'result': '', 'errors': 'Invalid data', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.filter(phone_number=phone_number).first()
        if not user:
            return Response({'result': '', 'error': 'User does not exist', 'ok': False},
                            status=status.HTTP_404_NOT_FOUND)
        elif user.is_verified is False:
            return Response({'result': '', 'error': 'User not verified or User does not exist', 'ok': False},
                            status=status.HTTP_404_NOT_FOUND)

        elif password is None or check_password(password, user.password) is False:
            return Response({'result': '', "error": "Password is wrong", 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return Response({'result': {'access_token': access_token, 'refresh_token': str(refresh)}, 'ok': True},
                        status=status.HTTP_200_OK)

    # ---------------------------------------------- RESEND CODE -------------------------------------------------------
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'otp_key': openapi.Schema(type=openapi.TYPE_STRING,
                                          description='OTP key received during user creation'),
            },
            required=['otp_key'],
        ),
        responses={200: openapi.Response(description='New otp_key and otp_code resend')},
        tags=['User Authentication']
    )
    def resend(self, request):
        data = request.data
        key = data.get('otp_key')
        if key is None:
            return Response({'result': '', 'error': 'Invalid data', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        old_otp = OTP.objects.filter(otp_key=key, reset=False).first()
        if not old_otp:
            return Response({'result': '', 'error': 'Invalid otp_key', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        elif old_otp.expires_at > timezone.now():
            return Response(
                {'result': '', 'error': 'A verification code has been sent and has not expired', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST)
        else:
            otp_code = random.randint(10000, 99999)
            new_otp = OTP.objects.create(user=old_otp.user, otp_code=otp_code)
            new_otp.expires_at = new_otp.created_at + timedelta(minutes=1)
            new_otp.save()
            message = (
                f' Project: MBG \nuser: {old_otp.user.id} \nphone_number: {old_otp.user.phone_number}'
                f'\ncode: {otp_code} \notp_key: {new_otp.otp_key} '
                f'\nexpires: {new_otp.expires_at}')
            send_notify_telegram(message=message)
            return Response({'result': {"otp_key": new_otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)

    # ---------------------------------------------- AUTH ME -----------------------------------------------------------
    @swagger_auto_schema(
        responses={200: UserGetSerializer()},
        tags=['User Authentication']
    )
    def auth_me(self, request):
        user = request.user
        if user.is_authenticated:
            user = User.objects.filter(id=user.id).first()
            if not user:
                return Response({'result': '', 'error': 'Invalid access_token ', 'ok': False},
                                status=status.HTTP_401_UNAUTHORIZED)

            return Response({'result': UserGetSerializer(user).data, 'ok': True}, status=status.HTTP_200_OK)
        else:
            return Response({'result': '', 'error': 'User not authenticated', 'ok': False},
                            status=status.HTTP_401_UNAUTHORIZED)

    # ---------------------------------------------- USER EDIT ---------------------------------------------------------

    @swagger_auto_schema(
        request_body=UserUpdateSerializer,
        responses={200: UserGetSerializer()},
        tags=['User Authentication']
    )
    def user_edit(self, request):
        user = request.user
        data = request.data
        if user.is_authenticated:
            user = User.objects.filter(id=user.id).first()
            if not user:
                return Response({'result': '', 'error': 'User not found', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            serializer = UserUpdateSerializer(user, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({'result': UserGetSerializer(user).data, 'ok': True}, status=status.HTTP_200_OK)
            else:
                return Response({'result': '', 'error': serializer.errors, 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'result': '', 'error': 'User not authenticated or Invalid access_token', 'ok': False},
                            status=status.HTTP_401_UNAUTHORIZED)


class UserPasswordResetView(ViewSet):

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'phone_number': openapi.Schema(type=openapi.TYPE_STRING, description='User phone number')
            },
            required=['phone_number']
        ),
        responses={200: openapi.Response('User password has been updated')},
        tags=['Password recovery']
    )
    def reset_password(self, request):
        """Reset user password and send new password to user"""
        phone_number = request.data.get('phone_number')

        if phone_number:
            user = User.objects.filter(phone_number=phone_number).first()
            if user:
                new_pass = get_random_string(length=9)
                serializer = UserCreateSerializer(user, data=request.data, context={'password': new_pass}, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    message = (
                        f' Project: MBG \nuser: {user.id} \n'
                        f'phone_number: {user.phone_number} \n'
                        f'Type: Reset password \n'
                        f'New password: {new_pass} \n'
                    )
                    send_notify_telegram(message=message)
                    return Response(
                        data={'result': 'Password sent to user', 'ok': True, }, status=status.HTTP_200_OK)
                return Response(
                    data={'result': '', 'error': serializer.errors, 'ok': False}, status=status.HTTP_400_BAD_REQUEST)
            return Response(data={'result': '', 'errors': 'User not found', 'ok': False},
                            status=status.HTTP_404_NOT_FOUND)
        return Response(data={'result': '', 'errors': 'Phone number not provided', 'ok': False},
                        status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'old_password': openapi.Schema(type=openapi.TYPE_STRING, description='Old password'),
                'new_password': openapi.Schema(type=openapi.TYPE_STRING, description='New password')
            },
            required=['old_password', 'new_password']
        ),
        responses={200: openapi.Response('User password updated')},
        tags=['Password recovery']
    )
    def update_password(self, request):
        data = request.data
        user = request.user
        if not (data.get('new_password') and data.get('old_password')):
            return Response(
                data={'result': '', 'errors': 'Old or new password was not sent', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST)

        if user:
            if user.is_authenticated:
                user = User.objects.filter(id=user.id).first()
                if check_password(data['old_password'], user.password):
                    serializer = UserCreateSerializer(
                        user, data=data, partial=True, context={'password': data['new_password']})
                    if serializer.is_valid():
                        serializer.save()
                        return Response(
                            data={'result': 'User password updated', 'ok': True},
                            status=status.HTTP_200_OK
                        )
                    return Response(
                        data={'result': serializer.data, 'ok': True}, status=status.HTTP_400_BAD_REQUEST
                    )
                return Response(
                    data={'result': '', 'errors': 'The old password is wrong', 'ok': False},
                    status=status.HTTP_404_NOT_FOUND
                )
            return Response(
                data={'result': '', 'error': 'User not authenticated or Invalid access_token', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )
        return Response(
            data={'result': '', 'errors': 'User not found', 'ok': False},
            status=status.HTTP_404_NOT_FOUND
        )

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'old_password': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Old password'
                )
            }
        ),
        responses={200: openapi.Response('User password detected')},
        tags=['Password recovery']
    )
    def check_old_password(self, request):
        user = request.user
        data = request.data

        if not data.get('old_password'):
            return Response(
                data={'result': '', 'errors': 'The old password was not sent', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        if user:
            if user.is_authenticated:
                if check_password(data.get('old_password'), user.password):
                    return Response(data={'result': 'User password detected', 'ok': True}, status=status.HTTP_200_OK)
                return Response(
                    data={'result': '', 'errors': 'User password is incorrect', 'ok': False},
                    status=status.HTTP_400_BAD_REQUEST
                )
            return Response(
                data={'result': '', 'errors': 'User not authenticated or Invalid access_token', 'ok': False},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(
            data={'result': '', 'error': 'User not authenticated or Invalid access_token', 'ok': False},
            status=status.HTTP_400_BAD_REQUEST
        )
