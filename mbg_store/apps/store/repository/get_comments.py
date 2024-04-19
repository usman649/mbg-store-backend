from django.core.paginator import Paginator
from django.db.models import Count
from rest_framework import status
from rest_framework.response import Response

from ..models import ProductComment, Product
from ..serializers import CommentSerializer


def get_comments(context, product_id, page=1, size=10):
    comments = ProductComment.objects.filter(product_id=product_id).order_by('-created_at')
    paginator = Paginator(comments, size)
    products = paginator.get_page(page)
    total_elements = comments.aggregate(total_count=Count('id'))['total_count']

    response = {
        "totalElements": total_elements,
        "totalPages": paginator.num_pages,
        "size": size,
        "number": page,
        "numberOfElements": len(products),
        "first": not products.has_previous(),
        "last": not products.has_next(),
        "empty": total_elements == 0,
        "content": CommentSerializer(products, many=True, context=context).data,
        "rating_count": {
            '1': comments.filter(rating__exact=1.0).count(),
            '2': comments.filter(rating__exact=2.0).count(),
            '3': comments.filter(rating__exact=3.0).count(),
            '4': comments.filter(rating__exact=4.0).count(),
            '5': comments.filter(rating__exact=5.0).count() + 1
        }, 'ok': True
    }
    return response
