from django.urls import reverse
from rest_framework.test import APITestCase


class DocsTests(APITestCase):
    def test_docs_page_is_public(self):
        response = self.client.get(reverse('docs'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'swagger-ui')

    def test_schema_lists_all_endpoints(self):
        response = self.client.get(reverse('schema'), {'format': 'json'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()['paths']), {
            '/todo/', '/todo/{id}/', '/category/', '/category/{id}/',
            '/auth/register/', '/auth/login/', '/auth/logout/',
        })
