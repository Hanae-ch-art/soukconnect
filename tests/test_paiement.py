"""Tests des moyens de paiement."""

from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import PaiementRefuse, TransitionInterdite
from soukconnect.paiement import (
    MoyenPaiement,
    PaiementCarte,
    PaiementLivraison,
    PaiementMobile,
    PaiementVirement,
    PasserelleSimulee,
    numero_carte_valide,
)
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock

CARTE_DE_TEST = "4111 1111 1111 1111"
YOUSSEF = Client("Youssef Alaoui", "youssef@example.ma", "Casablanca")


def commande_de(prix: Decimal) -> Commande:
    produit = ProduitEnStock("TAP-01", "Tapis", prix, 10)
    panier = Panier(YOUSSEF)
    panier.ajouter(produit, 1)
    return Commande.depuis_panier(panier)


@pytest.mark.parametrize(
    ("numero", "valide"),
    [
        (CARTE_DE_TEST, True),
        ("4111 1111 1111 1112", False),
        ("1234", False),
        ("abcd", False),
    ],
)
def test_luhn(numero: str, valide: bool) -> None:
    assert numero_carte_valide(numero) is valide


def test_carte_invalide_refusee() -> None:
    with pytest.raises(ValueError):
        PaiementCarte("4111 1111 1111 1112", PasserelleSimulee())


def test_carte_debite_la_passerelle() -> None:
    passerelle = PasserelleSimulee()
    commande = commande_de(Decimal("149.90"))
    recu = commande.payer(PaiementCarte(CARTE_DE_TEST, passerelle))
    assert passerelle.operations == [("tok-1111", Decimal("184.90"))]
    assert recu.encaisse is True


def test_numero_complet_jamais_conserve() -> None:
    paiement = PaiementCarte(CARTE_DE_TEST, PasserelleSimulee())
    assert "4111" not in repr(paiement).replace("****1111", "")
    assert all("4111111111111111" not in str(valeur) for valeur in vars(paiement).values())


def test_livraison_plafond() -> None:
    with pytest.raises(PaiementRefuse):
        PaiementLivraison().payer(Decimal("3000.01"))


def test_virement_reste_a_encaisser() -> None:
    recu = PaiementVirement().payer(Decimal("500"))
    assert recu.encaisse is False
    assert recu.reference.startswith("VIR-")


def test_mobile_numero_marocain() -> None:
    recu = PaiementMobile("06 12 34 56 78").payer(Decimal("100"))
    assert recu.reference.startswith("MOB-")
    with pytest.raises(ValueError):
        PaiementMobile("05 12 34 56 78")


@pytest.mark.parametrize(
    "moyen",
    [
        PaiementCarte(CARTE_DE_TEST, PasserelleSimulee()),
        PaiementVirement(),
        PaiementLivraison(),
        PaiementMobile("0612345678"),
    ],
    ids=lambda m: type(m).__name__,
)
def test_polymorphisme_la_commande_accepte_tout_moyen(moyen: MoyenPaiement) -> None:
    commande = commande_de(Decimal("1200"))
    recu = commande.payer(moyen)
    assert commande.statut is StatutCommande.PAYEE
    assert recu.montant == commande.total()
    assert commande.recu is recu


def test_paiement_refuse_laisse_en_attente() -> None:
    commande = commande_de(Decimal("3500"))
    with pytest.raises(PaiementRefuse):
        commande.payer(PaiementLivraison())
    assert commande.statut is StatutCommande.EN_ATTENTE


def test_on_ne_debite_pas_deux_fois() -> None:
    passerelle = PasserelleSimulee()
    commande = commande_de(Decimal("1200"))
    commande.payer(PaiementCarte(CARTE_DE_TEST, passerelle))
    with pytest.raises(TransitionInterdite):
        commande.payer(PaiementCarte(CARTE_DE_TEST, passerelle))
    assert len(passerelle.operations) == 1
