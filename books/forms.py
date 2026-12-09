from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Book, BookInquiry, Profile

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True, label="Your name")

    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "subject", "edition", "copies",
                  "availability", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Condition, notes, preferred exchange details…"}),
            "availability": forms.Select(),
        }

    def clean_title(self):
        value = self.cleaned_data["title"].strip()
        if not value:
            raise forms.ValidationError("Please enter the book title.")
        return value

    def clean_author(self):
        value = self.cleaned_data["author"].strip()
        if not value:
            raise forms.ValidationError("Please enter the author's name.")
        return value

class InquiryForm(forms.ModelForm):
    class Meta:
        model = BookInquiry
        fields = ["request_type", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4, "placeholder": "Introduce yourself and explain your request…"})}

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise forms.ValidationError("Please add a little more detail (at least 10 characters).")
        return value

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "bio"]
        widgets = {"bio": forms.TextInput(attrs={"placeholder": "A little about your study interests"})}
