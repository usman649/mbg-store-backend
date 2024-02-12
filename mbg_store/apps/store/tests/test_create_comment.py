import json
from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from apps.authentication.models import User


class TestCreateComment(APITestCase):
    def setUp(self):
        self.user = User.objects.create(full_name='username', phone_number='+98949170242', gender='M',
                                        password='password')
        self.client.force_authenticate(user=self.user)
        self.comment = {
            "product_id": 1,
            "rating": 0,
            "comment": "string",
            "images": [
                "mbg_store/media/comment_images/Screenshot_from_2023-08-01_20-27-57.png",
                "mbg_store/media/comment_images/Screenshot_from_2023-08-01_20-27-57.png"
            ]
        }

        self.comment_invalid = {
            "product_id": 1,
            "rating": 0,
            "comment": "string",
            "images": [
                "mbg_store/media/comment_images/Screenshot_from_2023-08-01_20-27-57.png",
                "mbg_store/media/comment_images/Screenshot_from_2023-08-01_20-27-57.png"
            ]
        }

    def test_create_comment(self):
        result = self.client.post(
            path=reverse('create_comment'),
            data=json.dumps(self.comment),
            content_type='multipart/form-data'
        )
        print(result.status_code)
        # self.assertEqual(result.status_code, status.HTTP_201_CREATED)

    def test_create_comment_invalid_data(self):
        result = self.client.post(
            path=reverse('create_comment'),
            data=json.dumps(self.comment_invalid),
            content_type='multipart/form-data'
        )
        print("2: ", result.status_code)
        self.assertEqual(result.status_code, status.HTTP_201_CREATED)
