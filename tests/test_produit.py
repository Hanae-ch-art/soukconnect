"""Tests du produit et de la coopérative."""

from decimal import Decimal

import pytest

from soukconnect.cooperative import Cooperative
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.produit import ProduitEnStock


def creer_huile(stock: int = 10) -> ProduitEnStock:
    cooperative = Cooperative("Coopérative Argan Mogador", "Essaouira")
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), stock, cooperative)


def test_attributs_conserves() -> None:
    huile = creer_huile()
    assert huile.sku == "ARG-250"
    assert huile.nom == "Huile d'argan 250 ml"
    assert huile.prix == Decimal("149.90")
    assert huile.stock == 10


@pytest.mark.parametrize("sku", ["arg-250", "ARG250", "AR-250", "ARG-1", ""])
def test_sku_invalide(sku: str) -> None:
    with pytest.raises(ValueError):
        ProduitEnStock(sku, "Huile", Decimal("10"))


@pytest.mark.parametrize("prix", [Decimal("0"), Decimal("-5")])
def test_prix_non_positif(prix: Decimal) -> None:
    with pytest.raises(ValueError):
        ProduitEnStock("ARG-250", "Huile", prix)


def test_prix_float_refuse() -> None:
    with pytest.raises(TypeError):
        ProduitEnStock("ARG-250", "Huile", 149.90)  # type: ignore[arg-type]


def test_reserver_diminue_le_stock() -> None:
    huile = creer_huile(stock=10)
    huile.reserver(3)
    assert huile.stock == 7


def test_stock_jamais_negatif() -> None:
    huile = creer_huile(stock=2)
    with pytest.raises(StockInsuffisant):
        huile.reserver(3)
    assert huile.stock == 2


@pytest.mark.parametrize("quantite", [0, -1, 2.5, "3", True])
def test_quantites_invalides(quantite: object) -> None:
    huile = creer_huile()
    with pytest.raises(QuantiteInvalide):
        huile.reserver(quantite)  # type: ignore[arg-type]


def test_liberer_remet_en_stock() -> None:
    huile = creer_huile(stock=10)
    huile.reserver(4)
    huile.liberer(4)
    assert huile.stock == 10


def test_egalite_par_sku() -> None:
    assert creer_huile(stock=10) == creer_huile(stock=99)
    assert hash(creer_huile(stock=10)) == hash(creer_huile(stock=99))


def test_cooperative_publie_et_refuse_doublon() -> None:
    huile = creer_huile()
    cooperative = huile.cooperative
    assert cooperative is not None
    cooperative.publier(huile)
    assert cooperative.produits == (huile,)
    with pytest.raises(ValueError):
        cooperative.publier(creer_huile())


def test_valeur_stock() -> None:
    huile = creer_huile(stock=10)
    cooperative = huile.cooperative
    assert cooperative is not None
    cooperative.publier(huile)
    assert cooperative.valeur_stock() == Decimal("1499.00")
