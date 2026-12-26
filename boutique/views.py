from django.http import HttpResponse
from django.utils.html import escape

from .models import Produit


def accueil(request):
    noms = ", ".join(p.nom for p in Produit.objects.all())
    return HttpResponse(f"Produits : {escape(noms)}")



