from django.core.paginator import Paginator
from django.db.models import Count

from ..models import Product
from ..serializers import ProductSerializer


# def get_product(page_size, context, filters, page=1):
#     offset = (page - 1) * page_size
#     query = f"SELECT * COUNT(*) OVER() AS total_count FROM store_product LIMIT {page_size} OFFSET {offset};"
#     # products = Product.objects.filter(**filters)
#     products = Product.objects.raw(query).filter(**filters)
#     # products = products.raw(query)
#     print("QUERI", products.query)
#     print("Filter", filters)
#
#     total_count = getattr(products[0], 'total_count', 0) if products else 0
#     response = {
#         "totalElements": total_count,
#         "totalPages": (total_count + page_size - 1) // page_size,
#         "size": page_size,
#         "number": page,
#         "numberOfElements": len(products),
#         "first": page == 1,
#         "last": page * page_size >= total_count,
#         "empty": total_count == 0,
#         "content": ProductSerializer(products, many=True, context=context).data,
#     }
#     return response
# def get_product(page_size, context, page=1, **filters):
#     print("Filters:", filters)  # Print filters to debug
#     offset = (page - 1) * page_size
#     query = f"SELECT *,  COUNT(*) OVER() AS total_count FROM store_product WHERE 1=1"  # Start query with 1=1 to always include WHERE keyword
#     for key, value in filters.items():
#         query += f" AND {key} = %s"  # Adjust this to the appropriate SQL syntax for your database backend
#     query += f" LIMIT {page_size} OFFSET {offset};"
#     print("SQL Query:", query)  # Print SQL query to debug
#     products = Product.objects.raw(query)
#     total_count = getattr(products[0], 'total_count', 0) if products else 0
#     response = {
#         "totalElements": total_count,
#         "totalPages": (total_count + page_size - 1) // page_size,
#         "size": page_size,
#         "number": page,
#         "numberOfElements": len(products),
#         "first": page == 1,
#         "last": page * page_size >= total_count,
#         "empty": total_count == 0,
#         "content": ProductSerializer(products, many=True, context=context).data,
#     }
#     return response


def get_product(context, filters=None, page=1, page_size=100):
    if filters is None:
        products_query = Product.objects.all()
    else:
        products_query = Product.objects.filter(**filters)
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
