from ..models import Product


def get_comparison_products(name, pk):
    products = Product.objects.filter(name__icontains=name).exclude(id=pk).order_by('discount_price')[:6]
    return products
