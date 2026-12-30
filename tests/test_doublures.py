"""Tests avec doublures : fake, mock et stub de la passerelle bancaire."""

from decimal import Decimal
from unittest.mock import Mock

import pytest

from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import PaiementRefuse
from soukconnect.paiement import PaiementCarte, PasserelleBancaire, PasserelleSimulee
from soukconnect.produit import ProduitEnStock

CARTE = "4111 1111 1111 1111"


def test_parcours_complet_aaa(
    commande_en_attente: Commande, huile: ProduitEnStock, tajine: ProduitEnStock
) -> None:
    # Arrange
    passerelle = PasserelleSimulee()
    # Act
    recu = commande_en_attente.payer(PaiementCarte(CARTE, passerelle))
    commande_en_attente.expedier()
    # Assert
    assert commande_en_attente.statut is StatutCommande.EXPEDIEE
    assert recu.montant == Decimal("519.80")
    assert (huile.stock, tajine.stock) == (18, 4)


def test_mock_la_passerelle_est_appelee_une_fois_avec_le_bon_montant(
    commande_en_attente: Commande,
) -> None:
    passerelle = Mock(spec=PasserelleBancaire)
    passerelle.debiter.return_value = "TX-TEST"
    commande_en_attente.payer(PaiementCarte(CARTE, passerelle))
    passerelle.debiter.assert_called_once_with("tok-1111", Decimal("519.80"))


def test_stub_un_refus_de_la_banque_laisse_la_commande_en_attente(
    commande_en_attente: Commande,
) -> None:
    passerelle = Mock(spec=PasserelleBancaire)
    passerelle.debiter.side_effect = PaiementRefuse("Carte refusée")
    with pytest.raises(PaiementRefuse):
        commande_en_attente.payer(PaiementCarte(CARTE, passerelle))
    assert commande_en_attente.statut is StatutCommande.EN_ATTENTE
    assert commande_en_attente.recu is None


@pytest.mark.parametrize(
    ("plafond", "montant", "accepte"),
    [
        (Decimal("1000"), Decimal("999.99"), True),
        (Decimal("1000"), Decimal("1000"), True),
        (Decimal("1000"), Decimal("1000.01"), False),
    ],
    ids=["sous-le-plafond", "au-plafond", "au-dessus"],
)
def test_bornes_du_plafond_de_la_passerelle(
    plafond: Decimal, montant: Decimal, accepte: bool
) -> None:
    passerelle = PasserelleSimulee(plafond)
    if accepte:
        assert passerelle.debiter("tok-1111", montant).startswith("TX-")
    else:
        with pytest.raises(PaiementRefuse):
            passerelle.debiter("tok-1111", montant)
