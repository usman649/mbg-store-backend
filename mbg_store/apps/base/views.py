from .models import FAQ
from rest_framework import status
from .serializers import FAQSerializer
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema


class FAQViewSet(ViewSet):

    @swagger_auto_schema(
        operation_description="Frequently Asked Question list",
        responses={200: "A list of frequently asked questions has been sent"},
        tags=['FAQ']
    )
    def list(self, request):
        faqs = FAQ.objects.filter(is_active=True).all()
        serializer = FAQSerializer(faqs, many=True)
        return Response(
            data={'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK
        )
