from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class DashboardViewTests(TestCase):
	def test_anonymous_redirects_to_login(self):
		resp = self.client.get(reverse('dashboard'))
		# Should redirect to login page
		self.assertEqual(resp.status_code, 302)
		self.assertIn(reverse('login'), resp.url)

	def test_authenticated_user_gets_dashboard(self):
		user = User.objects.create_user(username='testuser', password='testpass')
		self.client.login(username='testuser', password='testpass')
		resp = self.client.get(reverse('dashboard'))
		self.assertEqual(resp.status_code, 200)
		self.assertContains(resp, 'Welcome to Your Finance Dashboard')

