"""Tests de la commande et de son cycle de vie."""

import re
from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import PanierVide, StockInsuffisant, TransitionInterdite
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock

YOUSSEF = Client("Youssef Alaoui", "youssef@example.ma", "Casablanca")


def huile(stock: int = 10) -> ProduitEnStock:
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), stock)


def tapis(stock: int = 2) -> ProduitEnStock:
    return ProduitEnStock("TAP-01", "Tapis Azilal 2 × 1 m", Decimal("1200.00"), stock)


def commande_de(*achats: tuple[ProduitEnStock, int]) -> Commande:
    panier = Panier(YOUSSEF)
    for produit, quantite in achats:
        panier.ajouter(produit, quantite)
    return Commande.depuis_panier(panier)


def test_numero_format() -> None:
    commande = commande_de((huile(), 1))
    assert re.fullmatch(r"SC-\d{4,}", commande.numero)


def test_numeros_differents() -> None:
    assert commande_de((huile(), 1)).numero != commande_de((huile(), 1)).numero


def test_commander_reserve_et_vide_le_panier() -> None:
    produit = huile(stock=10)
    panier = Panier(YOUSSEF)
    panier.ajouter(produit, 3)
    commande = Commande.depuis_panier(panier)
    assert produit.stock == 7
    assert panier.est_vide()
    assert commande.statut is StatutCommande.EN_ATTENTE


def test_panier_vide() -> None:
    with pytest.raises(PanierVide):
        Commande.depuis_panier(Panier(YOUSSEF))


def test_tout_ou_rien() -> None:
    produit_huile = huile(stock=10)
    produit_tapis = tapis(stock=2)
    panier = Panier(YOUSSEF)
    panier.ajouter(produit_huile, 2)
    panier.ajouter(produit_tapis, 2)
    produit_tapis.reserver(1)
    with pytest.raises(StockInsuffisant):
        Commande.depuis_panier(panier)
    assert produit_huile.stock == 10


def test_prix_fige() -> None:
    produit = huile()
    commande = commande_de((produit, 2))
    produit.prix = Decimal("199.00")
    assert commande.sous_total() == Decimal("299.80")


def test_livraison_sous_le_seuil() -> None:
    commande = commande_de((huile(), 1))
    assert commande.frais_livraison() == Decimal("35")
    assert commande.total() == Decimal("184.90")


def test_livraison_gratuite() -> None:
    commande = commande_de((tapis(), 1))
    assert commande.frais_livraison() == Decimal("0")
    assert commande.total() == Decimal("1200.00")


def test_cycle_normal() -> None:
    commande = commande_de((huile(), 1))
    commande.payer(PaiementLivraison())
    commande.expedier()
    commande.livrer()
    assert commande.statut is StatutCommande.LIVREE
    assert len(commande.historique) == 4


def test_expedier_sans_payer() -> None:
    commande = commande_de((huile(), 1))
    with pytest.raises(TransitionInterdite):
        commande.expedier()


def test_annuler_une_expediee() -> None:
    commande = commande_de((huile(), 1))
    commande.payer(PaiementLivraison())
    commande.expedier()
    with pytest.raises(TransitionInterdite):
        commande.annuler()


def test_annuler_remet_le_stock() -> None:
    produit = huile(stock=10)
    commande = commande_de((produit, 4))
    assert produit.stock == 6
    commande.annuler()
    assert produit.stock == 10
    assert commande.statut is StatutCommande.ANNULEE
