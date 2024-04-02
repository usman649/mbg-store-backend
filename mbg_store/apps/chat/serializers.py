from rest_framework import serializers
from .models import Room, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'text', 'image', 'user', 'room', 'is_answered', 'created_at']


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        # exclude = ['id', 'name', 'user', 'status', 'created_at', 'updated_at']
        fields = ['id', 'name', 'user', 'status', 'created_at']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['messages'] = MessageSerializer(Message.objects.filter(room_id=instance.id), many=True).data
        return data
