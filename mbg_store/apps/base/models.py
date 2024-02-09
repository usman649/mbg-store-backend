from django.db import models


class FAQ(models.Model):
    question = models.CharField(max_length=150)
    answer = models.TextField(max_length=600)
    is_active = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Frequently Asked Question'
        verbose_name_plural = 'Frequently Asked Questions'

    def __str__(self):
        return str(self.id)


class AboutUs(models.Model):
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField(max_length=100)
    telegram = models.CharField(max_length=30)
    facebook = models.CharField(max_length=30)
    instagram = models.CharField(max_length=30)
    app_qr_image = models.FileField(upload_to='app_qr_image/')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'About Us'
        verbose_name_plural = 'About Us'

    def __str__(self):
        return str(self.id)
