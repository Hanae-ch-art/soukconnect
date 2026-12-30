"""US-32 : alerte de stock bas (tests d'acceptation)."""

from decimal import Decimal

from soukconnect.alerte_stock import Alerte, AlerteStock
from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.evenements import Evenements
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock


def commande_payee(youssef: Client, produit: ProduitEnStock, quantite: int) -> Commande:
    panier = Panier(youssef)
    panier.ajouter(produit, quantite)
    commande = Commande.depuis_panier(panier)
    commande.payer(PaiementLivraison())
    return commande


def test_alerte_sous_le_seuil(youssef: Client, mogador: Cooperative) -> None:
    huile = ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 6, mogador)
    bus = Evenements()
    alerte = AlerteStock(seuil=5)
    bus.abonner("commande_payee", alerte.sur_commande_payee)
    bus.publier("commande_payee", commande_payee(youssef, huile, 2))
    assert alerte.alertes == [Alerte("Coopérative Argan Mogador", "ARG-250", 4)]


def test_pas_d_alerte_stock_suffisant(youssef: Client, huile: ProduitEnStock) -> None:
    alerte = AlerteStock()
    alerte.sur_commande_payee(commande_payee(youssef, huile, 1))
    assert alerte.alertes == []


def test_plusieurs_abonnes_et_evenement_sans_abonne(youssef: Client, huile: ProduitEnStock) -> None:
    bus = Evenements()
    recues: list[object] = []
    bus.abonner("commande_payee", recues.append)
    bus.abonner("commande_payee", recues.append)
    bus.publier("evenement_inconnu", None)
    bus.publier("commande_payee", commande_payee(youssef, huile, 1))
    assert len(recues) == 2
