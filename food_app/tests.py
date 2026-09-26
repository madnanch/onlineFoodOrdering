from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Restaurant, Category, MenuItem, Order, OrderItem, Favorite
from django.core.management import call_command
from io import StringIO
import os
from django.conf import settings
from unittest.mock import patch
from decimal import Decimal

class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpassword123')

    def test_positive_login(self):
        # TC1.2 (Login)
        response = self.client.post(reverse('login'), {'username': 'testuser', 'password': 'testpassword123'})
        self.assertRedirects(response, reverse('dashboard'))

    def test_negative_login(self):
        # TC1.8 (Login - Invalid Credentials)
        response = self.client.post(reverse('login'), {'username': 'testuser', 'password': 'wrongpassword'})
        self.assertEqual(response.status_code, 200) # Form re-renders with error
        self.assertContains(response, "Please enter a correct username and password")

    def test_protected_dashboard(self):
        # TC1.9 (Protected Routes)
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, '/login/?next=/dashboard/')

class MenuAndOrderTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='customer', password='password')
        self.owner = User.objects.create_user(username='owner', password='password')
        self.restaurant = Restaurant.objects.create(name='Test Rest', owner=self.owner, address='123 St')
        self.category = Category.objects.create(name='Main Course')
        self.item = MenuItem.objects.create(
            restaurant=self.restaurant,
            category=self.category,
            name='Burger',
            description='Tasty',
            price=5.99,
            is_available=True
        )

    def test_browse_restaurants(self):
        # TC2.1
        response = self.client.get(reverse('restaurant_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Rest')

    def test_add_to_cart_and_checkout(self):
        self.client.login(username='customer', password='password')
        
        # TC2.3 Add to Cart
        response = self.client.get(reverse('add_to_cart', args=[self.item.id]))
        self.assertRedirects(response, reverse('view_cart'))
        
        # View Cart
        response = self.client.get(reverse('view_cart'))
        self.assertContains(response, 'Burger')
        
        # TC2.6 Checkout
        response = self.client.post(reverse('checkout'))
        # Should redirect to order status
        order = Order.objects.first()
        self.assertIsNotNone(order)
        self.assertEqual(order.total_price, Decimal('5.99'))
        self.assertRedirects(response, reverse('order_status', args=[order.id]))
        
    def test_negative_checkout_empty_cart(self):
        # TC2.9 Empty Cart Checkout
        self.client.login(username='customer', password='password')
        response = self.client.post(reverse('checkout'))
        self.assertRedirects(response, reverse('restaurant_list'))

    def test_toggle_favorite(self):
        # TC2.5 Toggle Favorite
        self.client.login(username='customer', password='password')
        response = self.client.get(reverse('toggle_favorite', args=[self.item.id]))
        self.assertRedirects(response, reverse('restaurant_detail', args=[self.restaurant.id]))
        self.assertTrue(Favorite.objects.filter(user=self.user, menu_item=self.item).exists())
        
        # Toggle again to remove
        self.client.get(reverse('toggle_favorite', args=[self.item.id]))
        self.assertFalse(Favorite.objects.filter(user=self.user, menu_item=self.item).exists())

class AnalyticsAndExportTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.staff_user = User.objects.create_user(username='staff', password='pwd', is_staff=True)
        self.normal_user = User.objects.create_user(username='normal', password='pwd')

    def test_positive_analytics_access(self):
        # TC3.1
        self.client.login(username='staff', password='pwd')
        response = self.client.get(reverse('analytics'))
        self.assertEqual(response.status_code, 200)

    def test_negative_analytics_access(self):
        # TC3.5
        self.client.login(username='normal', password='pwd')
        response = self.client.get(reverse('analytics'))
        self.assertRedirects(response, f"/admin/login/?next=/analytics/")
        
    def test_csv_export(self):
        # TC5.1
        self.client.login(username='staff', password='pwd')
        response = self.client.get(reverse('export_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')

class BackupRestoreTests(TestCase):
    @patch('food_app.management.commands.backup_db.shutil.copy2')
    @patch('food_app.management.commands.backup_db.settings.DATABASES')
    def test_backup_command(self, mock_databases, mock_copy2):
        # TC5.3
        mock_databases.__getitem__.return_value = {'NAME': 'dummy.sqlite3'}
        
        out = StringIO()
        call_command('backup_db', stdout=out)
        self.assertIn("Successfully backed up database", out.getvalue())
        self.assertTrue(mock_copy2.called)
