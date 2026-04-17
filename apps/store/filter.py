import django_filters
from django.db.models import Q

from apps.store.models import ProductSet


class ProductSetFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method='search_f')
    category_id = django_filters.NumberFilter(
        field_name='product_set__product__category_id'
    )
    rating = django_filters.NumberFilter(
        field_name='product_set__product__rating',
    )
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')

    class Meta:
        model = ProductSet
        fields = ['search', 'category_id', 'rating', 'min_price', 'max_price']

    def search_f(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value) |
            Q(store__brand_name__icontains=value)
        ).distinct()