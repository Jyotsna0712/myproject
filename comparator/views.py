from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.text import slugify
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from .forms import LoginForm, ProductSearchForm, RegisterForm
from .models import PriceEntry, Product
from .serializers import ProductSerializer
from .services.comparator_service import search_product_prices


def register_view(request):
    if request.user.is_authenticated:
        return redirect("comparator:search")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("comparator:search")
    return render(request, "auth/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect(reverse("admin:index"))
        return redirect("comparator:search")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect(reverse("admin:index"))
            return redirect("comparator:search")
        messages.error(request, "Invalid username or password.")
    return render(request, "auth/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("comparator:login")


def _save_search_results(query, results):
    product, _ = Product.objects.get_or_create(
        name=query,
        defaults={"slug": slugify(query)},
    )
    product.last_searched_at = timezone.now()
    product.save(update_fields=["last_searched_at"])

    for row in results:
        if row.get("price") is None:
            continue
        PriceEntry.objects.create(
            product=product,
            website=row["website"],
            product_name=row["product_name"][:500],
            price=row["price"],
            original_price=row.get("original_price"),
            discount_percentage=row.get("discount_percentage"),
            product_link=row["product_link"],
            offers=row.get("offers", ""),
        )
    return product


@login_required(login_url="comparator:login")
def search_view(request):
    form = ProductSearchForm(request.GET or None)
    results = []
    query = ""
    lowest_price = None
    average_price = None

    if form.is_valid() and form.cleaned_data.get("query"):
        query = form.cleaned_data["query"]
        data = search_product_prices(query)
        results = data["results"]
        lowest_price = data["lowest_price"]
        average_price = data["average_price"]

        website_filter = form.cleaned_data.get("website_filter") or "all"
        sort_by = form.cleaned_data.get("sort_by") or "low_to_high"

        if website_filter != "all":
            results = [row for row in results if row.get("website") == website_filter]

        results = sorted(
            results,
            key=lambda r: r.get("price") or 0,
            reverse=sort_by == "high_to_low",
        )

        if results:
            _save_search_results(query, results)
        else:
            messages.warning(request, "Product not found. Try a different keyword.")

    context = {
        "form": form,
        "query": query,
        "results": results,
        "lowest_price": lowest_price,
        "average_price": average_price,
    }
    return render(request, "comparator/search.html", context)


def home_redirect(request):
    if request.user.is_authenticated:
        return redirect("comparator:search")
    return render(request, "comparator/home.html")


class ProductSearchAPIView(APIView):
    def get(self, request):
        query = request.query_params.get("query", "").strip()
        if not query:
            return Response({"detail": "query parameter is required"}, status=400)

        data = search_product_prices(query)
        product = _save_search_results(query, data["results"])
        serializer = ProductSerializer(product)
        return Response(
            {
                "query": query,
                "lowest_price": data["lowest_price"],
                "average_price": data["average_price"],
                "product": serializer.data,
                "results": data["results"],
            }
        )


class RecentSearchesAPIView(APIView):
    def get(self, request):
        products = Product.objects.prefetch_related(
            Prefetch("price_entries", queryset=PriceEntry.objects.order_by("-timestamp")[:5])
        ).order_by("-last_searched_at")[:10]
        return Response(ProductSerializer(products, many=True).data)
