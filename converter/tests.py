from django.test import TestCase
from django.urls import reverse

class SimpleTests(TestCase):
    def test_index_loads(self):
        resp = self.client.get(reverse('converter:index'))
        self.assertEqual(resp.status_code, 200)
