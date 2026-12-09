"""Editor del dueño: datos de la página, servicios y barberos."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BarberForm, BarbershopForm, ServiceForm
from .models import Barber, Barbershop, Service


def get_owner_shop(request):
    shop = Barbershop.objects.filter(owner=request.user).first()
    if shop is None:
        raise Http404("No tienes una barbería asignada.")
    return shop


@login_required
def edit_shop(request):
    shop = get_owner_shop(request)
    form = BarbershopForm(request.POST or None, request.FILES or None, instance=shop)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cambios guardados. Ya se ven en tu página.")
        return redirect("panel:edit_shop")
    return render(request, "panel/shop_form.html", {"shop": shop, "form": form, "section": "page"})


# --- Servicios y barberos: mismo patrón, distinta configuración ---

CATALOG = {
    "servicios": {
        "model": Service, "form": ServiceForm, "related": "services",
        "title": "Servicios", "singular": "servicio",
    },
    "barberos": {
        "model": Barber, "form": BarberForm, "related": "barbers",
        "title": "Barberos", "singular": "barbero",
    },
}


def _catalog(kind):
    if kind not in CATALOG:
        raise Http404
    return CATALOG[kind]


@login_required
def item_list(request, kind):
    shop, cfg = get_owner_shop(request), _catalog(kind)
    items = getattr(shop, cfg["related"]).all().order_by("-is_active", "name")
    return render(request, "panel/item_list.html", {"shop": shop, "items": items, "kind": kind, "cfg": cfg, "section": kind})


@login_required
def item_edit(request, kind, pk=None):
    shop, cfg = get_owner_shop(request), _catalog(kind)
    instance = get_object_or_404(cfg["model"], pk=pk, barbershop=shop) if pk else None
    form = cfg["form"](request.POST or None, request.FILES or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.barbershop = shop
        obj.save()
        messages.success(request, f"{cfg['singular'].capitalize()} guardado.")
        return redirect("panel:item_list", kind=kind)
    return render(request, "panel/item_form.html", {"shop": shop, "form": form, "kind": kind, "cfg": cfg, "instance": instance, "section": kind})


@login_required
@require_POST
def item_delete(request, kind, pk):
    shop, cfg = get_owner_shop(request), _catalog(kind)
    obj = get_object_or_404(cfg["model"], pk=pk, barbershop=shop)
    if obj.appointments.exists() if hasattr(obj, "appointments") else obj.appointment_set.exists():
        obj.is_active = False
        obj.save(update_fields=["is_active"])
        messages.success(request, f"Tiene citas registradas, así que se desactivó en lugar de borrarse.")
    else:
        obj.delete()
        messages.success(request, f"{cfg['singular'].capitalize()} eliminado.")
    return redirect("panel:item_list", kind=kind)
