from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView

from .models import Todo
from .serializer import TodoSerializer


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


class TodoDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = TodoSerializer

    def get_queryset(self):
        return Todo.objects.filter(user=self.request.user)


class RootApiView(APIView):
    def get(self, request):
        return Response({
            'todo-list': reverse('todo-list', request=request)
        })
