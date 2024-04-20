from .models import FAQ, AboutUs, Banner, Partner
from rest_framework import status
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from .serializers import FAQSerializer, AboutUsSerializer, BannerSerializer, PartnerSerializer


class BaseViewSet(ViewSet):

    @swagger_auto_schema(
        operation_description="Frequently Asked Question list",
        responses={200: "A list of frequently asked questions has been sent"},
        tags=['Base']
    )
    def faq_list(self, request):
        faqs = FAQ.objects.filter(is_active=True).all()
        serializer = FAQSerializer(faqs, many=True, context={'request': request})
        return Response(
            data={'result': serializer.data, 'ok': True}, status=status.HTTP_200_OK
        )

    @swagger_auto_schema(
        operation_description="Basic information about MBG",
        responses={200: "Basic information about MBG has been sent"},
        tags=['Base']
    )
    def about_us(self, request):
        about_us = AboutUs.objects.all().first()
        serializer = AboutUsSerializer(about_us, context={'request': request})
        return Response(
            data={'result': serializer.data, 'ok': True, }, status=status.HTTP_200_OK
        )

    @swagger_auto_schema(responses={200: BannerSerializer()}, tags=['Base'])
    def list_banners(self, request):
        banners = Banner.objects.filter(is_published=True)

        return Response(
            {'result': BannerSerializer(banners, many=True, context={'request': request}).data, 'ok': True}

        )

    @swagger_auto_schema(responses={200: PartnerSerializer()}, tags=['Base'])
    def list_partner(self, request):
        partners = Partner.objects.filter(is_published=True)

        return Response(
            {'result': PartnerSerializer(partners, many=True, context={'request': request}).data, 'ok': True}
        )
