from apps.authentication.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class RegistrationTest(APITestCase):
    def setUp(self):
        self.phone_number = "+998901234567"
        self.password = "root"
        self.phone_number2 = self.phone_number

    def test_register_unique(self):
        user = User.objects.create(phone_number=self.phone_number2, password=self.password)
        user.save()

        data = {
            "phone_number": self.phone_number,
            'password': self.password
        }
        response = self.client.post(reverse('register'), data, format='json')
        print(response.data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration(self):
        data = {
            "phone_number": self.phone_number,
            "password": self.password
        }
        response = self.client.post(reverse('register'), data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_registration_with_invalid_phone_number(self):
        data = {
            "phone_number": "+888888888888",
            'password': '<PASSWORD>'
        }
        response = self.client.post(reverse('register'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_with_invalid_password(self):
        data = {
            "phone_number": "+998901234567"
        }
        response = self.client.post(reverse('register'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
