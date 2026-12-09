from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import SignUpForm, BookForm, InquiryForm, ProfileForm
from .models import Book, BookInquiry

def home(request):
    featured = Book.objects.filter(availability=Book.Availability.AVAILABLE)[:3]
    return render(request, "books/home.html", {
        "featured": featured, "book_count": Book.objects.count(),
        "member_count": __import__("django.contrib.auth.models", fromlist=["User"]).User.objects.count()
    })

def catalog(request):
    books = Book.objects.select_related("owner").all()
    query = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "").strip()
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query) |
                             Q(isbn__icontains=query) | Q(subject__icontains=query))
    if subject:
        books = books.filter(subject__iexact=subject)
    subjects = Book.objects.order_by("subject").values_list("subject", flat=True).distinct()
    page_obj = Paginator(books, 6).get_page(request.GET.get("page"))
    return render(request, "books/catalog.html", {
        "page_obj": page_obj, "books": page_obj.object_list, "query": query,
        "subject": subject, "subjects": subjects
    })

def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("owner"), pk=pk)
    form = InquiryForm()
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.book = book
            inquiry.requester = request.user
            inquiry.save()
            messages.success(request, "Your request has been sent to the book owner.")
            return redirect("book_detail", pk=book.pk)
    return render(request, "books/book_detail.html", {"book": book, "form": form})

@login_required
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.full_clean()
        book.save()
        messages.success(request, "Your book listing is now live.")
        return redirect("book_detail", pk=book.pk)
    return render(request, "books/book_form.html", {"form": form, "heading": "List a book", "button": "Publish listing"})

@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id:
        messages.error(request, "You can only edit your own listings.")
        return redirect("book_detail", pk=book.pk)
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        updated.full_clean()
        updated.save()
        messages.success(request, "Listing updated.")
        return redirect("book_detail", pk=book.pk)
    return render(request, "books/book_form.html", {"form": form, "heading": "Edit listing", "button": "Save changes"})

@login_required
@require_POST
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id:
        messages.error(request, "You can only delete your own listings.")
        return redirect("book_detail", pk=book.pk)
    book.delete()
    messages.success(request, "Your listing has been deleted.")
    return redirect("my_listings")

@login_required
def my_listings(request):
    books = Book.objects.filter(owner=request.user)
    page_obj = Paginator(books, 6).get_page(request.GET.get("page"))
    return render(request, "books/my_listings.html", {"page_obj": page_obj, "books": page_obj.object_list})

def signup(request):
    if request.user.is_authenticated:
        return redirect("catalog")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to the exchange community.")
        return redirect("catalog")
    return render(request, "registration/signup.html", {"form": form})

@login_required
def profile(request):
    profile_obj = request.user.profile
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile_obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("profile")
    return render(request, "books/profile.html", {"form": form})
