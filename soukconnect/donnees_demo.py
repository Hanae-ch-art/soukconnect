"""Données de démonstration : catalogue, catégories et état assemblé."""

import os
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from soukconnect.alerte_stock import AlerteStock
from soukconnect.assistant import AssistantClient, GenerateurOllama
from soukconnect.catalogue import Catalogue
from soukconnect.categories import Categorie
from soukconnect.cooperative import Cooperative
from soukconnect.depots import DepotCommandes, DepotPaniers
from soukconnect.evenements import Evenements
from soukconnect.fabrique_paiement import MoyenPaiementFactory
from soukconnect.paiement import PasserelleSimulee
from soukconnect.produit import Produit, ProduitEnStock, ProduitNumerique, ProduitSurMesure
from soukconnect.service_catalogue import ServiceCatalogue
from soukconnect.service_commande import ServiceCommande

DOSSIER_FAQ = Path(__file__).resolve().parent.parent / "donnees" / "faq"


@dataclass
class Etat:
    catalogue: ServiceCatalogue
    paniers: DepotPaniers
    commandes: DepotCommandes
    service_commande: ServiceCommande
    paiements: MoyenPaiementFactory
    assistant: AssistantClient
    alertes: AlerteStock


def creer_catalogue() -> tuple[Catalogue, Categorie]:
    mogador = Cooperative("Coopérative Argan Mogador", "Essaouira")
    fakhar = Cooperative("Fakhar Safi", "Safi")
    zarbia = Cooperative("Zarbia Azilal", "Azilal")
    jeld = Cooperative("Jeld Fès", "Fès")
    produits: list[tuple[Produit, str]] = [
        (
            ProduitEnStock(
                "ARG-250", "Huile d'argan cosmétique 250 ml", Decimal("149.90"), 40, mogador
            ),
            "Huiles",
        ),
        (
            ProduitEnStock(
                "ARG-260", "Huile d'argan alimentaire 250 ml", Decimal("139.00"), 25, mogador
            ),
            "Huiles",
        ),
        (
            ProduitEnStock(
                "ARG-500", "Huile d'argan cosmétique 500 ml", Decimal("269.00"), 6, mogador
            ),
            "Huiles",
        ),
        (
            ProduitEnStock("ARG-310", "Amlou aux amandes 300 g", Decimal("89.00"), 30, mogador),
            "Amlou",
        ),
        (
            ProduitEnStock(
                "POT-12",
                "Tajine de Safi émaillé",
                Decimal("220.00"),
                8,
                fakhar,
                poids_kg=Decimal("2.5"),
            ),
            "Poterie",
        ),
        (
            ProduitEnStock("POT-20", "Service à thé en céramique", Decimal("340.00"), 4, fakhar),
            "Poterie",
        ),
        (
            ProduitEnStock(
                "TAP-01",
                "Tapis Azilal tissé main",
                Decimal("1200.00"),
                3,
                zarbia,
                poids_kg=Decimal("6"),
            ),
            "Tapis",
        ),
        (
            ProduitSurMesure(
                "TAP-90", "Tapis Azilal sur mesure", Decimal("2400.00"), 21, Decimal("6"), zarbia
            ),
            "Tapis",
        ),
        (
            ProduitEnStock("CUI-07", "Babouches en cuir", Decimal("180.00"), 15, jeld),
            "Maroquinerie",
        ),
        (
            ProduitEnStock("CUI-15", "Sac en cuir de Fès", Decimal("650.00"), 5, jeld),
            "Maroquinerie",
        ),
        (
            ProduitNumerique(
                "ATL-01", "Atelier en ligne : initiation au tissage", Decimal("150.00")
            ),
            "Ateliers en ligne",
        ),
        (
            ProduitNumerique("ATL-02", "Guide de recettes au terroir", Decimal("49.00")),
            "Ateliers en ligne",
        ),
    ]
    racine = Categorie("Catalogue")
    terroir = racine.ajouter_sous_categorie("Terroir")
    argan = terroir.ajouter_sous_categorie("Argan")
    argan.ajouter_sous_categorie("Huiles")
    argan.ajouter_sous_categorie("Amlou")
    decoration = racine.ajouter_sous_categorie("Décoration")
    decoration.ajouter_sous_categorie("Poterie")
    decoration.ajouter_sous_categorie("Tapis")
    racine.ajouter_sous_categorie("Maroquinerie")
    racine.ajouter_sous_categorie("Ateliers en ligne")
    catalogue = Catalogue()
    for produit, nom_categorie in produits:
        catalogue.ajouter(produit)
        noeud = racine.trouver(nom_categorie)
        if noeud is not None:
            noeud.ajouter_produit(produit)
    return catalogue, racine


def creer_assistant() -> AssistantClient:
    if os.environ.get("SOUK_IA") == "ollama":
        modele = os.environ.get("SOUK_MODELE", "qwen2.5:1.5b")
        return AssistantClient.depuis_dossier(DOSSIER_FAQ, GenerateurOllama(modele))
    return AssistantClient.depuis_dossier(DOSSIER_FAQ)


def creer_etat_demo() -> Etat:
    catalogue, categories = creer_catalogue()
    commandes = DepotCommandes()
    evenements = Evenements()
    alertes = AlerteStock(seuil=5)
    evenements.abonner("commande_payee", alertes.sur_commande_payee)
    return Etat(
        catalogue=ServiceCatalogue(catalogue, categories),
        paniers=DepotPaniers(),
        commandes=commandes,
        service_commande=ServiceCommande(commandes, evenements),
        paiements=MoyenPaiementFactory(PasserelleSimulee()),
        assistant=creer_assistant(),
        alertes=alertes,
    )
