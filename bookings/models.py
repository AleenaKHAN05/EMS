
from datetime import timedelta

from django.db import models
from django.utils import timezone


def booking_expiry():
    return timezone.now() + timedelta(hours=48)


class BookingRequest(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('alternative_proposed', 'Alternative Proposed'),
        ('confirmed', 'Confirmed'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
        ('withdrawn', 'Withdrawn'),
    ]

    SESSION_CHOICES = [
        ('full_day', 'Full Day'),
        ('morning', 'Morning'),
        ('evening', 'Evening'),
    ]

    customer = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='booking_requests'
    )

    space = models.ForeignKey(
        'venues.VenueSpace',
        on_delete=models.CASCADE,
        related_name='booking_requests'
    )

    requested_date = models.DateField()

    session = models.CharField(
        max_length=20,
        choices=SESSION_CHOICES
    )

    guest_count = models.PositiveIntegerField()

    event_type = models.CharField(max_length=100)

    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='pending'
    )

    proposed_date = models.DateField(
        null=True,
        blank=True
    )

    proposed_session = models.CharField(
        max_length=20,
        choices=SESSION_CHOICES,
        null=True,
        blank=True
    )

    proposed_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    owner_message = models.TextField(blank=True)

    expires_at = models.DateTimeField(default=booking_expiry)

    responded_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Booking Request #{self.id} - {self.customer.username}"

class Message(models.Model):

    sender = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )

    receiver = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='received_messages'
    )

    venue = models.ForeignKey(
        'venues.Venue',
        on_delete=models.CASCADE,
        related_name='messages'
    )

    booking_request = models.ForeignKey(
        BookingRequest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages'
    )

    message_text = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.username}"

