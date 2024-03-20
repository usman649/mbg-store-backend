from django.core.paginator import Paginator
from django.db.models import Count

from ..models import Product
from ..serializers import FilterProductSerializer

SORT_MAP = {
    'popular': '-number_of_sales',
    'cheap': 'discount_price',
    'expensive': '-discount_price',
    'highRate': '-rating',
}


def get_product(context, sort=None, filters=None, page=1, page_size=10):
    order_by = SORT_MAP.get(sort, '-number_of_sales')
    if filters is None:
        products_query = Product.objects.filter(is_active=True).order_by(order_by)
    elif type(filters) is dict:
        products_query = Product.objects.filter(**filters).order_by(order_by).distinct()
    else:
        products_query = Product.objects.filter(filters).order_by(order_by)
    total_count = products_query.aggregate(total_count=Count('id'))['total_count']

    paginator = Paginator(products_query, page_size)
    products = paginator.get_page(page)

    response = {
        "totalElements": total_count,
        "totalPages": paginator.num_pages,
        "size": page_size,
        "number": page,
        "numberOfElements": len(products),
        "first": not products.has_previous(),
        "last": not products.has_next(),
        "empty": total_count == 0,
        "content": FilterProductSerializer(products, many=True, context=context).data,
    }
    return response
