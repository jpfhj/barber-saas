from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import Barbershop


def get_active_shop(slug):
    shop = get_object_or_404(Barbershop, slug=slug)
    if not shop.is_active:
        raise Http404("Esta página no está disponible.")
    return shop


def shop_page(request, slug):
    shop = get_active_shop(slug)
    context = {
        "shop": shop,
        "services": shop.services.filter(is_active=True),
        "barbers": shop.barbers.filter(is_active=True),
    }
    return render(request, f"shops/templates/{shop.template}.html", context)
