"""US-31 : avis clients (tests d'acceptation)."""

from decimal import Decimal

import pytest

from soukconnect.avis import AvisRefuse, ServiceAvis
from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock


def commande_livree(client: Client, produit: ProduitEnStock) -> Commande:
    panier = Panier(client)
    panier.ajouter(produit, 1)
    commande = Commande.depuis_panier(panier)
    commande.payer(PaiementLivraison())
    commande.expedier()
    commande.livrer()
    return commande


def test_client_livre_peut_noter(youssef: Client, huile: ProduitEnStock) -> None:
    service = ServiceAvis()
    avis = service.publier(youssef, huile, 5, "Excellente", [commande_livree(youssef, huile)])
    assert avis.note == 5
    assert service.note_moyenne(huile) == Decimal("5.0")


def test_client_non_livre_refuse(youssef: Client, huile: ProduitEnStock) -> None:
    with pytest.raises(AvisRefuse, match="reçu"):
        ServiceAvis().publier(youssef, huile, 5, "?", [])


@pytest.mark.parametrize("note", [0, 6])
def test_note_hors_limites(youssef: Client, huile: ProduitEnStock, note: int) -> None:
    with pytest.raises(AvisRefuse):
        ServiceAvis().publier(youssef, huile, note, "?", [commande_livree(youssef, huile)])


def test_un_seul_avis(youssef: Client, huile: ProduitEnStock) -> None:
    service = ServiceAvis()
    commandes = [commande_livree(youssef, huile)]
    service.publier(youssef, huile, 5, "Bien", commandes)
    with pytest.raises(AvisRefuse, match="seul avis"):
        service.publier(youssef, huile, 4, "Encore", commandes)


def test_trois_signalements_masquent(youssef: Client, huile: ProduitEnStock) -> None:
    service = ServiceAvis()
    avis = service.publier(youssef, huile, 5, "Bien", [commande_livree(youssef, huile)])
    for i in range(3):
        service.signaler(avis, Client(f"Client {i}", f"c{i}@example.ma", "Fès"))
    assert service.avis_visibles(huile) == []
    assert service.note_moyenne(huile) is None


def test_moyenne_arrondie_au_dixieme(huile: ProduitEnStock) -> None:
    service = ServiceAvis()
    for i, note in enumerate([5, 4, 4]):
        client = Client(f"Client {i}", f"c{i}@example.ma", "Fès")
        service.publier(client, huile, note, "Bien", [commande_livree(client, huile)])
    assert service.note_moyenne(huile) == Decimal("4.3")
