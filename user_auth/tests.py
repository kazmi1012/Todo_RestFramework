from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    credentials = {'username': 'alice', 'password': 'Str0ng-pass-1'}

    def test_register_hashes_password_and_returns_working_token(self):
        response = self.client.post(reverse('register'), self.credentials, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertNotIn('password', response.data)
        user = User.objects.get(username='alice')
        self.assertTrue(user.check_password(self.credentials['password']))
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {response.data['token']}")
        self.assertEqual(self.client.get(reverse('todo-list')).status_code, 200)

    def test_register_rejects_weak_password_and_duplicate_username(self):
        response = self.client.post(
            reverse('register'), {'username': 'bob', 'password': '123'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('password', response.data)
        User.objects.create_user(**self.credentials)
        response = self.client.post(reverse('register'), self.credentials, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('username', response.data)

    def test_login(self):
        User.objects.create_user(**self.credentials)
        response = self.client.post(reverse('login'), self.credentials, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.data)
        response = self.client.post(
            reverse('login'), {'username': 'alice', 'password': 'wrong'}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_logout_invalidates_token(self):
        User.objects.create_user(**self.credentials)
        token = self.client.post(reverse('login'), self.credentials, format='json').data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')
        self.assertEqual(self.client.post(reverse('logout')).status_code, 204)
        self.assertEqual(self.client.get(reverse('todo-list')).status_code, 401)
