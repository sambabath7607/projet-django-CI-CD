from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from .forms import ProduitForm
from .models import Produit


def accueil(request):
    if request.method == "POST":
        if not request.user.is_staff:
            raise PermissionDenied
        form = ProduitForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(f"{request.path}#voir")
    else:
        form = ProduitForm()

    produits = Produit.objects.order_by("-id")
    return render(request, "boutique/accueil.html", {
        "produits": produits,
        "form": form,
    })