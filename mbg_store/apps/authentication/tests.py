# from django.test import TestCase
# from rest_framework import status
# from rest_framework.test import APITestCase
# from django.urls import reverse
#
#
# class RegistrationTest(APITestCase):
#     def test_registration(self):
#         data = {
#             'phone_number': '+998901234567',
#             'password1': 'root'
#         }
#         response = self.client.post(reverse('register'), data)
#         print(response.data)
#         import pdb
#         pdb.set_trace()
#         self.assertEqual(response.status_code, status.HTTP_201_CREATED)
