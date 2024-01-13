from django.db import models
# from apps.authentication.models import User

# Create your models here.


ORDER_STATUS_CHOICES = (
    (0, "BOOKED"),
    (1, "IN_PROGRESS"),
    (2, "DONE"),
    (3, "CANCELLED")
)


class Store(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    customers_count = models.IntegerField(default=0)
    experience = models.FloatField(default=0)

    view_count = models.IntegerField(default=0)

    rating = models.FloatField(default=5)
    rating_count = models.IntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    prayers = models.FloatField()
    description = models.TextField()
    image = models.ImageField(upload_to='products')

    quantity_available = models.IntegerField(default=0)
    quantity_not_available = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Order(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE)
    location = models.CharField(max_length=100)
    total_price = models.FloatField(default=0)

    status = models.IntegerField(default=0, choices=ORDER_STATUS_CHOICES)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.client.first_name


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.FloatField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Order: {self.order.id} - Client: {self.order.client.first_name}'
