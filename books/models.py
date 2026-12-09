from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone
import os

def validate_isbn(value):
    raw = "".join(ch for ch in value if ch.isdigit() or ch in "Xx")
    if len(raw) == 10:
        digits = raw.upper()
        total = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(digits))
        if total % 11 == 0:
            return
    elif len(raw) == 13 and raw.isdigit():
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(raw))
        if total % 10 == 0:
            return
    raise ValidationError("Enter a valid ISBN-10 or ISBN-13, with or without hyphens.")

def validate_avatar_size(file):
    if file.size > 2 * 1024 * 1024:
        raise ValidationError("Avatar must be 2 MB or smaller.")

def validate_avatar_extension(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise ValidationError("Upload a JPG, PNG, or WEBP image.")

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True,
                               validators=[validate_avatar_extension, validate_avatar_size])
    bio = models.CharField(max_length=180, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

class Book(models.Model):
    class Availability(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"

    title = models.CharField(max_length=180)
    author = models.CharField(max_length=120)
    isbn = models.CharField(max_length=20, validators=[validate_isbn], blank=True)
    subject = models.CharField(max_length=80)
    edition = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(100)])
    copies = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(50)])
    availability = models.CharField(max_length=12, choices=Availability.choices, default=Availability.AVAILABLE)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="book_listings")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()
        if not self.title.strip():
            raise ValidationError({"title": "Title cannot be empty."})
        if not self.author.strip():
            raise ValidationError({"author": "Author cannot be empty."})

    def __str__(self):
        return f"{self.title} — {self.author}"

class BookInquiry(models.Model):
    class RequestType(models.TextChoices):
        BORROW = "borrow", "Borrow"
        SWAP = "swap", "Swap"
        QUESTION = "question", "Ask a question"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="inquiries")
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    request_type = models.CharField(max_length=12, choices=RequestType.choices, default=RequestType.BORROW)
    message = models.TextField(max_length=600)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_request_type_display()} request for {self.book.title}"
