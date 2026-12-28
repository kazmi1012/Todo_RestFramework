from django.shortcuts import render
from .models import Todo
from .serializer import TodoSerializer
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.reverse import reverse

# Create your views here.
class ListCreateApiView(ListCreateAPIView):
    # queryset = Todo.objects.all()  /// get query works as a queryset
    serializer_class = TodoSerializer

    def get_queryset(self):
        return Todo.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        return serializer.save(user= self.request.user)


class TodoDetailView(RetrieveUpdateDestroyAPIView):
    # queryset = Todo.objects.all()
    serializer_class = TodoSerializer
    def get_queryset(self):
        return Todo.objects.filter(user=self.request.user)


class RootApiView(APIView):
    def get(self,request):
        return Response({
            'todo-list': reverse('todo-list', request=request)
        })