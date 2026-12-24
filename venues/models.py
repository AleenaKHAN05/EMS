
from django.db import models


class Venue(models.Model):

    owner = models.ForeignKey(
        'accounts.Owner',
        on_delete=models.CASCADE,
        related_name='venues'
    )

    name = models.CharField(max_length=150)

    description = models.TextField()

    venue_type = models.CharField(
        max_length=50
    )

    address = models.TextField()

    area = models.CharField(max_length=100)

    city = models.CharField(max_length=100, default='Bhopal')

    state = models.CharField(max_length=100, default='Madhya Pradesh')

    pincode = models.CharField(max_length=10)

    is_approved = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    
class VenueImage(models.Model):

    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(
        upload_to='venues/'
    )

    is_primary = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.venue.name}"


class VenueSpace(models.Model):

    SPACE_TYPES = [
        ('hall', 'Hall'),
        ('lawn', 'Lawn'),
        ('poolside', 'Poolside'),
        ('rooftop', 'Rooftop'),
        ('other', 'Other'),
    ]

    PRICING_TYPES = [
        ('fixed', 'Fixed Price'),
        ('per_plate', 'Per Plate'),
        ('package', 'Package'),
        ('starting_from', 'Starting From'),
        ('on_request', 'Price on Request'),
    ]

    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name='spaces'
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    space_type = models.CharField(
        max_length=30,
        choices=SPACE_TYPES
    )

    min_capacity = models.PositiveIntegerField(default=1)

    max_capacity = models.PositiveIntegerField()

    pricing_type = models.CharField(
        max_length=30,
        choices=PRICING_TYPES
    )

    base_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    pricing_details = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.venue.name} - {self.name}"

class Availability(models.Model):

    SESSION_CHOICES = [
        ('full_day', 'Full Day'),
        ('morning', 'Morning'),
        ('evening', 'Evening'),
    ]

    space = models.ForeignKey(
        VenueSpace,
        on_delete=models.CASCADE,
        related_name='availability'
    )

    date = models.DateField()

    session = models.CharField(
        max_length=20,
        choices=SESSION_CHOICES
    )

    is_available = models.BooleanField(default=False)

    reason = models.CharField(
        max_length=255,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['space', 'date', 'session'],
                name='unique_space_date_session'
            )
        ]

    def __str__(self):
        return f"{self.space.name} - {self.date} - {self.session}"
