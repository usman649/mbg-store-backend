from django.db.models import Q

from ..models import Product
from ..serializers import ProductStoreSerializer


def get_store_products(name):
    combined_query = Q()
    for part in name.split():
        combined_query |= Q(name__icontains=part)
    products = Product.objects.filter(combined_query).order_by('discount_price')
    print(combined_query)

    print(products)
    return products
