from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Todo


class TodoTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='Str0ng-pass-1')
        self.other = User.objects.create_user('bob', password='Str0ng-pass-2')
        self.todo = Todo.objects.create(title='Mine', user=self.user)
        self.other_todo = Todo.objects.create(title='Not mine', user=self.other)
        self.list_url = reverse('todo-list')
        self.client.force_authenticate(self.user)

    def detail_url(self, todo):
        return reverse('todo-detail', args=[todo.pk])

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.list_url).status_code, 401)
        self.assertEqual(self.client.get(self.detail_url(self.todo)).status_code, 401)

    def test_create_sets_owner_and_returns_id(self):
        response = self.client.post(self.list_url, {'title': 'New'}, format='json')
        self.assertEqual(response.status_code, 201)
        todo = Todo.objects.get(pk=response.data['id'])
        self.assertEqual(todo.user, self.user)
        self.assertEqual(todo.description, '')

    def test_list_only_shows_own_todos(self):
        response = self.client.get(self.list_url)
        self.assertEqual([t['id'] for t in response.data['results']], [self.todo.pk])

    def test_list_is_newest_first_and_paginated(self):
        for number in range(3):
            Todo.objects.create(title=f'Todo {number}', user=self.user)
        response = self.client.get(self.list_url)
        self.assertEqual(response.data['count'], 4)
        self.assertEqual(
            [t['title'] for t in response.data['results']],
            ['Todo 2', 'Todo 1', 'Todo 0'],
        )

    def test_filter_by_completed(self):
        done = Todo.objects.create(title='Done', completed=True, user=self.user)
        response = self.client.get(self.list_url, {'completed': 'true'})
        self.assertEqual([t['id'] for t in response.data['results']], [done.pk])
        response = self.client.get(self.list_url, {'completed': 'false'})
        self.assertEqual([t['id'] for t in response.data['results']], [self.todo.pk])
        response = self.client.get(self.list_url, {'completed': 'maybe'})
        self.assertEqual(response.status_code, 400)

    def test_update_and_delete_own_todo(self):
        url = self.detail_url(self.todo)
        response = self.client.patch(url, {'completed': True}, format='json')
        self.assertEqual(response.status_code, 200)
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.completed)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Todo.objects.filter(pk=self.todo.pk).exists())

    def test_cannot_access_another_users_todo(self):
        url = self.detail_url(self.other_todo)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {'title': 'x'}, format='json').status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.other_todo.refresh_from_db()
        self.assertEqual(self.other_todo.title, 'Not mine')
