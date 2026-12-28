from rest_framework import serializers
from . models import Todo



class TodoSerializer(serializers.ModelSerializer):
    class Meta:
        model=Todo
        fields = ['title', 'descriptions', 'completed', 'created_at']
        