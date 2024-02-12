import json
import random
from datetime import datetime, timedelta

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from ..models import OrderItem, Product, Store, Category, PromoCode
from ...authentication.models import User


class OrderTest(APITestCase):
    def setUp(self):
        self.store = Store.objects.create(legal_name="Test Store", description="Test Store",
                                          logo='media/store/download_1.jpg')
        self.store.save()
        self.category = Category.objects.create(name='Test Category')
        for i in range(10):
            self.product = Product.objects.create(name=f"Product {i}", price=i + 50 * 100, amount_type=f'{i + 1} kg',
                                                  description='Product description',
                                                  available=i + 20 * 10, discount=random.randint(10, 100),
                                                  store_id=self.store.id, category_id=self.category.id)
            self.product.save()
            self.promocode = PromoCode.objects.create(discount=30, start_date=datetime.now(),
                                                      end_date=datetime.now() + timedelta(days=1))
        self.user = User.objects.create(phone_number='+998901234567', password='root', is_verified=True)
        # self.access_token = self.client.post(reverse('login'), {'phone_number': '+998901234567', 'password': 'root'},
        #                                      format='json')
        self.client.force_authenticate(user=self.user)
        self.data = {
            "type": "D",
            "products": [
                {
                    "product": random.randint(0, 10),
                    "quantity": random.randint(1, 10)
                },
                {
                    "product": random.randint(0, 10),
                    "quantity": random.randint(1, 10)
                }
            ],
        }
        self.invalid_data = {
            "type": "D",
            "products": [
                {
                    "product": random.randint(0, 10)
                },
                {
                    "product": random.randint(0, 10),
                    "quantity": random.randint(1, 10)
                }
            ],
        }

        self.invalid_data2 = {
            "type": "D",
            "products": [
                {
                    "quantity": random.randint(1, 10)
                },
                {
                    "product": random.randint(0, 10),
                    "quantity": random.randint(1, 10)
                }
            ],
        }

    def test_order_creation(self):
        response = self.client.post(reverse('order-create'), format='json', data=self.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(OrderItem.objects.filter(order_id=response.data['result']['id']).count(),
                         len(self.data.get('products')))

    def test_order_creation_invalid_data(self):
        response = self.client.post(reverse('order-create'), format='json', data=self.invalid_data)
        with open('apps/store/tests/quantity_required.json') as f:
            quantity_required_data = json.load(f)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, quantity_required_data)

    def test_order_creation_invalid_data_no_product(self):
        response = self.client.post(reverse('order-create'), format='json', data=self.invalid_data2)
        with open('apps/store/tests/product_required.json') as f:
            product_required_data = json.load(f)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, product_required_data)

    def test_order_creation_no_authenticate(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(reverse('order-create'), format='json', data=self.data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
