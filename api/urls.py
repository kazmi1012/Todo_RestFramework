from django.urls import path
from . import views

urlpatterns = [
    path('', views.RootApiView.as_view(), name ='root'),
    path('todo/', views.ListCreateApiView.as_view(), name='todo-list'),
    path('todo/<int:pk>/', views.TodoDetailView.as_view(), name='todo-detail'),
    path('category/', views.CategoryListView.as_view(), name='category-list'),
    path('category/<int:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),
]