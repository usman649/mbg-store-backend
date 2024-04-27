import uuid

from django.db import models
from .utils import validate_uz_number
from ..abstract.SoftDelete_model import SoftDelete

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female')
)


class User(SoftDelete):
    phone_number = models.CharField(max_length=14, validators=[validate_uz_number], unique=True)
    full_name = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    birth_date = models.DateField(null=True, blank=True)

    password = models.CharField(max_length=150)

    featured_products = models.ManyToManyField('store.Product', related_name='featured', blank=True, default=None)

    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.id}'

    @property
    def is_authenticated(self):
        if User.objects.filter(id=self.id).exists():
            return True
        else:
            return False

    def toggle_featured_products(self, product_ids):
        """
        Add or remove multiple products from the user's featured products list.
        """
        from ..store.models import Product

        products = Product.objects.filter(id__in=product_ids)

        existing_products = self.featured_products.filter(id__in=product_ids)

        for product in products:
            if product in existing_products:
                self.featured_products.remove(product)
            else:
                self.featured_products.add(product)

        return True

    def deleted(self):
        super().deleted()
        self.otp_set.filter(deleted_at__isnull=True).deleted()
        self.changepassword_set.filter(deleted_at__isnull=True).deleted()
        self.shippingaddress_set.filter(deleted_at__isnull=True).deleted()
        self.order_set.filter(deleted_at__isnull=True).deleted()


class OTP(SoftDelete):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=8)
    otp_key = models.CharField(default=uuid.uuid4, max_length=200)
    reset = models.BooleanField(default=False)
    request_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.user.phone_number


class ChangePassword(SoftDelete):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    confirmed_key = models.CharField(default=uuid.uuid4, max_length=200)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.user.phone_number
