from django.contrib import admin
from .models import MenuItem, Booking


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'category', 'inventory', 'featured']
    list_filter = ['category', 'featured']
    search_fields = ['title', 'description']
    list_editable = ['price', 'inventory', 'featured']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'reservation_date', 'reservation_slot', 'guest_number', 'status']
    list_filter = ['status', 'reservation_date']
    search_fields = ['first_name', 'last_name']
    date_hierarchy = 'reservation_date'
