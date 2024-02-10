from django.core.paginator import Paginator
from django.db.models import Count

from ..models import Product
from ..serializers import ProductSerializer


def get_product(context, filters=None, page=1, page_size=10):
    if filters is None:
        products_query = Product.objects.all()
    elif type(filters) is dict:
        products_query = Product.objects.filter(**filters)
    else:
        products_query = Product.objects.filter(filters)
    total_count = products_query.aggregate(total_count=Count('id'))['total_count']

    paginator = Paginator(products_query, page_size)
    products = paginator.get_page(page)

    response = {
        "totalElements": total_count,
        "totalPages": paginator.num_pages,
        "size": page_size,
        "number": page,
        "numberOfElements": len(products),
        "first": products.has_previous(),
        "last": products.has_next() and not products.next_page_number(),
        "empty": total_count == 0,
        "content": ProductSerializer(products, many=True, context=context).data,
    }
    return response
