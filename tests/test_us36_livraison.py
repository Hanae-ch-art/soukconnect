"""US-36 : frais de livraison par ville (tests d'acceptation)."""

from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.livraison import LivraisonParVille
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock, ProduitNumerique


@pytest.mark.parametrize(
    ("ville", "quantite", "frais"),
    [
        ("Casablanca", 1, Decimal("25")),
        ("rabat", 1, Decimal("25")),
        ("Fès", 1, Decimal("35")),
        ("Settat", 1, Decimal("35")),
        ("Casablanca", 4, Decimal("0")),
    ],
)
def test_frais_par_ville(ville: str, quantite: int, frais: Decimal) -> None:
    client = Client("Youssef Alaoui", "youssef@example.ma", ville)
    huile = ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 20)
    panier = Panier(client)
    panier.ajouter(huile, quantite)
    commande = Commande.depuis_panier(panier, livraison=LivraisonParVille())
    assert commande.frais_livraison() == frais


def test_produit_numerique_gratuit(youssef: Client, atelier_en_ligne: ProduitNumerique) -> None:
    panier = Panier(youssef)
    panier.ajouter(atelier_en_ligne, 1)
    commande = Commande.depuis_panier(panier, livraison=LivraisonParVille())
    assert commande.frais_livraison() == Decimal("0")
