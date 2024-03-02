import time
from datetime import timedelta

from ..models import User, OTP
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class VerificationTest(APITestCase):
    def setUp(self):
        self.phone_number = "+998901234567"
        self.password = "root"
        self.user = User.objects.create(phone_number=self.phone_number, password=self.password)
        self.otp = OTP.objects.create(user=self.user)
        self.otp.expires_at = self.otp.created_at + timedelta(minutes=3)
        self.otp.save()

    def test_resend_otp(self):
        url = reverse('resend')
        otp = OTP.objects.get(user=self.user)
        otp.expires_at -= timedelta(minutes=3)
        otp.save(update_fields=['expires_at'])
        response = self.client.post(url, data={'otp_key': otp.otp_key}, format='json')
        print(response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_resend_otp_expired(self):
        url = reverse('resend')
        otp = OTP.objects.get(user=self.user)
        response = self.client.post(url, data={'otp_key': otp.otp_key}, format='json')
        print(response.data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


