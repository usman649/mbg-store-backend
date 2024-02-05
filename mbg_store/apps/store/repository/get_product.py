from apps.store.models import Product
from ..serializers import ProductSerializer


def get_product(page_size, context, page=1, **filters):
    offset = (page - 1) * page_size
    query = f"SELECT *,  COUNT(*) OVER() AS total_count FROM store_product LIMIT {page_size} OFFSET {offset};"
    products = Product.objects.filter(**filters).raw(query)
    total_count = getattr(products[0], 'total_count', 0) if products else 0
    response = {
        "totalElements": total_count,
        "totalPages": (total_count + page_size - 1) // page_size,
        "size": page_size,
        "number": page,
        "numberOfElements": len(products),
        "first": page == 1,
        "last": page * page_size >= total_count,
        "empty": total_count == 0,
        "content": ProductSerializer(products, many=True, context=context).data,
    }
    return response
