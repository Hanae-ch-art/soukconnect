"""Tests des politiques de remise."""

from decimal import Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock
from soukconnect.remise import RemisePro, RemiseRamadan, SansRemise


def test_sans_remise() -> None:
    assert SansRemise().appliquer(Decimal("100")) == Decimal("100")


def test_remise_ramadan() -> None:
    assert RemiseRamadan().appliquer(Decimal("200")) == Decimal("170.00")


def test_remise_pro_arrondie() -> None:
    assert RemisePro().appliquer(Decimal("149.95")) == Decimal("134.96")


def test_commande_avec_remise() -> None:
    client = Client("Hôtel Mogador", "achats@hotel.ma", "Essaouira", est_pro=True)
    huile = ProduitEnStock("ARG-250", "Huile d'argan", Decimal("149.90"), 50)
    panier = Panier(client)
    panier.ajouter(huile, 10)
    commande = Commande.depuis_panier(panier, remise=RemisePro())
    assert commande.sous_total() == Decimal("1349.10")
    assert commande.frais_livraison() == Decimal("0")
