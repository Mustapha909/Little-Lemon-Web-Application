from django.shortcuts import render
from rest_framework import generics, viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.models import User

from .models import MenuItem, Booking
from .serializers import MenuItemSerializer, BookingSerializer, UserSerializer


# ─── HTML Views ──────────────────────────────────────────────────────────────

def index(request):
    """Landing page – serves static HTML content via Django."""
    menu_items = MenuItem.objects.filter(featured=True)[:6]
    return render(request, 'index.html', {'menu_items': menu_items})


def about(request):
    return render(request, 'about.html')


def menu_page(request):
    menu_items = MenuItem.objects.all()
    return render(request, 'menu.html', {'menu_items': menu_items})


def booking_page(request):
    return render(request, 'booking.html')


# ─── Authentication / Registration API ───────────────────────────────────────

class RegisterView(generics.CreateAPIView):
    """Register a new user. POST /auth/register/"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


class CurrentUserView(generics.RetrieveUpdateAPIView):
    """Get / update current authenticated user. GET|PATCH /auth/me/"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# ─── Menu API ─────────────────────────────────────────────────────────────────

class MenuItemListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/menu/       – List all menu items (public)
    POST /api/menu/       – Create a menu item (authenticated)
    """
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]


class MenuItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/menu/<pk>/  – Retrieve a menu item (public)
    PUT    /api/menu/<pk>/  – Update a menu item (authenticated)
    PATCH  /api/menu/<pk>/  – Partial update (authenticated)
    DELETE /api/menu/<pk>/  – Delete a menu item (authenticated)
    """
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]


# ─── Booking API ──────────────────────────────────────────────────────────────

class BookingListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/bookings/  – List all bookings (authenticated)
    POST /api/bookings/  – Create a booking (authenticated)
    """
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Booking.objects.all()
        date = self.request.query_params.get('date')
        if date:
            qs = qs.filter(reservation_date=date)
        return qs


class BookingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/bookings/<pk>/  – Retrieve a booking
    PUT    /api/bookings/<pk>/  – Update a booking
    PATCH  /api/bookings/<pk>/  – Partial update
    DELETE /api/bookings/<pk>/  – Cancel/delete a booking
    """
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
