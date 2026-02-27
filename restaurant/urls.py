from django.urls import path
from . import views

urlpatterns = [
    # HTML pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('menu/', views.menu_page, name='menu'),
    path('booking/', views.booking_page, name='booking'),

    # Auth
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/me/', views.CurrentUserView.as_view(), name='current-user'),

    # Menu API
    path('api/menu/', views.MenuItemListCreateView.as_view(), name='menu-list'),
    path('api/menu/<int:pk>/', views.MenuItemDetailView.as_view(), name='menu-detail'),

    # Booking API
    path('api/bookings/', views.BookingListCreateView.as_view(), name='booking-list'),
    path('api/bookings/<int:pk>/', views.BookingDetailView.as_view(), name='booking-detail'),
]
