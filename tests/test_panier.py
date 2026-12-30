"""Tests du panier."""

from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock


def nouveau_panier() -> Panier:
    return Panier(Client("Youssef Alaoui", "youssef@example.ma", "Casablanca"))


def huile(stock: int = 10) -> ProduitEnStock:
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), stock)


def tajine(stock: int = 5) -> ProduitEnStock:
    return ProduitEnStock("POT-12", "Tajine de Safi", Decimal("220.00"), stock)


def test_panier_neuf_vide() -> None:
    panier = nouveau_panier()
    assert panier.est_vide()
    assert panier.nombre_articles() == 0
    assert panier.sous_total() == Decimal("0")


def test_ajouter() -> None:
    panier = nouveau_panier()
    panier.ajouter(huile(), 2)
    assert panier.nombre_articles() == 2
    assert panier.sous_total() == Decimal("299.80")


def test_ajouter_cumule() -> None:
    panier = nouveau_panier()
    produit = huile()
    panier.ajouter(produit, 1)
    panier.ajouter(produit, 2)
    assert len(panier.lignes) == 1
    assert panier.quantite_de(produit) == 3


def test_ajouter_depasse_le_stock() -> None:
    panier = nouveau_panier()
    produit = huile(stock=3)
    panier.ajouter(produit, 2)
    with pytest.raises(StockInsuffisant):
        panier.ajouter(produit, 2)
    assert panier.quantite_de(produit) == 2


def test_ajouter_quantite_zero() -> None:
    panier = nouveau_panier()
    with pytest.raises(QuantiteInvalide):
        panier.ajouter(huile(), 0)


def test_panier_ne_reserve_pas() -> None:
    panier = nouveau_panier()
    produit = huile(stock=10)
    panier.ajouter(produit, 4)
    assert produit.stock == 10


def test_retirer_partie_puis_tout() -> None:
    panier = nouveau_panier()
    produit = huile()
    panier.ajouter(produit, 3)
    panier.retirer(produit, 1)
    assert panier.quantite_de(produit) == 2
    panier.retirer(produit)
    assert panier.est_vide()


def test_retirer_absent() -> None:
    panier = nouveau_panier()
    with pytest.raises(KeyError):
        panier.retirer(huile())


def test_changer_quantite() -> None:
    panier = nouveau_panier()
    produit = tajine(stock=5)
    panier.ajouter(produit, 1)
    panier.changer_quantite(produit, 4)
    assert panier.quantite_de(produit) == 4
    with pytest.raises(StockInsuffisant):
        panier.changer_quantite(produit, 6)


def test_sous_total_multi_lignes() -> None:
    panier = nouveau_panier()
    panier.ajouter(huile(), 2)
    panier.ajouter(tajine(), 1)
    assert panier.sous_total() == Decimal("519.80")
