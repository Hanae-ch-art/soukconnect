"""Premiers tests : l'environnement est prêt et le paquet s'importe."""

import sys
from decimal import Decimal

import soukconnect
from soukconnect.outils import formater_prix


def test_version_python() -> None:
    assert sys.version_info >= (3, 12)


def test_version_paquet() -> None:
    assert soukconnect.__version__ == "0.1.0"


def test_formater_prix() -> None:
    assert formater_prix(Decimal("149.9")) == "149,90 DH"


def test_formater_prix_arrondi() -> None:
    assert formater_prix(Decimal("10.005")) == "10,01 DH"


def test_formater_prix_milliers() -> None:
    assert formater_prix(Decimal("1249.5")) == "1 249,50 DH"
