"""
Unit tests for the Little Lemon restaurant application.

Tests cover:
  - MenuItem model
  - Booking model
  - Menu API endpoints (list, create, retrieve, update, delete)
  - Booking API endpoints (list, create, retrieve, update, delete)
  - User registration and token authentication
"""
from decimal import Decimal
from datetime import date

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from .models import MenuItem, Booking
from .serializers import MenuItemSerializer, BookingSerializer


# ─── Model Tests ──────────────────────────────────────────────────────────────

class MenuItemModelTest(TestCase):
    """Tests for the MenuItem model."""

    def setUp(self):
        self.item = MenuItem.objects.create(
            title='Bruschetta',
            price=Decimal('7.99'),
            inventory=20,
            description='Grilled bread with tomatoes',
            category='Starters',
            featured=True,
        )

    def test_menu_item_creation(self):
        self.assertEqual(self.item.title, 'Bruschetta')
        self.assertEqual(self.item.price, Decimal('7.99'))

    def test_menu_item_str(self):
        self.assertIn('Bruschetta', str(self.item))
        self.assertIn('7.99', str(self.item))

    def test_menu_item_default_featured(self):
        item = MenuItem.objects.create(title='Salad', price=Decimal('5.00'), inventory=10)
        self.assertFalse(item.featured)


class BookingModelTest(TestCase):
    """Tests for the Booking model."""

    def setUp(self):
        self.booking = Booking.objects.create(
            first_name='John',
            last_name='Doe',
            guest_number=4,
            reservation_date=date(2026, 3, 15),
            reservation_slot=18,
        )

    def test_booking_creation(self):
        self.assertEqual(self.booking.first_name, 'John')
        self.assertEqual(self.booking.guest_number, 4)

    def test_booking_default_status(self):
        self.assertEqual(self.booking.status, 'pending')

    def test_booking_str(self):
        self.assertIn('John', str(self.booking))
        self.assertIn('Doe', str(self.booking))


# ─── API Tests ────────────────────────────────────────────────────────────────

class UserRegistrationTest(APITestCase):
    """Tests for user registration endpoint."""

    def test_register_user(self):
        url = reverse('register')
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'securePass123',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='testuser').exists())

    def test_register_duplicate_username(self):
        User.objects.create_user(username='existinguser', password='pass')
        url = reverse('register')
        response = self.client.post(url, {'username': 'existinguser', 'password': 'pass'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MenuAPITest(APITestCase):
    """Tests for Menu REST API endpoints."""

    def setUp(self):
        self.user = User.objects.create_user(username='chef', password='pass123')
        self.client = APIClient()
        self.item = MenuItem.objects.create(
            title='Lemon Risotto',
            price=Decimal('14.50'),
            inventory=15,
            category='Mains',
        )

    def _authenticate(self):
        response = self.client.post(
            reverse('token_obtain_pair'),
            {'username': 'chef', 'password': 'pass123'},
            format='json',
        )
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    # ── GET (public) ──

    def test_list_menu_items_public(self):
        url = reverse('menu-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_menu_item_public(self):
        url = reverse('menu-detail', args=[self.item.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Lemon Risotto')

    # ── POST (authenticated) ──

    def test_create_menu_item_authenticated(self):
        self._authenticate()
        url = reverse('menu-list')
        data = {'title': 'Tiramisu', 'price': '6.99', 'inventory': 30, 'category': 'Desserts'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MenuItem.objects.filter(title='Tiramisu').count(), 1)

    def test_create_menu_item_unauthenticated(self):
        url = reverse('menu-list')
        data = {'title': 'Tiramisu', 'price': '6.99', 'inventory': 30}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # ── PATCH / DELETE (authenticated) ──

    def test_update_menu_item(self):
        self._authenticate()
        url = reverse('menu-detail', args=[self.item.pk])
        response = self.client.patch(url, {'price': '15.00'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.item.refresh_from_db()
        self.assertEqual(self.item.price, Decimal('15.00'))

    def test_delete_menu_item(self):
        self._authenticate()
        url = reverse('menu-detail', args=[self.item.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(MenuItem.objects.filter(pk=self.item.pk).exists())


class BookingAPITest(APITestCase):
    """Tests for Table Booking REST API endpoints."""

    def setUp(self):
        self.user = User.objects.create_user(username='guest', password='pass123')
        self.client = APIClient()
        self.booking = Booking.objects.create(
            first_name='Alice',
            last_name='Smith',
            guest_number=2,
            reservation_date=date(2026, 4, 10),
            reservation_slot=19,
        )

    def _authenticate(self):
        response = self.client.post(
            reverse('token_obtain_pair'),
            {'username': 'guest', 'password': 'pass123'},
            format='json',
        )
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_list_bookings_requires_auth(self):
        url = reverse('booking-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_bookings_authenticated(self):
        self._authenticate()
        url = reverse('booking-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_booking(self):
        self._authenticate()
        url = reverse('booking-list')
        data = {
            'first_name': 'Bob',
            'last_name': 'Jones',
            'guest_number': 3,
            'reservation_date': '2026-05-01',
            'reservation_slot': 20,
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_retrieve_booking(self):
        self._authenticate()
        url = reverse('booking-detail', args=[self.booking.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], 'Alice')

    def test_update_booking_status(self):
        self._authenticate()
        url = reverse('booking-detail', args=[self.booking.pk])
        response = self.client.patch(url, {'status': 'confirmed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 'confirmed')

    def test_delete_booking(self):
        self._authenticate()
        url = reverse('booking-detail', args=[self.booking.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_filter_bookings_by_date(self):
        self._authenticate()
        url = reverse('booking-list') + '?date=2026-04-10'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for b in response.data:
            self.assertEqual(b['reservation_date'], '2026-04-10')


# ─── Serializer Tests ─────────────────────────────────────────────────────────

class MenuItemSerializerTest(TestCase):
    def test_serializer_contains_expected_fields(self):
        item = MenuItem.objects.create(title='Pasta', price=Decimal('9.99'), inventory=10)
        serializer = MenuItemSerializer(item)
        self.assertIn('id', serializer.data)
        self.assertIn('title', serializer.data)
        self.assertIn('price', serializer.data)

    def test_serializer_validation(self):
        data = {'title': '', 'price': '10.00', 'inventory': 5}
        serializer = MenuItemSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)


class BookingSerializerTest(TestCase):
    def test_booking_serializer_fields(self):
        booking = Booking.objects.create(
            first_name='Carol',
            guest_number=1,
            reservation_date=date(2026, 6, 1),
            reservation_slot=12,
        )
        serializer = BookingSerializer(booking)
        self.assertIn('reservation_date', serializer.data)
        self.assertIn('status', serializer.data)
