from django.db.models import Q, F
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import Store, Product, OrderItem, Order, CommentImage, Category
from .repository.get_comments import get_comments
from .repository.get_popular_products import get_popular_products
from .repository.get_product import get_product
from .repository.get_product_by_discount import get_product_by_discount
from .serializers import (
    StoreSerializer,
    ProductSerializer,
    ProductDetailSerializer,
    ProductFilterSerializer,
    OrderSerializer,
    CommentSerializer,
    CreatedOrderSerializer,
    CommentCreateSerializer,
    CategorySerializer,
    OrderDetailSerializer,
    PromoCodeSerializer, StoreRetrieveSerializer,
)
from .shipping.models import ShippingAddress
from .utils import price_with_discount_promocode, haversine


class CategoryViewSet(viewsets.ViewSet):

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('q', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
        ],
        responses={200: CategorySerializer(many=True)},
        tags=['Category']
    )
    def get_all_categories(self, request):
        query = request.GET.get('q')
        size = request.GET.get('size')
        if size is not None:
            try:
                size = int(size)
                if size <= 0:
                    return Response({'result': '', 'error': 'Size should be greater than 0', 'ok': False},
                                    status=status.HTTP_400_BAD_REQUEST)
            except ValueError:
                return Response({'result': '', 'error': 'Size should be an integer', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
        if query == 'popular':
            if size is not None:
                categories = Category.objects.filter(is_popular=True)[:int(size)]
            else:
                categories = Category.objects.filter(is_popular=False)
        else:
            if size is not None:
                categories = Category.objects.all()[:int(size)]
            else:
                categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True, context={'request': request})
        return Response({'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK)


class StoreViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: StoreSerializer()},
        tags=['Store']
    )
    def list(self, request):
        stores = Store.objects.all()
        serializer = StoreSerializer(stores, many=True, context={'request': request})
        return Response({"result": serializer.data, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'product_id': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_INTEGER),
                    description='List of product IDs.'
                )
            },
            required=['product_id'],
        ),
        responses={200: StoreSerializer()},
        tags=['Store']
    )
    def get_store_by_product_id(self, request):
        data = request.data
        product_id = data['product_id']
        if product_id is not None:
            store = Store.objects.filter(product__in=product_id)
            serializer = StoreSerializer(store, many=True, context={'request': request})
            return Response({"result": serializer.data, 'ok': True})
        else:
            return Response({'result': {}, 'error': 'Invalid data', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        responses={200: 'result'},
        tags=['Store']
    )
    def get_all_store(self, request):
        store_data = {}
        for store in Store.objects.all().values('id', 'brand_name').order_by('brand_name'):
            first_letter = store['brand_name'][0].upper()
            if first_letter not in store_data:
                store_data[first_letter] = []
            store_data[first_letter].append(store)
        return Response({"result": store_data, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        responses={200: StoreRetrieveSerializer()},
        tags=['Store']
    )
    def retrieve(self, request, pk):
        store = Store.objects.filter(pk=pk).first()
        serializer = StoreRetrieveSerializer(store, context={'request': request})
        return Response({"result": serializer.data, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('location_id', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('latitude', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('longitude', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING)
        ],
        responses={200: StoreSerializer(many=True)},
        tags=['Store']
    )
    def get_stores_nearby(self, request):
        size = request.query_params.get('size', 5)
        location_id = request.query_params.get('location_id', None)
        latitude = request.query_params.get('latitude', None)
        longitude = request.query_params.get('longitude', None)
        data = []
        if location_id:
            shipping_address = ShippingAddress.objects.filter(id=location_id).first()
            if not shipping_address:
                return Response({'result': '', 'error': 'No shipping address found', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            nearby_stores = Store.objects.annotate(
                distance=(F('latitude') - shipping_address.latitude) ** 2.0 + (
                        F('longitude') - shipping_address.longitude) ** 2.0).order_by(
                'distance')[:int(size)]
            for store in StoreSerializer(nearby_stores, many=True, context={"request": request}).data:
                distance = haversine(store['latitude'], store['longitude'], shipping_address.latitude,
                                     shipping_address.longitude)
                store['distance'] = round(distance, 2)
                if store['free_shipping_distance'] != 0 and store['free_shipping_distance'] >= distance:
                    store['flag'] = 'free_ship'
                else:
                    store['flag'] = None
                data.append(store)
            data_sorted_by_distance = sorted(data, key=lambda x: x['distance'])
            return Response({'result': data_sorted_by_distance, 'ok': True},
                            status=status.HTTP_200_OK)
        if longitude and latitude:
            nearby_stores_ids = Store.objects.annotate(
                distance=(F('latitude') - float(latitude)) ** 2.0 + (
                        F('longitude') - float(longitude)) ** 2.0).order_by('distance')[:int(size)]
            nearby_stores = StoreSerializer(nearby_stores_ids, many=True, context={"request": request}).data
            for store in nearby_stores:
                distance = haversine(store['latitude'], store['longitude'], float(latitude), float(longitude))
                store['distance'] = round(distance, 2)
                if store['free_shipping_distance'] != 0 and store['free_shipping_distance'] >= distance:
                    store['flag'] = 'free_ship'
                else:
                    store['flag'] = None
                data.append(store)
            data_sorted_by_distance = sorted(data, key=lambda x: x['distance'])
            return Response({'result': data_sorted_by_distance, 'ok': True},
                            status=status.HTTP_200_OK)


class ProductViewSet(ViewSet):
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('q', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
        ],
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def list(self, request):
        serializer = ProductFilterSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        page = request.query_params.get('page', 1)
        size = request.query_params.get('size', 10)

        query = serializer.validated_data.get('q')
        filters = (Q(name__icontains=query) | Q(store__brand_name__icontains=query))
        if query:
            products = get_product(context={"request": request}, page=int(page), filters=filters, page_size=int(size))
        else:
            products = get_product(context={"request": request}, page=int(page), page_size=int(size))
        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('sort', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
        ],
        request_body=ProductFilterSerializer(),
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def filter_(self, request):
        sort = request.GET.get('sort')
        serializer = ProductFilterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        page = request.query_params.get('page', 1)
        size = request.query_params.get('size', 10)
        product_name = None

        filters = {}
        comments = serializer.validated_data.get('comments')
        if comments:
            filters['product_comments__isnull'] = False
        available = serializer.validated_data.get('available')
        if available:
            filters['available__gt'] = 0
        q = serializer.validated_data.get('q')
        if q:
            product_name = Q(name_uz__icontains=q) | Q(name_ru__icontains=q)

        category = serializer.validated_data.get('category')
        if category:
            filters['category_id'] = category

        min_price = serializer.validated_data.get('min_price')
        max_price = serializer.validated_data.get('max_price')
        if min_price is not None and max_price is not None:
            filters['discount_price__range'] = (min_price, max_price)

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
        store = serializer.validated_data.get('store')
        if store is not None:
            filters['store__id__in'] = store
        longitude = serializer.validated_data.get('longitude', None)
        latitude = serializer.validated_data.get('latitude', None)
        distance = serializer.validated_data.get('distance', 2)
        if longitude and latitude and distance:
            nearby_stores_ids = Store.find_nearby_stores(latitude, longitude, distance)
            # TODO:
            # if nearby_stores_ids is None:
            #     return Response({'result': {'content': []}, 'ok': True}, status=status.HTTP_200_OK)
            filters['store_id__in'] = nearby_stores_ids
        products = get_product(page=int(page), filters=filters, context={"request": request}, page_size=int(size),
                               sort=sort, product_name=product_name)
        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        responses={200: ProductSerializer()},
        tags=['Product']
    )
    def retrieve(self, request, pk):
        product = Product.objects.filter(pk=pk).first()
        serializer = ProductDetailSerializer(product, context={"request": request})
        product.view_count += 1
        product.product.view_count += 1
        product.save(update_fields=['view_count'])

        return Response({"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('q', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
        ],
        operation_summary="Filter Products by Name",
        operation_description="This endpoint filters products by their name and brand name.",
        responses={200: "OK - Successful response"},
        tags=['Store']
    )
    def filter_products_name(self, request):
        queryset = request.query_params.get('q')
        if queryset:
            products_uz = Product.objects.filter(name_uz__icontains=queryset).values_list('name_uz', flat=True)
            products_ru = Product.objects.filter(name_ru__icontains=queryset).values_list('name_ru', flat=True)
            stores = Store.objects.filter(brand_name__icontains=queryset).values_list('brand_name', flat=True)
            products = list(products_uz) + list(products_ru) + list(stores)

        else:
            products = []

        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=CommentCreateSerializer(),
        responses={201: openapi.Response(description='Comment created')},
        tags=['Product']
    )
    def create_comment(self, request):
        data = request.data.copy()
        files = request.FILES.getlist('images')  # Fetching uploaded images if any
        user = request.user

        # Check if product_id is provided
        if 'product_id' not in data:
            return Response(
                data={'result': '', 'error': 'Product id not sent', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if user is authenticated
        if not user.is_authenticated:
            return Response(
                data={"result": '', 'error': 'Not authenticated', 'ok': False},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Validate rating value
        rating = int(data.get('rating', 0))  # Default to 0 if rating is not provided
        if rating > 5 or rating < 0:
            return Response(
                data={'result': '', 'error': 'The rating cannot be less than zero or greater than five', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if the product exists
        product_id = data.get('product_id')
        product = Product.objects.filter(id=product_id).first()
        if not product:
            return Response(
                data={'result': '', 'error': 'This product is not available', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )
        data['user'] = user.id
        data['product'] = product_id
        serializer = CommentSerializer(data=data, context={'request': request})
        if serializer.is_valid():
            comment_instance = serializer.save()

            if rating != 0:
                new_rating = round(
                    (product.rating * product.rating_count + rating) / (product.rating_count + 1),
                    ndigits=1
                )
                product.rating_count += 1
                product.rating = new_rating
                product.save(update_fields=['rating_count', 'rating'])
                store = product.store
                new_rating_store = round(
                    (store.rating * store.rating_count + rating) / (store.rating_count + 1),
                    ndigits=1)
                store.rating_count += 1
                store.rating = new_rating_store
                store.save(update_fields=['rating_count', 'rating'])

            if files:
                for file in files:
                    comment_image = CommentImage.objects.create(image=file, comment=comment_instance)
                    comment_image.save()

            return Response({"result": serializer.data, "ok": True}, status=status.HTTP_201_CREATED)
        else:
            return Response({"result": '', "error": serializer.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['product_ids'],
            properties={
                'product_ids': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_INTEGER
                    ),
                    description='Products ids'
                )
            }
        ),
        responses={200: openapi.Response('Products successful feature or canceled')},
        tags=['Product']
    )
    def featured_add_or_update(self, request):
        data = request.data
        user = request.user
        product_ids = data['product_ids']
        if not product_ids:
            return Response({"result": '', 'error': 'No product_ids', 'ok': False}, status=status.HTTP_400_BAD_REQUEST)
        if not user.is_authenticated:
            return Response({"result": '', 'error': 'Unauthorized', 'ok': False}, status=status.HTTP_401_UNAUTHORIZED)
        if user.toggle_featured_products(product_ids):
            return Response({"result": "Products successful feature or canceled", 'ok': True},
                            status=status.HTTP_200_OK)
        else:
            return Response({"result": '', 'error': 'Products not featured', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def get_featured_products(self, request):
        user = request.user
        if user.is_authenticated:
            products = Product.objects.filter(featured=user)
            serializer = ProductSerializer(products, many=True, context={'request': request})
            return Response({'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK)
        return Response({"result": '', 'error': 'Unauthorized', 'ok': False}, status=status.HTTP_401_UNAUTHORIZED)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
        ],
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def get_discount_product(self, request):
        page = request.query_params.get('page', 1)
        size = request.query_params.get('size', 10)
        products = get_product_by_discount(context={"request": request}, page=int(page), page_size=int(size))
        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
        ],
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def get_popular_products(self, request):
        page = request.query_params.get('page', 1)
        size = request.query_params.get('size', 10)
        products = get_popular_products(context={"request": request}, page=int(page), page_size=int(size))
        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('location_id', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('latitude', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('longitude', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING)
        ],
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def get_products_nearby(self, request):
        page = request.query_params.get('page', 1)
        size = request.query_params.get('size', 10)
        location_id = request.query_params.get('location_id', None)
        latitude = request.query_params.get('latitude', None)
        longitude = request.query_params.get('longitude', None)

        if location_id:
            shipping_address = ShippingAddress.objects.filter(id=location_id).first()
            if not shipping_address:
                return Response({'result': '', 'error': 'No shipping address found', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            nearby_stores_ids = Store.objects.annotate(
                distance=(F('latitude') - float(shipping_address.latitude)) ** 2.0 + (
                        F('longitude') - float(shipping_address.longitude)) ** 2.0).values_list('id').order_by(
                'distance')[:5]
            query = {'store_id__in': nearby_stores_ids}
            nearby_products = get_product(context={'request': request}, filters=query, page=int(page),
                                          page_size=int(size))
            return Response({'result': nearby_products, 'ok': True}, status=status.HTTP_200_OK)
        else:
            if longitude and latitude:
                nearby_stores_ids = Store.objects.annotate(
                    distance=(F('latitude') - float(latitude)) ** 2.0 + (
                            F('longitude') - float(longitude)) ** 2.0).values_list('id').order_by('distance')[:5]
                query = {'store_id__in': nearby_stores_ids}
                nearby_products = get_product(context={'request': request}, filters=query, page=int(page),
                                              page_size=int(size))
                return Response({'result': nearby_products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('page', openapi.IN_QUERY, description="page number", type=openapi.TYPE_INTEGER),
            openapi.Parameter('size', openapi.IN_QUERY, description="page number", type=openapi.TYPE_INTEGER),
            openapi.Parameter('rating', openapi.IN_QUERY, description="rating filter number",
                              type=openapi.TYPE_INTEGER),
        ],
        tags=['Product']
    )
    def get_comments(self, request, pk):
        page = request.query_params.get('page', 1)
        size = request.query_params.get('size', 10)
        rating = request.query_params.get('rating', None)
        comments = get_comments(context={'request': request}, page=page, size=size, product_id=pk, rating=rating)
        return Response({'result': comments, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['products'],
            properties={
                'products': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'id': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'count': openapi.Schema(type=openapi.TYPE_INTEGER),
                        },
                        required=['id', 'count']
                    ),
                    description='List of products with their IDs and counts'
                )
            },
        ),
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def check_products_availability(self, request):
        data = request.data
        data_new = []
        ids = list(map(lambda product_id: product_id['id'], data['products']))
        if data['products']:
            products = Product.objects.filter(id__in=ids, is_active=True)
            for prod in data['products']:
                product = products.get(id=prod['id'])
                product = ProductSerializer(product, context={"request": request}).data
                product['count'] = prod['count']
                data_new.append(product)
            return Response({'result': data_new, 'ok': True}, status=status.HTTP_200_OK)
        else:
            return Response({'result': '', 'error': 'No products found', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('size', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('location_id', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('latitude', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING),
            openapi.Parameter('longitude', openapi.IN_QUERY, description="Query string", type=openapi.TYPE_STRING)
        ],
        responses={200: StoreSerializer(many=True)},
        tags=['Store']
    )
    def get_stores_nearby(self, request):
        size = request.query_params.get('size', 5)
        location_id = request.query_params.get('location_id', None)
        latitude = request.query_params.get('latitude', None)
        longitude = request.query_params.get('longitude', None)

        if location_id:
            shipping_address = ShippingAddress.objects.filter(id=location_id).first()
            if not shipping_address:
                return Response({'result': '', 'error': 'No shipping address found', 'ok': False},
                                status=status.HTTP_400_BAD_REQUEST)
            nearby_stores_ids = Store.objects.annotate(
                distance=(F('latitude') - float(shipping_address.latitude)) ** 2 + (
                        F('longitude') - float(shipping_address.longitude)) ** 2).values_list('id').order_by(
                'distance')[:int(size)]
            nearby_stores = Store.objects.filter(id__in=nearby_stores_ids)
            return Response({'result': StoreSerializer(nearby_stores, many=True).data, 'ok': True},
                            status=status.HTTP_200_OK)
        if longitude and latitude:
            nearby_stores_ids = Store.objects.annotate(
                distance=(F('latitude') - float(latitude)) ** 2 + (
                        F('longitude') - float(longitude)) ** 2).values_list('id').order_by('distance')[:int(size)]
            nearby_stores = Store.objects.filter(id__in=nearby_stores_ids)

            return Response({'result': StoreSerializer(nearby_stores, many=True).data, 'ok': True},
                            status=status.HTTP_200_OK)

    @swagger_auto_schema(
        tags=['Product']
    )
    def most_viewed_products(self, request):
        products = Product.objects.filter(is_active=True).order_by('-view_count')
        serializer = ProductSerializer(products, context={'request': request}, many=True)
        result = []
        for product in serializer.data:
            if product.get('name') not in result:
                result.append(product.get('name'))
            if len(result) == 5:
                break
        return Response(
            data={'result': result, 'ok': True}, status=status.HTTP_200_OK
        )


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
                return Response({'result': PromoCodeSerializer(promo_code["data"]).data, 'ok': True},
                                status=status.HTTP_200_OK)


class OrderViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=CreatedOrderSerializer(),
        responses={201: OrderSerializer()},
        tags=['Order']

    )
    def create(self, request):
        data = request.data
        user = request.user
        serializer_data = CreatedOrderSerializer(data=data)
        if not serializer_data.is_valid():
            return Response({'result': '', "error": serializer_data.errors, 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
        serializer_data.validated_data['user'] = user.id
        serializer = OrderSerializer(data=serializer_data.validated_data)
        if serializer.is_valid():
            serializer.validated_data['sale_price'] = 0
            product_lst = []
            order_items = []
            products_to_update = []
            for product_data in serializer_data.validated_data['products']:
                product_id = product_data.get('product')
                quantity = product_data.get('quantity', 0)
                product = Product.objects.filter(id=product_id, available__gte=quantity).first()
                if product:
                    product_lst.append(product)
                    products_to_update.append((product, quantity))
                    order_items.append(OrderItem(product=product, quantity=quantity, price=product.price,
                                                 discount_price=product.discount_price))

                    serializer.validated_data['sale_price'] += (product.price - product.discount_price) * quantity

            if len(product_lst) != len(serializer_data.validated_data['products']):
                return Response(
                    {'result': '',
                     "error": 'The product quantity is less than the requested quantity or '
                              'the product is not available.',
                     'ok': False}, status=status.HTTP_400_BAD_REQUEST)

            order = serializer.save()
            for order_item in order_items:
                order_item.order_id = order.id
            OrderItem.objects.bulk_create(order_items)

            for product, quantity in products_to_update:
                product.number_of_sales += quantity
                product.available -= quantity
                product.save(update_fields=['available', 'number_of_sales'])
            order.calculate_total_price(promocode=serializer_data.validated_data.get('promocode' or None))

            return Response({'result': serializer.data, 'ok': True}, status=status.HTTP_201_CREATED)

        return Response({'result': '', 'error': serializer.errors, 'ok': False},
                        status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'id': openapi.Schema(type=openapi.TYPE_INTEGER, description='Order id'),
                'status': openapi.Schema(type=openapi.TYPE_INTEGER, description='Order status')
            },
            required=['id', 'status']
        ),
        responses={200: OrderSerializer()},
        tags=['Order']
    )
    def change_status(self, request):
        data = request.data
        order_id = data.get('id', '')
        status_code = data.get('status', '')

        if order_id is None or not isinstance(order_id, int):
            return Response(
                data={'result': '', 'error': 'Order id not found or is not a digit', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        if status_code is None or not isinstance(status_code, int):
            return Response(
                data={'result': '', 'error': 'Order status not found or is not a digit', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = Order.objects.filter(id=order_id, user_id=request.user.id).first()
        if order:
            serializer = OrderSerializer(order, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                if status_code == 8:
                    order_items = OrderItem.objects.filter(order_id=order_id)
                    if order_items:
                        for item in order_items:
                            item.product.available += item.quantity
                            item.product.save(update_fields=['available'])
                return Response(data={'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK)
            return Response(
                data={'result': '', 'error': serializer.errors, 'ok': False}
            )
        return Response(
            data={'result': '', 'error': 'Order not found', 'ok': False}, status=status.HTTP_404_NOT_FOUND
        )

    @swagger_auto_schema(
        responses={200: OrderDetailSerializer()},
        tags=['Order']
    )
    def get_order_item(self, request, pk):
        order = Order.objects.filter(id=pk, user_id=request.user.id).first()
        if order:
            serializer = OrderDetailSerializer(order)
            return Response(
                data={'response': serializer.data, 'ok': True}, status=status.HTTP_200_OK
            )
        return Response(
            data={'response': 'Order not found', 'ok': False}, status=status.HTTP_400_BAD_REQUEST
        )

    @swagger_auto_schema(
        responses={200: OrderDetailSerializer()},
        tags=['Order']
    )
    def get_order_list(self, request):
        orders = Order.objects.filter(user=request.user).order_by('-updated_at', 'status')
        serializer = OrderDetailSerializer(orders, many=True)
        return Response(
            data={'response': serializer.data, 'ok': True}, status=status.HTTP_200_OK
        )

    @swagger_auto_schema(
        responses={200: OrderDetailSerializer()},
        tags=['Order']
    )
    def get_last_order(self, request):
        orders = Order.objects.filter(user=request.user).order_by('-created_at').first()
        if orders:
            serializer = OrderDetailSerializer(orders)
            return Response({'response': serializer.data, 'ok': True}, status=status.HTTP_200_OK)
        else:
            return Response({'response': '', 'error': 'Order not found', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)
