
from datetime import timedelta
from decimal import Decimal
from io import BytesIO
import random

from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from PIL import Image, ImageDraw

from accounts.models import User, Owner
from venues.models import Venue, VenueImage, VenueSpace, Availability
from bookings.models import BookingRequest, Message


class Command(BaseCommand):
    help = "Generate demo data for the EMS project"

    @transaction.atomic
    def handle(self, *args, **options):
        rng = random.Random(42)

        self.stdout.write("Starting EMS dummy data generation...")

        # -------------------------------------------------
        # 1. CREATE OWNER ACCOUNTS AND OWNER PROFILES
        # -------------------------------------------------

        owners = []

        for i in range(1, 6):
            username = f"demo_owner_{i}"

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"owner{i}@ems-demo.com",
                    "role": "owner",
                    "phone_number": f"987650000{i}",
                }
            )

            if created:
                user.set_password("DemoOwner@123")
                user.save()

            owner, created = Owner.objects.get_or_create(
                user=user,
                defaults={
                    "business_name": f"Demo Events Business {i}",
                    "business_address": f"Demo Business Address {i}, Bhopal",
                    "alternate_phone": f"987651000{i}",
                    "verification_status": (
                        "verified" if i % 2 == 0 else "pending"
                    ),
                }
            )

            owners.append(owner)

        self.stdout.write(self.style.SUCCESS(
            "Owner accounts and profiles checked."
        ))

        # -------------------------------------------------
        # 2. CREATE CUSTOMER ACCOUNTS
        # -------------------------------------------------

        customers = []

        for i in range(1, 11):
            username = f"demo_customer_{i}"

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"customer{i}@ems-demo.com",
                    "role": "customer",
                    "phone_number": f"987652000{i}",
                }
            )

            if created:
                user.set_password("DemoCustomer@123")
                user.save()

            customers.append(user)

        self.stdout.write(self.style.SUCCESS(
            "Customer accounts checked."
        ))

        # -------------------------------------------------
        # 3. CREATE VENUES
        # -------------------------------------------------

        venue_names = [
            "Royal Garden",
            "The Grand Palace",
            "Green Valley Resort",
            "Lake View Lawn",
            "Celebration Banquet",
            "Sunshine Marriage Garden",
            "The Royal Orchid",
            "Dreamland Resort",
            "Pearl Banquet Hall",
            "Silver Oak Garden",
            "Golden Era Resort",
            "The Celebration Lawn",
            "Imperial Marriage Hall",
            "Palm Tree Resort",
            "Blue Sky Garden",
            "Heritage Palace",
            "Moonlight Banquet",
            "Rosewood Garden",
            "Grand Celebration Resort",
            "Elite Events Lawn",
        ]

        areas = [
            "Kolar Road",
            "Arera Colony",
            "MP Nagar",
            "Hoshangabad Road",
            "Bawadiya Kalan",
            "Ayodhya Bypass",
            "Lalghati",
            "Airport Road",
            "Berasia Road",
            "Shahpura",
        ]

        venue_types = [
            "Marriage Garden",
            "Banquet Hall",
            "Resort",
            "Lawn",
            "Farmhouse",
        ]

        venues = []

        for i, name in enumerate(venue_names):
            owner = owners[i % len(owners)]

            venue, created = Venue.objects.get_or_create(
                owner=owner,
                name=name,
                defaults={
                    "description": (
                        f"{name} is a demo event venue in Bhopal "
                        "suitable for weddings, parties and other events."
                    ),
                    "venue_type": venue_types[i % len(venue_types)],
                    "address": f"{areas[i % len(areas)]}, Bhopal",
                    "area": areas[i % len(areas)],
                    "city": "Bhopal",
                    "state": "Madhya Pradesh",
                    "pincode": f"4620{10 + i:02d}",
                    "is_approved": i % 5 != 0,
                    "is_active": True,
                }
            )

            venues.append(venue)

        self.stdout.write(self.style.SUCCESS(
            "20 demo venues checked."
        ))

        # -------------------------------------------------
        # 4. CREATE VENUE SPACES
        # -------------------------------------------------

        spaces = []

        for venue in venues:
            space_details = [
                {
                    "name": "Main Hall",
                    "space_type": "hall",
                    "min_capacity": 50,
                    "max_capacity": 300,
                    "pricing_type": "fixed",
                    "base_price": Decimal("75000.00"),
                    "pricing_details": "Demo fixed price for the hall.",
                },
                {
                    "name": "Open Lawn",
                    "space_type": "lawn",
                    "min_capacity": 100,
                    "max_capacity": 500,
                    "pricing_type": "per_plate",
                    "base_price": Decimal("1200.00"),
                    "pricing_details": "Demo price per plate.",
                },
            ]

            for details in space_details:
                space, created = VenueSpace.objects.get_or_create(
                    venue=venue,
                    name=details["name"],
                    defaults={
                        **details,
                        "description": (
                            f"{details['name']} at {venue.name}."
                        ),
                        "is_active": True,
                    }
                )

                spaces.append(space)

        self.stdout.write(self.style.SUCCESS(
            "Venue spaces checked."
        ))

        # -------------------------------------------------
        # 5. CREATE AVAILABILITY RECORDS
        # -------------------------------------------------

        sessions = ["morning", "evening", "full_day"]

        today = timezone.localdate()

        for space in spaces:
            for day_number in range(1, 4):
                session = sessions[day_number - 1]
                available = rng.choice([True, True, False])

                Availability.objects.get_or_create(
                    space=space,
                    date=today + timedelta(days=day_number * 7),
                    session=session,
                    defaults={
                        "is_available": available,
                        "reason": (
                            "" if available else "Demo blocked date"
                        ),
                    }
                )

        self.stdout.write(self.style.SUCCESS(
            "Availability records checked."
        ))

        
        # -------------------------------------------------
        # 6. CREATE PLACEHOLDER VENUE IMAGES
        # -------------------------------------------------

        for venue in venues:
            for image_number in range(1, 3):

                # Use only the filename, not the folder name.
                filename = f"demo_venue_{venue.id}_{image_number}.png"

                # Check whether this demo image already exists.
                image_exists = VenueImage.objects.filter(
                    venue=venue,
                    image__endswith=filename
                ).exists()

                if image_exists:
                    continue

                canvas = Image.new(
                    "RGB",
                    (900, 600),
                    (230, 235, 240)
                )

                draw = ImageDraw.Draw(canvas)

                draw.text(
                    (50, 250),
                    venue.name,
                    fill=(30, 50, 70)
                )

                draw.text(
                    (50, 300),
                    f"Demo Venue Image {image_number}",
                    fill=(60, 80, 100)
                )

                image_buffer = BytesIO()
                canvas.save(image_buffer, format="PNG")

                venue_image = VenueImage(
                    venue=venue,
                    is_primary=(image_number == 1)
                )

                # ImageField automatically adds the venues/ folder.
                venue_image.image.save(
                    filename,
                    ContentFile(image_buffer.getvalue()),
                    save=True
                )

        self.stdout.write(self.style.SUCCESS(
            "Placeholder venue images checked."
        ))

        # -------------------------------------------------
        # 7. CREATE BOOKING REQUESTS
        # -------------------------------------------------

        statuses = [
            "pending",
            "pending",
            "alternative_proposed",
            "confirmed",
            "rejected",
            "expired",
            "withdrawn",
        ]

        booking_requests = []

        for i in range(25):
            customer = customers[i % len(customers)]
            space = spaces[i % len(spaces)]

            requested_date = today + timedelta(days=30 + i)
            session = sessions[i % len(sessions)]
            status = statuses[i % len(statuses)]

            defaults = {
                "guest_count": min(
                    space.max_capacity,
                    max(space.min_capacity, 100 + i * 5)
                ),
                "event_type": [
                    "Wedding",
                    "Birthday Party",
                    "Engagement",
                    "Corporate Event",
                    "Anniversary",
                ][i % 5],
                "message": "This is a demo booking request.",
                "status": status,
            }
            if status == "expired":
                defaults["expires_at"] = timezone.now() - timedelta(days=1)

            if status == "alternative_proposed":
                defaults.update({
                    "proposed_date": requested_date + timedelta(days=2),
                    "proposed_session": "evening",
                    "proposed_price": Decimal("85000.00"),
                    "owner_message": (
                        "Demo alternative date and price offered."
                    ),
                    "responded_at": timezone.now(),
                })

            elif status in ["confirmed", "rejected"]:
                defaults["responded_at"] = timezone.now()

            booking, created = BookingRequest.objects.get_or_create(
                customer=customer,
                space=space,
                requested_date=requested_date,
                session=session,
                defaults=defaults,
            )

            booking_requests.append(booking)

        self.stdout.write(self.style.SUCCESS(
            "25 booking requests checked."
        ))

        # -------------------------------------------------
        # 8. CREATE MESSAGES
        # -------------------------------------------------

        message_texts = [
            "Hello, I am interested in your venue.",
            "Could you please share the pricing details?",
            "Is the venue available on this date?",
            "Can we arrange a venue visit?",
            "Thank you for sharing the details.",
            "Please let me know the available packages.",
            "Can you accommodate 300 guests?",
            "I would like to discuss my event requirements.",
        ]

        for i in range(40):
            booking = booking_requests[i % len(booking_requests)]
            customer = booking.customer
            venue = booking.space.venue
            owner_user = venue.owner.user

            if i % 2 == 0:
                sender = customer
                receiver = owner_user
            else:
                sender = owner_user
                receiver = customer

            message_text = (
                f"{message_texts[i % len(message_texts)]} "
                f"(Demo message {i + 1})"
            )

            Message.objects.get_or_create(
                sender=sender,
                receiver=receiver,
                venue=venue,
                message_text=message_text,
                defaults={
                    "booking_request": booking,
                    "is_read": i % 3 == 0,
                }
            )

        # -------------------------------------------------
        # 9. PRINT FINAL DATABASE COUNTS
        # -------------------------------------------------

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            "EMS DEMO DATA GENERATION COMPLETED!"
        ))

        self.stdout.write(f"Demo owners: {Owner.objects.filter(user__username__startswith='demo_owner_').count()}")
        self.stdout.write(f"Demo customers: {User.objects.filter(username__startswith='demo_customer_').count()}")
        self.stdout.write(f"Demo venues: {Venue.objects.filter(name__in=venue_names).count()}")
        self.stdout.write(f"Demo venue spaces: {VenueSpace.objects.filter(venue__in=venues).count()}")
        self.stdout.write(f"Demo venue images: {VenueImage.objects.filter(venue__in=venues).count()}")
        self.stdout.write(f"Demo availability: {Availability.objects.filter(space__in=spaces).count()}")
        self.stdout.write(f"Demo booking requests: {BookingRequest.objects.filter(space__in=spaces, customer__in=customers).count()}")
        self.stdout.write(f"Demo messages: {Message.objects.filter(venue__in=venues, sender__in=customers).count() + Message.objects.filter(venue__in=venues, receiver__in=customers).count()}")
