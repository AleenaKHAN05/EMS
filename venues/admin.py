
from django.contrib import admin
from .models import Venue, VenueImage, VenueSpace, Availability

admin.site.register(Venue)
admin.site.register(VenueImage)
admin.site.register(VenueSpace)
admin.site.register(Availability)
