from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Category, Todo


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

    def test_due_date_and_priority(self):
        response = self.client.post(self.list_url, {'title': 'Plain'}, format='json')
        self.assertEqual(response.data['priority'], 'medium')
        self.assertIsNone(response.data['due_date'])
        self.assertIsNone(response.data['category'])

        data = {'title': 'Urgent', 'priority': 'high', 'due_date': '2027-01-15'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['priority'], 'high')
        self.assertEqual(response.data['due_date'], '2027-01-15')

    def test_rejects_invalid_due_date_and_priority(self):
        for data in ({'priority': 'urgent'}, {'due_date': 'tomorrow'}):
            response = self.client.patch(self.detail_url(self.todo), data, format='json')
            self.assertEqual(response.status_code, 400)
            self.assertEqual(list(response.data), list(data))


class CategoryTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='Str0ng-pass-1')
        self.other = User.objects.create_user('bob', password='Str0ng-pass-2')
        self.work = Category.objects.create(name='Work', user=self.user)
        self.other_category = Category.objects.create(name='Private', user=self.other)
        self.todo = Todo.objects.create(title='Mine', user=self.user)
        self.list_url = reverse('category-list')
        self.client.force_authenticate(self.user)

    def detail_url(self, category):
        return reverse('category-detail', args=[category.pk])

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.list_url).status_code, 401)

    def test_create_and_list_own_categories(self):
        response = self.client.post(self.list_url, {'name': 'Home'}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Category.objects.get(pk=response.data['id']).user, self.user)
        response = self.client.get(self.list_url)
        self.assertEqual([c['name'] for c in response.data['results']], ['Home', 'Work'])

    def test_names_are_unique_per_user(self):
        response = self.client.post(self.list_url, {'name': 'Work'}, format='json')
        self.assertEqual(response.status_code, 400)
        # Another user's name is fine, and so is saving a category unchanged
        response = self.client.post(self.list_url, {'name': 'Private'}, format='json')
        self.assertEqual(response.status_code, 201)
        response = self.client.put(self.detail_url(self.work), {'name': 'Work'}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_cannot_access_another_users_category(self):
        url = self.detail_url(self.other_category)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {'name': 'x'}, format='json').status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_todo_only_accepts_own_category(self):
        url = reverse('todo-detail', args=[self.todo.pk])
        response = self.client.patch(url, {'category': self.work.pk}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['category'], self.work.pk)

        response = self.client.patch(url, {'category': self.other_category.pk}, format='json')
        self.assertEqual(response.status_code, 400)
        response = self.client.post(
            reverse('todo-list'), {'title': 'x', 'category': self.other_category.pk}, format='json')
        self.assertEqual(response.status_code, 400)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.category, self.work)

    def test_deleting_category_keeps_todos(self):
        self.todo.category = self.work
        self.todo.save()
        self.assertEqual(self.client.delete(self.detail_url(self.work)).status_code, 204)
        self.todo.refresh_from_db()
        self.assertIsNone(self.todo.category)
