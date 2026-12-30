"""US-35 : export des ventes (tests d'acceptation)."""

from decimal import Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.export_ventes import ExportCSV, ExportTexte
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock


def test_export_csv(youssef: Client, mogador: Cooperative) -> None:
    huile = ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 20, mogador)
    tajine = ProduitEnStock(
        "POT-12", "Tajine de Safi", Decimal("220.00"), 5, Cooperative("Poterie de Safi", "Safi")
    )
    panier = Panier(youssef)
    panier.ajouter(huile, 2)
    panier.ajouter(tajine, 1)
    payee = Commande.depuis_panier(panier)
    payee.payer(PaiementLivraison())
    panier2 = Panier(youssef)
    panier2.ajouter(huile, 1)
    en_attente = Commande.depuis_panier(panier2)
    csv = ExportCSV().exporter([payee, en_attente], "Coopérative Argan Mogador")
    assert csv.splitlines() == [
        "commande;sku;quantite;montant",
        f"{payee.numero};ARG-250;2;299.80",
    ]


def test_export_texte(youssef: Client, mogador: Cooperative) -> None:
    amlou = ProduitEnStock("AML-30", "Amlou 300 g", Decimal("89"), 10, mogador)
    panier = Panier(youssef)
    panier.ajouter(amlou, 3)
    commande = Commande.depuis_panier(panier)
    commande.payer(PaiementLivraison())
    texte = ExportTexte().exporter([commande], "Coopérative Argan Mogador")
    assert texte == "1 ligne(s) vendue(s), total 267.00 DH"
