import re

from django import forms
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from .models import Comment, Message, Post, Profile, Story

USERNAME_RE = re.compile(r"^[a-z0-9._]{3,30}$")

# Usernames that would clash with site URLs such as /explore/ or /about/.
RESERVED_USERNAMES = {
    "accounts", "admin", "about", "create", "direct", "explore", "help", "media",
    "notifications", "p", "privacy", "static", "stories", "search", "home",
}


def validate_image_size(image):
    if image and image.size > settings.MAX_UPLOAD_SIZE:
        limit_mb = settings.MAX_UPLOAD_SIZE // (1024 * 1024)
        raise forms.ValidationError(f"Image is too large. The limit is {limit_mb} MB.")


class SignUpForm(forms.Form):
    email = forms.EmailField(label="Email address", max_length=254)
    full_name = forms.CharField(label="Full name", max_length=100)
    username = forms.CharField(label="Username", max_length=30)
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Another account is using this email.")
        return email

    def clean_full_name(self):
        name = self.cleaned_data["full_name"].strip()
        if not name:
            raise forms.ValidationError("Please enter your full name.")
        return name

    def clean_username(self):
        username = self.cleaned_data["username"].strip().lower()
        if not USERNAME_RE.match(username):
            raise forms.ValidationError(
                "Usernames can only use lowercase letters, numbers, underscores and periods (3–30 characters)."
            )
        if username in RESERVED_USERNAMES:
            raise forms.ValidationError("This username isn't available. Please try another.")
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("A user with that username already exists.")
        return username

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Passwords do not match.")
        elif p1:
            temp_user = User(username=cleaned.get("username", ""), email=cleaned.get("email", ""))
            try:
                validate_password(p1, temp_user)
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        return cleaned

    def save(self):
        data = self.cleaned_data
        # create_user hashes the password; it is never stored as plain text.
        user = User.objects.create_user(
            username=data["username"], email=data["email"], password=data["password1"]
        )
        user.profile.full_name = data["full_name"]
        user.profile.save()
        return user


class LoginForm(forms.Form):
    login = forms.CharField(label="Username or email", max_length=254)
    password = forms.CharField(label="Password", widget=forms.PasswordInput)

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        login, password = cleaned.get("login"), cleaned.get("password")
        if login and password:
            login = login.strip()
            lookup = {"email__iexact": login} if "@" in login else {"username__iexact": login}
            match = User.objects.filter(**lookup).first()
            username = match.username if match else login
            self.user = authenticate(self.request, username=username, password=password)
            if self.user is None:
                raise forms.ValidationError(
                    "Sorry, your password was incorrect. Please double-check your password."
                )
        return cleaned


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["image", "caption", "location"]
        widgets = {
            "caption": forms.Textarea(attrs={"rows": 5, "placeholder": "Write a caption… use #hashtags"}),
            "location": forms.TextInput(attrs={"placeholder": "Add location"}),
        }

    def clean_image(self):
        image = self.cleaned_data.get("image")
        validate_image_size(image)
        return image


class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ["image"]

    def clean_image(self):
        image = self.cleaned_data.get("image")
        validate_image_size(image)
        return image


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {"text": forms.TextInput(attrs={"placeholder": "Add a comment…", "autocomplete": "off"})}
        labels = {"text": "Comment"}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if not text:
            raise forms.ValidationError("Comment cannot be empty.")
        return text


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text"]
        widgets = {"text": forms.TextInput(attrs={"placeholder": "Message…", "autocomplete": "off"})}
        labels = {"text": "Message"}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if not text:
            raise forms.ValidationError("Message cannot be empty.")
        return text


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "full_name", "website", "bio"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}
        labels = {"avatar": "Profile photo", "full_name": "Name"}

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        validate_image_size(avatar)
        return avatar


class AccountForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["email"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not email:
            raise forms.ValidationError("Email is required.")
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Another account is using this email.")
        return email
