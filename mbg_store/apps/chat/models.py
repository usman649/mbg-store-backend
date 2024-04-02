from django.db import models
from ..authentication.models import User


class Room(models.Model):
    name = models.CharField(max_length=100, default='Room')
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    status = models.BooleanField(default=False)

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
    text = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='messages/', null=True, blank=True)

    is_answered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.room.name

    class Meta:
        ordering = ('created_at',)
