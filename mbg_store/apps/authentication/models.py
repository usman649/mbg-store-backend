from django.contrib.auth.models import AbstractUser, AbstractBaseUser
from django.db import models
from .utils import validate_uz_number


class User(models.Model):
    phone_number = models.CharField(max_length=14, verbose_name=[validate_uz_number])
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    password = models.CharField(max_length=150)

    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.first_name
