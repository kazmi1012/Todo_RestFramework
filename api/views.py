from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView

from .models import Category, Todo
from .serializer import CategorySerializer, TodoSerializer


@extend_schema_view(
    get=extend_schema(
        summary='List your todos',
        parameters=[
            OpenApiParameter('completed', bool, description='Only show completed or uncompleted todos.'),
        ],
    ),
    post=extend_schema(summary='Create a todo'),
)
class ListCreateApiView(ListCreateAPIView):
    serializer_class = TodoSerializer

    def get_queryset(self):
        queryset = Todo.objects.filter(user=self.request.user)

        # Optional filter: /todo/?completed=true or /todo/?completed=false
        completed = self.request.query_params.get('completed')
        if completed is not None:
            if completed.lower() not in ('true', 'false'):
                raise ValidationError({'completed': 'Must be true or false.'})
            queryset = queryset.filter(completed=completed.lower() == 'true')
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema_view(
    get=extend_schema(summary='View a todo'),
    put=extend_schema(summary='Replace a todo'),
    patch=extend_schema(summary='Update part of a todo'),
    delete=extend_schema(summary='Delete a todo'),
)
class TodoDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = TodoSerializer

    def get_queryset(self):
        return Todo.objects.filter(user=self.request.user)


@extend_schema_view(
    get=extend_schema(summary='List your categories'),
    post=extend_schema(summary='Create a category'),
)
class CategoryListView(ListCreateAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema_view(
    get=extend_schema(summary='View a category'),
    put=extend_schema(summary='Rename a category'),
    patch=extend_schema(summary='Rename a category'),
    delete=extend_schema(summary='Delete a category (its todos are kept)'),
)
class CategoryDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)


class RootApiView(APIView):
    @extend_schema(exclude=True)
    def get(self, request):
        return Response({
            'todo-list': reverse('todo-list', request=request),
            'category-list': reverse('category-list', request=request),
        })
