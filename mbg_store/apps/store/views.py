from django.db.models import Q
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from .utels.check_promocode import price_with_discount_promocode
from .models import Store, Product
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from .serializers import StoreSerializer, ProductSerializer, ProductFilterSerializer


class StoreViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: StoreSerializer()},
        tags=['Store']
    )
    def list(self, request):
        stores = Store.objects.all()
        serializer = StoreSerializer(stores, many=True, context={'request': request})
        return Response({"result": serializer.data, 'ok': True}, status=status.HTTP_200_OK)


class ProductViewSet(ViewSet):
    def get_queryset(self):
        return Product.objects.filter(is_active=True, available__gt=0)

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
            filters['category_id'] = category

        min_price = serializer.validated_data.get('min_price')
        max_price = serializer.validated_data.get('max_price')
        if min_price is not None and max_price is not None:
            filters['price__range'] = (min_price, max_price)

        rating = serializer.validated_data.get('rating')
        if rating is not None:
            filters['rating__gte'] = rating

        discount = serializer.validated_data.get('discount')
        if discount is not None:
            filters['discount__gte'] = discount

        free_shipping = serializer.validated_data.get('free_shipping')
        if free_shipping is not None:
            filters['free_shipping'] = free_shipping

        pickup = serializer.validated_data.get('pickup')
        if pickup is not None:
            filters['pickup'] = serializer.validated_data.get('pickup')

        around_the_clock = serializer.validated_data.get('around_the_clock')
        if around_the_clock is not None:
            filters['store__around_the_clock'] = serializer.validated_data.get('around_the_clock')

        products = self.get_queryset().filter(**filters)

        products = serializer.filter_products_by_stores(products)

        serializer = ProductSerializer(products, many=True, context={'request': request})
        return Response({"result": serializer.data, 'ok': True, 'count': products.count()}, status=status.HTTP_200_OK)


class CheckPromoCodeView(ViewSet):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'promo_code': openapi.Schema(type=openapi.TYPE_STRING,
                                          description='Promo code for the'),
            },
            required=['promo_code'],
        ),
        responses={200: openapi.Response(description='Active promo code')},
        tags=['Product']
    )
    def check_promo_code(self, request):
        promo_code = request.data.get('promo_code')
        if promo_code is not None:
            promo_code = price_with_discount_promocode(promo_code)
            if not promo_code['ok']:
                return Response({'result': '', 'error': promo_code['response'], 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'result': 'Active promo code', 'ok': True}, status=status.HTTP_200_OK)
