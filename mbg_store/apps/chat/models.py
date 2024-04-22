from django.db import models
from ..authentication.models import User

TYPE_SUPPORT = (
    (0, "Closed"),
    (1, "Accepted"),
    (2, "Into processing"),
)


class Room(models.Model):
    name = models.CharField(max_length=100, default='Room')
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    status = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.id:
            super().save(*args, **kwargs)
            self.name = f"Room ID-{self.id} User full name-{self.user.full_name}"
            self.save(update_fields=['name'])
        else:
            super().save(*args, **kwargs)

    class Meta:
        ordering = ('-created_at',)


class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='room')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user', null=True, blank=True)
    text = models.TextField(blank=True)
    image = models.ImageField(upload_to='messages/', null=True, blank=True)

    is_answered = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.room.name

    class Meta:
        ordering = ('created_at',)


class Support(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='client')
    email = models.EmailField(max_length=254)
    topic = models.CharField(max_length=100)
    description = models.CharField(max_length=200)

    type = models.IntegerField(default=1, choices=TYPE_SUPPORT)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email


class SupportFile(models.Model):
    support = models.ForeignKey(Support, on_delete=models.CASCADE, related_name='suport')
    file = models.FileField(upload_to='supplies/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.support.email
