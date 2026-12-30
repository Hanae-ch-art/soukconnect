"""Tests de la hiérarchie des produits."""

from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.panier import Panier
from soukconnect.produit import (
    Produit,
    ProduitEnStock,
    ProduitNumerique,
    ProduitSurMesure,
)

ZARBIA = Cooperative("Coopérative Zarbia", "Azilal")
YOUSSEF = Client("Youssef Alaoui", "youssef@example.ma", "Casablanca")


def tajine() -> ProduitEnStock:
    return ProduitEnStock("POT-12", "Tajine de Safi", Decimal("220"), 5, poids_kg=Decimal("2.5"))


def tapis_sur_mesure() -> ProduitSurMesure:
    return ProduitSurMesure(
        "TAP-90", "Tapis Azilal sur mesure", Decimal("2400"), 21, Decimal("6"), ZARBIA
    )


def atelier_en_ligne() -> ProduitNumerique:
    return ProduitNumerique("ATL-01", "Atelier en ligne : initiation au tissage", Decimal("150"))


def test_produit_est_abstrait() -> None:
    with pytest.raises(TypeError):
        Produit("ABC-123", "Générique", Decimal("10"))  # type: ignore[abstract]


def test_sur_mesure_toujours_disponible() -> None:
    assert tapis_sur_mesure().est_disponible(50)


def test_delai_sur_mesure() -> None:
    assert tapis_sur_mesure().delai_livraison_jours() == 24


def test_numerique_poids_et_delai_zero() -> None:
    atelier = atelier_en_ligne()
    assert atelier.poids_kg == Decimal("0")
    assert atelier.delai_livraison_jours() == 0


@pytest.mark.parametrize(
    "produit",
    [tajine(), tapis_sur_mesure(), atelier_en_ligne()],
    ids=lambda p: type(p).__name__,
)
def test_substitution_de_liskov(produit: Produit) -> None:
    panier = Panier(YOUSSEF)
    panier.ajouter(produit, 1)
    commande = Commande.depuis_panier(panier)
    assert commande.frais_livraison() >= 0
    assert commande.delai_livraison_jours() >= 0


def test_commande_numerique_sans_frais() -> None:
    panier = Panier(YOUSSEF)
    panier.ajouter(atelier_en_ligne(), 1)
    commande = Commande.depuis_panier(panier)
    assert commande.frais_livraison() == Decimal("0")


def test_delai_commande_produit_le_plus_long() -> None:
    panier = Panier(YOUSSEF)
    panier.ajouter(tajine(), 1)
    panier.ajouter(tapis_sur_mesure(), 1)
    commande = Commande.depuis_panier(panier)
    assert commande.delai_livraison_jours() == 24


def test_valeur_stock_polymorphe() -> None:
    cooperative = Cooperative("Coopérative Zarbia", "Azilal")
    produit_tajine = ProduitEnStock(
        "POT-12", "Tajine de Safi", Decimal("220"), 5, cooperative, poids_kg=Decimal("2.5")
    )
    tapis = ProduitSurMesure(
        "TAP-90", "Tapis Azilal sur mesure", Decimal("2400"), 21, Decimal("6"), cooperative
    )
    cooperative.publier(produit_tajine)
    cooperative.publier(tapis)
    assert cooperative.valeur_stock() == Decimal("1100")
