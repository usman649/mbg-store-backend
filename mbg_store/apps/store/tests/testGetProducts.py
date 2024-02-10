from datetime import datetime

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from ..models import Product, Store, Category


class ProductsTest(APITestCase):
    def setUp(self):
        self.store = Store.objects.create(legal_name="Test Store", description="Test Store",
                                          logo='media/store/download_1.jpg')
        self.store.save()
        self.category = Category.objects.create(name='Test Category')
        for i in range(10000):
            self.product = Product.objects.create(name=f"Product {i}", price=i + 50 * 100, amount_type=f'{i + 1} kg',
                                                  description='Product description',
                                                  available=i + 20 * 10,
                                                  store_id=self.store.id, category_id=self.category.id)
            self.product.save()

    def test_get_products(self):
        response = self.client.get(reverse('product-list'), format='json', params={'page': 1000})
        response2 = self.client.get(reverse('product-list'), format='json', params={'page': 100000})
        response3 = self.client.get(reverse('product-list'), format='json', params={'page': 1000})
        print(response.status_code, response2.data, response3.status_code)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


