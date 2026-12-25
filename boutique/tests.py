from django.test import TestCase

from .models import Produit


class AccueilTest(TestCase):
    def test_affiche_les_produits(self):
        Produit.objects.create(nom="clavier")
        reponse = self.client.get("/")
        self.assertContains(reponse, "clavier")



