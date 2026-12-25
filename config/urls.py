from django.urls import path

from boutique.views import accueil

urlpatterns = [path("", accueil)]
