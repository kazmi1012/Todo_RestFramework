from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.filters import SearchFilter
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView

from .filters import TodoFilter
from .models import Category, Todo
from .serializer import CategorySerializer, TodoSerializer


@extend_schema_view(
    get=extend_schema(summary='List, search, filter and sort your todos'),
    post=extend_schema(summary='Create a todo'),
)
class ListCreateApiView(ListCreateAPIView):
    queryset = Todo.objects.none()  # only tells the API docs which model this is
    serializer_class = TodoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = TodoFilter
    search_fields = ['title', 'description']

    def get_queryset(self):
        return Todo.objects.filter(user=self.request.user)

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
