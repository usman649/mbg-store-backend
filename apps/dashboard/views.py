from django.db import transaction
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.store.models import ProductSet, ProductSetItem
from .serializers import ProductSetSerializer, ProductSetItemSerializer
from ..authentication.models import User


class ProductSetView(ViewSet):
    @swagger_auto_schema(
        operation_description='Create productSet',
        tags=['Dashboard'],
        manual_parameters=[],
    )
    @transaction.atomic
    def create_product(self, request):
        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        if not request.user.role in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.SELLER,
        ]:
            return Response(status=status.HTTP_401_UNAUTHORIZED)

        items = request.data.get("items", [])

        data = request.data.copy()
        data.pop("items", None)

        serializer = ProductSetSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        product_set = serializer.save()

        for item in items:
            ProductSetItem.objects.create(
                product_set=product_set,
                product_id=item.get("product"),
                quantity=item.get("quantity", 1),
            )

        product_set_data = ProductSetSerializer(product_set).data
        product_set_data["items"] = ProductSetItemSerializer(
            ProductSetItem.objects.filter(product_set=product_set),
            many=True,
        ).data

        return Response(product_set_data, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        operation_description='Get productSets list',
        tags=['Dashboard'],
        responses={200: ProductSetSerializer(many=True)},
    )
    def get_products(self, request):
        product_sets = ProductSet.objects.all().order_by("-created_at")
        result = []

        for product_set in product_sets:
            product_set_data = ProductSetSerializer(product_set).data
            product_set_data["items"] = ProductSetItemSerializer(
                ProductSetItem.objects.filter(product_set=product_set),
                many=True,
            ).data
            result.append(product_set_data)

        return Response(result, status=status.HTTP_200_OK)