from django.contrib.auth.hashers import make_password
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.authentication.models import User


class LoginTest(APITestCase):
    def setUp(self):
        self.phone_number = "+998901234567"
        self.password = "root"
        self.user = User.objects.create(phone_number=self.phone_number, password=make_password(self.password),
                                        is_verified=True)
        self.user.save()

    def test_login(self):
        data = {
            "phone_number": self.phone_number,
            'password': self.password
        }
        response = self.client.post(reverse('login'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_invalid_login(self):
        data = {}
        response = self.client.post(reverse('login'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_by_password_error_login(self):
        data = {
            "phone_number": self.phone_number,
            'password': "<PASSWORD>"
        }
        response = self.client.post(reverse('login'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Password is wrong')

    def test_by_phone_number_error_login(self):
        data = {
            "phone_number": '+998901234576',
            'password': self.password
        }
        response = self.client.post(reverse('login'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'User does not exist')
