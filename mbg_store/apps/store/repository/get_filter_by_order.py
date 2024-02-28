from django.db.models import Count

from ..models import Product, Order


def get_filter_by_order(pk):
    related_products = Product.objects.filter(
        orderitem__order__in=Order.objects.filter(orderitem__product_id=pk)
    ).exclude(pk=pk).annotate(order_count=Count('orderitem')).order_by('-order_count')[:5]

    return related_products
