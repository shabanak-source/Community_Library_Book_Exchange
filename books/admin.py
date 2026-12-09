from django.contrib import admin
from .models import Book, BookInquiry, Profile

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "subject", "availability", "owner", "created_at")
    list_filter = ("availability", "subject")
    search_fields = ("title", "author", "isbn", "owner__username")

admin.site.register(BookInquiry)
admin.site.register(Profile)
