from drf_yasg import openapi
from rest_framework import status
from apps.authentication.models import User
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from .repository.get_product import get_product
from rest_framework.permissions import IsAuthenticated
from .utels.check_promocode import price_with_discount_promocode
from .models import Store, Product, OrderItem, Order, ProductComment, CommentImage
from .serializers import (
    StoreSerializer,
    ProductSerializer,
    ProductFilterSerializer,
    OrderSerializer,
    CommentCreateSerializer
)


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
    @swagger_auto_schema(
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def list(self, request):
        serializer = ProductFilterSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        page = request.query_params.get('page', 1)

        query = serializer.validated_data.get('q')
        filters = {'name__icontains': query, 'store__brand_name__icontains': query}
        if query:
            products = get_product(10, context={"request": request}, page=int(page), **filters)
        else:
            products = get_product(10, context={"request": request}, page=int(page))
        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=ProductFilterSerializer(),
        responses={200: ProductSerializer(many=True)},
        tags=['Product']
    )
    def filter(self, request):
        serializer = ProductFilterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        page = request.query_params.get('page', 1)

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
        store = serializer.validated_data.get('store')
        if store is not None:
            filters['store__id__in'] = store
        products = get_product(10, page=int(page), context={"request": request}, **filters)
        return Response({"result": products, 'ok': True}, status=status.HTTP_200_OK)

    # @swagger_auto_schema(
    #     request_body=CommentCreateSerializer(),
    #     responses={201: openapi.Response(description='Comment created')},
    #     tags=['Product']
    # )
    # def create_comment(self, request):
    #     data = request.data
    #
    #     if not request.user.is_authenticated:
    #         return Response({'error': 'User not authenticated'}, status=status.HTTP_400_BAD_REQUEST)
    #
    #     product = Product.objects.filter(id=data.get('id')).first()
    #     if product:
    #         new_rating = 0
    #         # product_comment = None
    #         if data.get('rating'):
    #             new_rating = round((product.rating * product.rating_count + int(data.get('rating'))
    #                                 ) / (product.rating_count + 1), ndigits=1)
    #             product.rating = new_rating
    #             product.rating_count += 1
    #             product.save()
    #
    #         elif data.get('images'):
    #             print("Images: ", len(data.get('images')))
    #             product_comment = ProductComment(product=product, user=request.user, rating=new_rating,
    #                                              comment=data.get('comment', ""))
    #             product_comment.save()
    #             for image in data.get('images'):
    #                 print("Image: ", image)
    #                 print("product: ", product_comment)
    #                 comm_image = CommentImage(comment=product_comment, image=image)
    #                 comm_image.save()
    #         else:
    #             return Response(
    #                 data={'result': '', 'error': 'Rating, picture and comment were not sent', 'ok': False},
    #                 status=status.HTTP_400_BAD_REQUEST
    #             )
    #
    #     return Response(data={'result': '', 'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)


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


class OrderViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'type': openapi.Schema(type=openapi.TYPE_STRING),
                'delivery_address': openapi.Schema(type=openapi.TYPE_STRING),
                'products': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'product': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'quantity': openapi.Schema(type=openapi.TYPE_INTEGER),
                        }
                    )
                ),
                'promo_code': openapi.Schema(type=openapi.TYPE_STRING),
            },
            required=['type', 'delivery_address', 'products'],
        ),
        responses={201: OrderSerializer()},
        tags=['Order']
    )
    def create(self, request):
        data = request.data
        user = request.user
        promo_code = data.get('promo_code', None)
        user_id = User.objects.filter(id=user.id).first()
        data['user'] = user_id.id
        products = data['products']
        if not products:
            return Response({'result': '', 'error': 'No products found', 'ok': False},
                            status=status.HTTP_400_BAD_REQUEST)

        serializer = OrderSerializer(data=data)
        if serializer.is_valid():
            order = serializer.save()

            for product_data in products:
                product_id = product_data.get('product')
                quantity = product_data.get('quantity', 0)
                try:
                    product = Product.objects.filter(id=product_id, available__gte=quantity).first()
                    product.available -= quantity
                    product.save(update_fields=['available'])
                    order_item = OrderItem(order=order, product=product, quantity=quantity)
                    order_item.save()
                except Product.DoesNotExist:
                    order.delete()
                    return Response({'result': '', 'error': 'Product not found or not enough available', 'ok': False},
                                    status=status.HTTP_400_BAD_REQUEST)

            order.calculate_total_price(promocode=promo_code)

            return Response({'result': serializer.data, 'ok': True}, status=status.HTTP_201_CREATED)

        return Response({'result': '', 'error': serializer.errors, 'ok': False}, status=status.HTTP_400_BAD_REQUEST)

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
        if not data.get('id') or not data.get('id').isdigit():
            return Response(
                data={'result': '', 'error': 'Order id not found or product id is not digit', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not data.get('status') or not data.get('status').isdigit():
            return Response(
                data={'result': '', 'error': 'Order status not found or product status is not digit', 'ok': False},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = Order.objects.filter(id=data.get('id')).first()
        if order:
            serializer = OrderSerializer(order, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(data={'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK)
            return Response(
                data={'result': '', 'error': serializer.errors, 'ok': False}
            )
        return Response(
            data={'result': '', 'error': 'Order not found', 'ok': False}, status=status.HTTP_404_NOT_FOUND
        )
