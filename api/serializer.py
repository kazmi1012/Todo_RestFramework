from rest_framework import serializers

from .models import Category, Todo


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']

    def validate_name(self, value):
        # The user isn't a serializer field, so DRF can't check this by itself
        same_name = Category.objects.filter(user=self.context['request'].user, name=value)
        if self.instance is not None:
            same_name = same_name.exclude(pk=self.instance.pk)
        if same_name.exists():
            raise serializers.ValidationError('You already have a category with this name.')
        return value


class OwnCategoryField(serializers.PrimaryKeyRelatedField):
    """Only accepts categories that belong to the logged-in user."""

    def get_queryset(self):
        return super().get_queryset().filter(user=self.context['request'].user)


class TodoSerializer(serializers.ModelSerializer):
    category = OwnCategoryField(queryset=Category.objects.all(), allow_null=True, required=False)

    class Meta:
        model = Todo
        fields = [
            'id', 'title', 'description', 'completed', 'due_date',
            'priority', 'category', 'created_at',
        ]
