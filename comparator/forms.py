from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class ProductSearchForm(forms.Form):
    query = forms.CharField(
        max_length=255,
        label="Product Name",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search product, e.g. iPhone 15",
            }
        ),
    )
    sort_by = forms.ChoiceField(
        choices=(("low_to_high", "Price: Low to High"), ("high_to_low", "Price: High to Low")),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    website_filter = forms.ChoiceField(
        choices=(("all", "All Websites"), ("Amazon", "Amazon"), ("Flipkart", "Flipkart")),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class RegisterForm(UserCreationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"class": "form-control"}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ("username", "password1", "password2")


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={"class": "form-control"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
