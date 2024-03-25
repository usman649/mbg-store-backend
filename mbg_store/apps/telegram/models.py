from django.db import models


# Create your models here.


class TelegramUser(models.Model):
    telegram_id = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=100, null=True, blank=True)
    language = models.CharField(max_length=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.telegram_id

    @staticmethod
    def get_telegram_id(telegram_id):
        return TelegramUser.objects.filter(telegram_id=telegram_id).first()




