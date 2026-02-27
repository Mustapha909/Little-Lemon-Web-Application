from django.db import models


class MenuItem(models.Model):
    """Represents an item on the Little Lemon restaurant menu."""
    title = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    inventory = models.SmallIntegerField(default=0)
    description = models.TextField(blank=True, default='')
    category = models.CharField(max_length=100, blank=True, default='')
    featured = models.BooleanField(default=False)
    image = models.ImageField(upload_to='menu_images/', blank=True, null=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return f'{self.title} — ${self.price}'


class Booking(models.Model):
    """Represents a table booking at Little Lemon."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    first_name = models.CharField(max_length=200)
    last_name = models.CharField(max_length=200, blank=True, default='')
    guest_number = models.SmallIntegerField()
    comment = models.CharField(max_length=1000, blank=True, default='')
    reservation_date = models.DateField()
    reservation_slot = models.SmallIntegerField(default=10)  # hour of day (24h)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['reservation_date', 'reservation_slot']

    def __str__(self):
        return f'{self.first_name} {self.last_name} — {self.reservation_date} at {self.reservation_slot}:00'
