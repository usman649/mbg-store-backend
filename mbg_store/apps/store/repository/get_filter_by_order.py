from django.db.models import Count

from ..models import Product, Order
from ..serializers import ProductSerializer


def get_filter_by_order(pk):
    product = Product.objects.filter(pk=pk).first()

    related_products = Product.objects.filter(
        orderitem__order__in=Order.objects.filter(orderitem__product=product)
    ).exclude(pk=pk).annotate(order_count=Count('orderitem')).order_by('-order_count')[:5]

    return ProductSerializer(related_products, many=True).data
