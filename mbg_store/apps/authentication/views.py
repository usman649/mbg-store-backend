from datetime import timedelta
from uuid import uuid4
from rest_framework_simplejwt.exceptions import TokenError

from django.contrib.auth.hashers import check_password
from django.utils import timezone
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from .models import User, OTP, ChangePassword
from .serializers import UserCreateSerializer, UserGetSerializer, UserUpdateSerializer
# from .utils import (
#     _send_notification,
#     _get_user_by_otp_key,
#     _generate_otp_code,
#     _delete_recent_otps,
#     _validate_request_data,
#     _check_max_resend_limit,
#     _check_expired,
#     _validate_reset_password,
#     _check_max_reset_limit,
#     _validate_user_by_phone_numer,
#     _sof_delete,
# )
from .utils import (
    _validate_user_by_phone_numer,
    _check_max_resend_limit,
    _generate_otp,
    _max_resend_limit_delete,
    _send_otp,
    _validate_date_otp,
    _validate_otp_code,
    _get_user_otp_key,
    _delete_otp_all,
    _user_login, _validate_otp_key_resend, _check_otp_not_exper)


# class UserViewSet(ViewSet):
#
#     # ---------------------------------------------- CREATE USER -------------------------------------------------------
#     @swagger_auto_schema(
#         operation_description="Create User",
#         request_body=UserCreateSerializer,
#         responses={201: UserGetSerializer()},
#         tags=['User Authentication']
#     )
#     def create(self, request):
#         data = request.data
#         phone_number = User.objects.filter(phone_number=data.get('phone_number', ''), is_verified=False).first()
#         check_error = _validate_user_by_phone_numer(phone_number=data.get('phone_number', ''))
#         if check_error:
#             return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
#         if phone_number:
#             all_otp = OTP.objects.filter(user_id=phone_number.id)
#             latest_otp = all_otp.order_by('-created_at').first()
#             if len(all_otp) >= 3 and latest_otp.created_at > timezone.now() - timedelta(minutes=1):
#                 return Response(
#                     {'result': '',
#                      'error': f'Maximum resend limit exceeded for the last {latest_otp.created_at + timedelta(hours=12)} hours',
#                      'ok': False},
#                     status=status.HTTP_400_BAD_REQUEST)
#             elif latest_otp and latest_otp.created_at < timezone.now() - timedelta(minutes=1) and len(all_otp) >= 3:
#                 _sof_delete(all_otp)
#             else:
#                 otp_code = _generate_otp_code()
#                 otp = OTP.objects.create(user_id=phone_number.id, otp_code=otp_code)
#                 otp.expires_at = otp.created_at + timedelta(minutes=1)
#                 otp.save()
#                 message = (
#                     f' Project: MBG \nuser: {phone_number.id} \nphone_number: {phone_number.phone_number}\ncode: {otp_code} '
#                     f'\notp_key: {otp.otp_key} '
#                     f'\nexpires: {otp.expires_at}')
#                 _send_notification(message=message)
#                 return Response({'result': {"otp_key": otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
#         serializer = UserCreateSerializer(data=data)
#         if serializer.is_valid():
#             user = serializer.save()
#             otp_code = _generate_otp_code()
#             otp = OTP.objects.create(user=user, otp_code=otp_code)
#             otp.expires_at = otp.created_at + timedelta(minutes=1)
#             otp.save()
#             message = (
#                 f' Project: MBG \nuser: {user.id} \nphone_number: {user.phone_number}\ncode: {otp_code} '
#                 f'\notp_key: {otp.otp_key} '
#                 f'\nexpires: {otp.expires_at}')
#             _send_notification(message=message)
#             return Response({'result': {"otp_key": otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
#         else:
#             return Response({'result': "", 'error': serializer.errors, 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#     # ---------------------------------------------- USER VERIFY -------------------------------------------------------
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={
#                 'otp_key': openapi.Schema(type=openapi.TYPE_STRING,
#                                           description='OTP key received during user creation'),
#                 'otp_code': openapi.Schema(type=openapi.TYPE_STRING,
#                                            description='OTP code received during user creation'),
#             },
#             required=['otp_key', 'otp_code'],
#         ),
#         responses={200: openapi.Response('User verified')},
#         tags=['User Authentication']
#     )
#     def verify_token(self, request):
#         data = request.data
#         otp_code = data.get('otp_code')
#         otp_key = data.get('otp_key')
#         if otp_code is None or otp_key is None:
#             return Response({'result': '', "error": "Invalid data", 'ok': False}, status.HTTP_400_BAD_REQUEST)
#         otp = OTP.objects.filter(otp_key=otp_key, reset=False, request_count=0).first()
#         if otp:
#             otp.request_count += 1
#             otp.save(update_fields=['request_count'])
#         if not otp:
#             return Response({'result': "", 'error': 'Invalid OtpKey', 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#         elif otp.expires_at < timezone.now():
#             return Response({'result': '', 'error': 'Expired OtpKey', 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         elif otp.otp_code != otp_code:
#             return Response({'result': "", 'error': 'Invalid OtpCode', 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         elif otp.expires_at > timezone.now() and otp.otp_code == otp_code:
#             user = _get_user_by_otp_key(otp_key)
#             if not user:
#                 return Response({'result': "", 'error': 'User does not exist', 'ok': False},
#                                 status=status.HTTP_400_BAD_REQUEST)
#             else:
#                 _delete_recent_otps(user.id)
#                 user.is_verified = True
#                 user.save(update_fields=['is_verified'])
#                 otp.deleted()
#                 message = f' Project: MBG \nuser: {user.id} \nDetail: User verified'
#                 _send_notification(message=message)
#                 return Response({'result': 'User verified', 'ok': True}, status=status.HTTP_200_OK)
#
#     # ---------------------------------------------- USER LOGIN -------------------------------------------------------
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={'phone_number': openapi.Schema(type=openapi.TYPE_STRING, description='User phone number'),
#                         'password': openapi.Schema(type=openapi.TYPE_STRING, description='User password'), },
#             required=['phone_number', 'password'],
#         ),
#         responses={200: openapi.Response(description='Successful login',
#                                          schema=openapi.Schema(type=openapi.TYPE_OBJECT, properties={
#                                              'access_token': openapi.Schema(type=openapi.TYPE_STRING,
#                                                                             description='access token'),
#                                              'refresh_token': openapi.Schema(type=openapi.TYPE_STRING,
#                                                                              description='refresh token')}))},
#         tags=['User Authentication'])
#     def login(self, request):
#         data = request.data
#         password = data.get('password')
#         phone_number = data.get('phone_number')
#         if phone_number is None or password is None:
#             return Response({'result': '', 'error': 'Invalid data', 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#         user = User.objects.filter(phone_number=phone_number).first()
#         if not user:
#             return Response({'result': '', 'error': 'User does not exist', 'ok': False},
#                             status=status.HTTP_404_NOT_FOUND)
#         elif user.is_verified is False:
#             return Response({'result': '', 'error': 'User not verified or User does not exist', 'ok': False},
#                             status=status.HTTP_404_NOT_FOUND)
#
#         elif password is None or check_password(password, user.password) is False:
#             return Response({'result': '', "error": "Password is wrong", 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         refresh = RefreshToken.for_user(user)
#         access_token = str(refresh.access_token)
#         return Response({'result': {'access_token': access_token, 'refresh_token': str(refresh)}, 'ok': True},
#                         status=status.HTTP_200_OK)
#
#     # ---------------------------------------------- RESEND CODE -------------------------------------------------------
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={
#                 'otp_key': openapi.Schema(type=openapi.TYPE_STRING,
#                                           description='OTP key received during user creation'),
#             },
#             required=['otp_key'],
#         ),
#         responses={200: openapi.Response(description='New otp_key and otp_code resend')},
#         tags=['User Authentication']
#     )
#     def resend(self, request):
#         data = request.data
#         validation_result = _validate_request_data(data)
#         if isinstance(validation_result, dict):
#             return Response(validation_result, status=status.HTTP_400_BAD_REQUEST)
#         key, user = validation_result
#         resent_otps = OTP.objects.filter(user_id=user.id, reset=False)
#         reset_password = OTP.objects.filter(user_id=user.id, reset=True)
#         if (resent_otps and resent_otps.order_by('-created_at').first().otp_key != key) or (
#                 reset_password and reset_password.order_by('-created_at').first().otp_key != key):
#             return Response(
#                 {'result': '', 'error': 'A verification code has been sent and has not expired', 'ok': False},
#                 status=status.HTTP_400_BAD_REQUEST)
#         max_resend_limit_error = _check_max_resend_limit(resent_otps, reset_password)
#         if max_resend_limit_error:
#             return Response(max_resend_limit_error, status=status.HTTP_400_BAD_REQUEST)
#
#         expired_error = _check_expired(resent_otps, reset_password)
#         if expired_error:
#             return Response(expired_error, status=status.HTTP_400_BAD_REQUEST)
#
#         if resent_otps.first():
#             otp_code = _generate_otp_code()
#             new_otp = OTP.objects.create(user=user, otp_code=otp_code)
#             new_otp.expires_at = new_otp.created_at + timedelta(minutes=1)
#             new_otp.save()
#
#             message = (f' Project: MBG \nuser: {user.id} \nphone_number: {resent_otps.first().user.phone_number}'
#                        f'\ncode: {otp_code} \notp_key: {new_otp.otp_key} '
#                        f'\nexpires: {new_otp.expires_at}')
#             _send_notification(message=message)
#             if resent_otps.exists() and len(resent_otps) >= 3 and resent_otps.order_by(
#                     '-created_at').first().created_at > timezone.now() - timedelta(minutes=1):
#                 _sof_delete(resent_otps.exclude(id=new_otp.id))
#
#             return Response({'result': {"otp_key": new_otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
#         elif reset_password.first():
#             otp_code = _generate_otp_code()
#             new_reset_password_otp = OTP.objects.create(user=user, otp_code=otp_code, reset=True)
#             new_reset_password_otp.expires_at = new_reset_password_otp.created_at + timedelta(minutes=2)
#             new_reset_password_otp.save()
#             message = (
#                 f' Project: MBG \nuser: {user.id} \n'
#                 f'phone_number: {user.phone_number}\n'
#                 f'code: {otp_code}\n'
#                 f'type: Reset'
#                 f'\notp_key: {new_reset_password_otp.otp_key} '
#                 f'\nexpires: {new_reset_password_otp.expires_at}')
#             _send_notification(message)
#             if reset_password and len(reset_password) >= 3 and reset_password.order_by(
#                     '-created_at').first().created_at > timezone.now() - timedelta(minutes=1):
#                 _sof_delete(reset_password.exclude(id=new_reset_password_otp.id))
#
#             return Response({'result': {"otp_key": new_reset_password_otp.otp_key}, 'ok': True},
#                             status=status.HTTP_201_CREATED)
#         else:
#             return Response({'result': '', 'error': 'No OTPs found', 'ok': False},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#     # ---------------------------------------------- AUTH ME -----------------------------------------------------------
#     @swagger_auto_schema(
#         responses={200: UserGetSerializer()},
#         tags=['User Authentication']
#     )
#     def auth_me(self, request):
#         user = request.user
#         if user.is_authenticated:
#             user = User.objects.filter(id=user.id).first()
#             if not user:
#                 return Response({'result': '', 'error': 'Invalid access_token ', 'ok': False},
#                                 status=status.HTTP_401_UNAUTHORIZED)
#
#             return Response({'result': UserGetSerializer(user).data, 'ok': True}, status=status.HTTP_200_OK)
#         else:
#             return Response({'result': '', 'error': 'User not authenticated', 'ok': False},
#                             status=status.HTTP_401_UNAUTHORIZED)
#
#     # ---------------------------------------------- USER EDIT ---------------------------------------------------------
#
#     @swagger_auto_schema(
#         request_body=UserUpdateSerializer,
#         responses={200: UserGetSerializer()},
#         tags=['User Authentication']
#     )
#     def user_edit(self, request):
#         user = request.user
#         data = request.data
#         if user.is_authenticated:
#             user = User.objects.filter(id=user.id).first()
#             if not user:
#                 return Response({'result': '', 'error': 'User not found', 'ok': False},
#                                 status=status.HTTP_400_BAD_REQUEST)
#             serializer = UserUpdateSerializer(user, data=data, partial=True)
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response({'result': UserGetSerializer(user).data, 'ok': True}, status=status.HTTP_200_OK)
#             else:
#                 return Response({'result': '', 'error': serializer.errors, 'ok': False},
#                                 status=status.HTTP_400_BAD_REQUEST)
#         else:
#             return Response({'result': '', 'error': 'User not authenticated or Invalid access_token', 'ok': False},
#                             status=status.HTTP_401_UNAUTHORIZED)
#
#
# class UserPasswordResetView(ViewSet):
#
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={
#                 'phone_number': openapi.Schema(type=openapi.TYPE_STRING, description='User phone number')
#             },
#             required=['phone_number']
#         ),
#         responses={200: openapi.Response('User password has been updated')},
#         tags=['User Authentication']
#     )
#     def reset_password(self, request):
#         """Reset user password and send new password to user"""
#         phone_number = request.data.get('phone_number', '')
#
#         if phone_number:
#             user = User.objects.filter(phone_number=phone_number, is_verified=True).first()
#             if user:
#                 otps = OTP.objects.filter(user=user, reset=True)
#                 max_resend_limit_error = _check_max_reset_limit(otps)
#                 if max_resend_limit_error:
#                     return Response(max_resend_limit_error, status=status.HTTP_400_BAD_REQUEST)
#                 otp_code = _generate_otp_code()
#                 reset_password_otp = OTP.objects.create(user=user, otp_code=otp_code, reset=True)
#                 expires_at = reset_password_otp.created_at + timedelta(minutes=1)
#                 reset_password_otp.expires_at = expires_at
#                 reset_password_otp.save()
#                 message = (
#                     f' Project: MBG \nuser: {user.id} \n'
#                     f'phone_number: {user.phone_number}\n'
#                     f'code: {otp_code}\n'
#                     f'type: Reset'
#                     f'\notp_key: {reset_password_otp.otp_key} '
#                     f'\nexpires: {reset_password_otp.expires_at}')
#                 _send_notification(message=message)
#                 if otps and len(otps) >= 3 and otps.order_by(
#                         '-created_at').first().created_at > timezone.now() - timedelta(minutes=1):
#                     _sof_delete(otps.exclude(id=reset_password_otp.id))
#                 return Response({'result': {"otp_key": reset_password_otp.otp_key}, 'ok': True},
#                                 status=status.HTTP_200_OK)
#             return Response({'result': '', "error": "User not found", 'ok': False},
#                             status=status.HTTP_404_NOT_FOUND)
#         return Response({'result': '', "error": "Invalid phone number", 'ok': False},
#                         status=status.HTTP_400_BAD_REQUEST)
#
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={
#                 'otp_key': openapi.Schema(type=openapi.TYPE_STRING,
#                                           description='OTP key received during user password change'),
#                 'otp_code': openapi.Schema(type=openapi.TYPE_STRING,
#                                            description='OTP code received during user password change'),
#             },
#             required=['otp_key', 'otp_code'],
#         ),
#         responses={200: openapi.Response('token')},
#         tags=['User Authentication']
#     )
#     def reset_verify_token(self, request):
#         data = request.data
#         otp_code = data.get('otp_code')
#         otp_key = data.get('otp_key')
#         if otp_code is None or otp_key is None:
#             return Response({'result': '', "error": "Invalid data", 'ok': False}, status.HTTP_400_BAD_REQUEST)
#         otp = OTP.objects.filter(otp_key=otp_key, reset=True, request_count=0).first()
#         if otp:
#             otp.request_count += 1
#             otp.save(update_fields=['request_count'])
#         expired_error = _validate_reset_password(otp, otp_code, otp_key)
#         if expired_error:
#             return Response(expired_error, status=status.HTTP_400_BAD_REQUEST)
#         else:
#             _delete_recent_otps(otp.user.id)
#             token = ChangePassword.objects.create(user_id=otp.user.id)
#             expires_at = token.created_at + timedelta(minutes=2)
#             token.expires_at = expires_at
#             token.save()
#             return Response({'result': token.confirmed_key, 'ok': True}, status=status.HTTP_200_OK)
#
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={
#                 'new_password': openapi.Schema(type=openapi.TYPE_STRING, description='New password')
#             },
#             required=['new_password']
#         ),
#         responses={200: openapi.Response('User password updated')},
#         tags=['User Authentication']
#     )
#     def change_password(self, request, token: uuid4):
#         data = request.data
#         change = ChangePassword.objects.filter(confirmed_key=token).first()
#         if not change:
#             return Response({'result': "", 'error': 'Not Found'}, status=status.HTTP_404_NOT_FOUND)
#         elif change.expires_at < timezone.now():
#             return Response({'result': "", 'error': 'Expired Token'}, status=status.HTTP_401_UNAUTHORIZED)
#         else:
#             user = User.objects.filter(id=change.user_id).first()
#             serializer = UserCreateSerializer(
#                 user, data=data, partial=True, context={'password': data['new_password']})
#             if serializer.is_valid():
#                 serializer.save()
#                 change.deleted()
#                 return Response({'result': 'User password updated', 'ok': True}, status=status.HTTP_200_OK)
#             else:
#                 return Response({'result': '', 'error': serializer.errors, 'ok': False},
#                                 status=status.HTTP_400_BAD_REQUEST)
#
#
# class TokenRefreshView(TokenRefreshView):
#     permission_classes = [AllowAny]
#
#     @swagger_auto_schema(
#         request_body=openapi.Schema(
#             type=openapi.TYPE_OBJECT,
#             properties={
#                 'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh Token')
#             },
#             required=['refresh']
#         ),
#         responses={200: openapi.Response(description='Successful login',
#                                          schema=openapi.Schema(type=openapi.TYPE_OBJECT, properties={
#                                              'access_token': openapi.Schema(type=openapi.TYPE_STRING,
#                                                                             description='access token'),
#                                              'refresh_token': openapi.Schema(type=openapi.TYPE_STRING,
#                                                                              description='refresh token')}))},
#         tags=['Authorization Token Refresh']
#     )
#     def post(self, request, *args, **kwargs):
#         refresh_token = request.data.get('refresh')
#
#         if refresh_token:
#             try:
#                 refresh_token = RefreshToken(refresh_token)
#                 user = User.objects.filter(id=refresh_token.payload['user_id']).first()
#                 refresh_token_new = RefreshToken.for_user(user)
#
#                 return Response(
#                     {'result': {'access_token': str(refresh_token_new.access_token),
#                                 'refresh_token': str(refresh_token_new)}, 'ok': True},
#                     status=status.HTTP_200_OK)
#             except Exception as e:
#                 pass
#                 return Response({'error': 'Invalid refresh token', 'ok': False},
#                                 status=status.HTTP_401_UNAUTHORIZED)
#
#         return Response({'error': 'Refresh token is required', 'ok': False},
#                         status=status.HTTP_400_BAD_REQUEST)
#

class UserViewSet(ViewSet):
    @swagger_auto_schema(
        operation_description="Create User",
        operation_summary="Create User",
        request_body=UserCreateSerializer,
        responses={201: UserGetSerializer()},
        tags=['User Authentication']
    )
    def create(self, request):
        phone_number = request.data.get('phone_number', '')
        user = User.objects.filter(phone_number=phone_number, is_verified=False).first()

        check_error = _validate_user_by_phone_numer(phone_number)
        if check_error:
            return Response(check_error, status=status.HTTP_400_BAD_REQUEST)

        if user:
            all_otp = OTP.objects.filter(user=user)
            check_error = _check_max_resend_limit(all_otp)
            if check_error:
                return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
            otp = _generate_otp(user.id)
            _max_resend_limit_delete(all_otp, new_otp=otp['otp_key'])
        else:
            serializer = UserCreateSerializer(data=request.data)
            if serializer.is_valid():
                user = serializer.save()
                otp = _generate_otp(user.id)
            else:
                return Response({'result': '', 'error': serializer.errors, "ok": False},
                                status=status.HTTP_400_BAD_REQUEST)

        _send_otp(user_id=user.id, phone_number=user.phone_number, otp_code=otp['otp_code'],
                  otp_key=otp['otp_key'], expires_at=otp['expires_at'], type=otp['type'])
        return Response({'result': {"otp_key": otp['otp_key']}, 'ok': True}, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        operation_description="Authenticate User",
        operation_summary='Auth me',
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

    @swagger_auto_schema(
        operation_description="User Login",
        operation_summary='User login',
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
    def login(self, request):
        check_error = _user_login(request.data)
        if isinstance(check_error, dict) and 'error' in check_error:
            return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
        refresh = RefreshToken.for_user(check_error)
        access_token = str(refresh.access_token)
        return Response({'result': {'access_token': access_token, 'refresh_token': str(refresh)}, 'ok': True},
                        status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description='Reset Password',
        operation_summary='Reset Password',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'phone_number': openapi.Schema(type=openapi.TYPE_STRING, description='User phone number')
            },
            required=['phone_number']
        ),
        responses={200: openapi.Response(description='Successful login',
                                         schema=openapi.Schema(type=openapi.TYPE_OBJECT, properties={
                                             'access_token': openapi.Schema(type=openapi.TYPE_STRING,
                                                                            description='access token'),
                                             'refresh_token': openapi.Schema(type=openapi.TYPE_STRING,
                                                                             description='refresh token')}))},
        tags=['User Authentication']
    )
    def reset_password(self, request):
        data = request.data
        user = User.objects.filter(phone_number=data.get('phone_number', '')).first()
        # assert user is not None, BadRe('')
        if not user:
            return Response({'result': '', 'error': 'User does not exist'}, status=status.HTTP_400_BAD_REQUEST)
        all_otp = OTP.objects.filter(user_id=user.id)
        check_error = _check_max_resend_limit(all_otp)
        if isinstance(check_error, dict) and 'error' in check_error:
            return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
        check_error = _check_otp_not_exper(all_otp)
        if check_error:
            return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
        otp = _generate_otp(user.id, reset=True)
        _max_resend_limit_delete(all_otp, new_otp=otp['otp_key'])
        _send_otp(user_id=user.id, expires_at=otp['expires_at'], type=otp['type'], phone_number=user.phone_number,
                  otp_code=otp['otp_code'], otp_key=otp['otp_key'])
        return Response({'result': {"otp_key": otp['otp_key']}, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description='Update User',
        operation_summary='Update User',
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

    @swagger_auto_schema(
        operation_description='Change Password',
        operation_summary='Change Password',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'new_password': openapi.Schema(type=openapi.TYPE_STRING, description='New password')
            },
            required=['new_password']
        ),
        responses={200: openapi.Response('User password updated')},
        tags=['User Authentication']
    )
    def change_password(self, request, token: uuid4):
        change = ChangePassword.objects.filter(confirmed_key=token).first()
        if not change:
            return Response({'result': "", 'error': 'Not Found'}, status=status.HTTP_404_NOT_FOUND)
        elif change.expires_at < timezone.now():
            return Response({'result': "", 'error': 'Expired Token'}, status=status.HTTP_401_UNAUTHORIZED)

        user = User.objects.filter(id=change.user_id).first()
        serializer = UserCreateSerializer(
            user, data=request.data, partial=True, context={'password': request.data.get('new_password')}
        )
        if serializer.is_valid():
            serializer.save()
            change.deleted()
            return Response({'result': 'User password updated', 'ok': True}, status=status.HTTP_200_OK)
        else:
            return Response({'result': '', 'error': serializer.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)


class OtpViewSet(ViewSet):
    @swagger_auto_schema(
        operation_description='Verify OTP',
        operation_summary='Verify OTP',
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
    def verify(self, request):
        data = request.data
        check_error = _validate_date_otp(data)
        if isinstance(check_error, dict) and 'error' not in check_error:
            validate_otp = _validate_otp_code(check_error.get('otp_code'), check_error.get('otp_key'))
            if isinstance(validate_otp, dict) and 'error' in validate_otp:
                return Response(validate_otp, status=status.HTTP_400_BAD_REQUEST)
            user = _get_user_otp_key(check_error.get('otp_key'))

            if isinstance(user, dict):
                return Response(user, status=status.HTTP_400_BAD_REQUEST)
            user.is_verified = True
            user.save(update_fields=['is_verified'])
            _delete_otp_all(user.id)
            return Response({'result': 'User verified', 'ok': True}, status=status.HTTP_200_OK)
        return Response(check_error, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="OTP verification to reset password",
        operation_description="OTP verification to reset password",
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
    def reset_password_verify(self, request):
        check_error_data = _validate_date_otp(request.data)
        if isinstance(check_error_data, dict) and 'error' in check_error_data:
            return Response(check_error_data, status=status.HTTP_400_BAD_REQUEST)
        check_error = _validate_otp_code(check_error_data.get('otp_code'), check_error_data.get('otp_key'), reset=True)
        if isinstance(check_error, dict) and 'error' in check_error:
            return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
        token = ChangePassword.objects.create(user_id=check_error.user.id)
        expires_at = token.created_at + timedelta(minutes=2)
        token.expires_at = expires_at
        token.save()
        _delete_otp_all(check_error.user.id)
        return Response({'result': token.confirmed_key, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Resend Otp',
        operation_description='Resend Otp',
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
        otp_key = request.data.get('otp_key')
        if not otp_key:
            return Response({'result': '', 'error': 'OTP key is missing', 'ok': True},
                            status=status.HTTP_400_BAD_REQUEST)
        check_error = _validate_otp_key_resend(otp_key)
        if isinstance(check_error, dict):
            return Response(check_error, status=status.HTTP_400_BAD_REQUEST)
        return Response({'result': {"otp_key": check_error}, 'ok': True}, status=status.HTTP_200_OK)


class TokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Token refresh",
        operation_description="Token refresh",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh Token')
            },
            required=['refresh']
        ),
        responses={200: openapi.Response(description='Successful login',
                                         schema=openapi.Schema(type=openapi.TYPE_OBJECT, properties={
                                             'access_token': openapi.Schema(type=openapi.TYPE_STRING,
                                                                            description='access token'),
                                             'refresh_token': openapi.Schema(type=openapi.TYPE_STRING,
                                                                             description='refresh token')}))},
        tags=['Authorization Token Refresh']
    )
    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh')

        if not refresh_token:
            return Response({'error': 'Refresh token is required', 'ok': False}, status=status.HTTP_400_BAD_REQUEST)

        try:
            refresh_token_obj = RefreshToken(refresh_token)
            user_id = refresh_token_obj.payload.get('user_id')
            if user_id:
                user = User.objects.filter(id=user_id).first()
                if user:
                    refresh_token_new = RefreshToken.for_user(user)
                    return Response(
                        {'result': {'access_token': str(refresh_token_new.access_token),
                                    'refresh_token': str(refresh_token_new)}, 'ok': True},
                        status=status.HTTP_200_OK)
            raise TokenError('Invalid refresh token')
        except TokenError as e:
            return Response({'error': str(e), 'ok': False}, status=status.HTTP_401_UNAUTHORIZED)
