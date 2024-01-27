from django.db.models import Q
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import Store, Product
from .serializers import StoreSerializer, ProductSerializer, ProductFilterSerializer


class StoreViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: StoreSerializer()},
        tags=['Store']
    )
    def list(self, request):
        stores = Store.objects.all()
        serializer = StoreSerializer(stores, many=True)
        return Response({"result": serializer.data, 'ok': True}, status=status.HTTP_200_OK)


class ProductViewSet(ViewSet):
    def get_queryset(self):
        return Product.objects.filter(is_active=True)

    @swagger_auto_schema(
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def list(self, request):
        serializer = ProductFilterSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        query = serializer.validated_data.get('q')
        if query:
            products = self.get_queryset().filter(
                Q(name__icontains=query) | Q(store__brand_name__icontains=query)
            )
        else:
            products = self.get_queryset()

        serializer = ProductSerializer(products, many=True)
        return Response({"result": serializer.data, 'ok': True, 'count': products.count()}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=ProductFilterSerializer(),
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def filter(self, request):
        serializer = ProductFilterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        filters = {}
        q = serializer.validated_data.get('q')
        if q:
            filters['name__icontains'] = q

        category = serializer.validated_data.get('category')
        if category:
            # products = Product.objects.filter(category_id=)
            filters['category_id'] = category

        min_price = serializer.validated_data.get('min_price')
        max_price = serializer.validated_data.get('max_price')
        if min_price is not None and max_price is not None:
            filters['price__range'] = (min_price, max_price)

        rating = serializer.validated_data.get('rating')
        if rating is not None:
            filters['rating'] = rating

        products = self.get_queryset().filter(**filters)
        print(products)

        products = serializer.filter_products_by_stores(products)

        serializer = ProductSerializer(products, many=True)
        return Response({"result": serializer.data, 'ok': True, 'count': products.count()}, status=status.HTTP_200_OK)
