"""Tests des arbres du TP5 : catégories et arbre de prix."""

import random
from decimal import Decimal

import pytest

from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire
from soukconnect.categories import Categorie
from soukconnect.produit import ProduitEnStock, ProduitNumerique


@pytest.fixture
def catalogue_en_arbre() -> Categorie:
    catalogue = Categorie("Catalogue")
    terroir = catalogue.ajouter_sous_categorie("Terroir")
    argan = terroir.ajouter_sous_categorie("Argan")
    huiles = argan.ajouter_sous_categorie("Huiles")
    huiles.ajouter_produit(ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 10))
    huiles.ajouter_produit(ProduitEnStock("ARG-500", "Huile d'argan 500 ml", Decimal("269.00"), 4))
    amlou = argan.ajouter_sous_categorie("Amlou")
    amlou.ajouter_produit(
        ProduitEnStock("ARG-310", "Amlou aux amandes 300 g", Decimal("89.00"), 12)
    )
    terroir.ajouter_produit(ProduitEnStock("MIE-01", "Miel d'oranger", Decimal("180.00"), 3))
    decoration = catalogue.ajouter_sous_categorie("Décoration")
    poterie = decoration.ajouter_sous_categorie("Poterie")
    poterie.ajouter_produit(ProduitEnStock("POT-12", "Tajine de Safi", Decimal("220.00"), 5))
    ateliers = catalogue.ajouter_sous_categorie("Ateliers en ligne")
    ateliers.ajouter_produit(ProduitNumerique("ATL-01", "Atelier tissage", Decimal("150")))
    return catalogue


def test_nombre_de_produits_recursif(catalogue_en_arbre: Categorie) -> None:
    assert catalogue_en_arbre.nombre_produits() == 6
    argan = catalogue_en_arbre.trouver("Argan")
    assert argan is not None
    assert argan.nombre_produits() == 3


def test_chemin_fil_d_ariane(catalogue_en_arbre: Categorie) -> None:
    huiles = catalogue_en_arbre.trouver("Huiles")
    assert huiles is not None
    assert huiles.chemin() == "Catalogue › Terroir › Argan › Huiles"
    assert huiles.profondeur() == 3


def test_trouver_une_categorie_absente(catalogue_en_arbre: Categorie) -> None:
    assert catalogue_en_arbre.trouver("Bijoux") is None


def test_hauteur(catalogue_en_arbre: Categorie) -> None:
    assert catalogue_en_arbre.hauteur() == 3
    poterie = catalogue_en_arbre.trouver("Poterie")
    assert poterie is not None
    assert poterie.hauteur() == 0


def test_parcours_en_largeur(catalogue_en_arbre: Categorie) -> None:
    noms = catalogue_en_arbre.parcours_largeur()
    assert noms[:4] == ["Catalogue", "Terroir", "Décoration", "Ateliers en ligne"]


def test_valeur_du_stock_d_une_categorie(catalogue_en_arbre: Categorie) -> None:
    argan = catalogue_en_arbre.trouver("Argan")
    assert argan is not None
    assert argan.valeur_stock() == Decimal("3643.00")


def test_pas_de_doublon_parmi_les_sous_categories(
    catalogue_en_arbre: Categorie,
) -> None:
    with pytest.raises(ValueError):
        catalogue_en_arbre.ajouter_sous_categorie("Terroir")


def test_affichage_indente(catalogue_en_arbre: Categorie) -> None:
    lignes = catalogue_en_arbre.afficher().splitlines()
    assert lignes[0] == "Catalogue (6)"
    assert "      Huiles (2)" in lignes


def produit_a(prix: str, numero: int = 0) -> ProduitEnStock:
    return ProduitEnStock(f"ART-{numero:02d}", f"Article {numero}", Decimal(prix), 1)


def arbre_de(prix: list[str]) -> ArbrePrix:
    arbre = ArbrePrix()
    for numero, valeur in enumerate(prix):
        arbre.inserer(produit_a(valeur, numero))
    return arbre


def test_un_arbre_vide() -> None:
    arbre = ArbrePrix()
    assert len(arbre) == 0
    assert arbre.hauteur() == 0
    assert arbre.minimum() is None
    assert arbre.rechercher_intervalle(Decimal("100"), Decimal("300")) == []


def test_minimum_maximum_et_taille() -> None:
    arbre = arbre_de(["220", "89", "1200", "149.90", "89"])
    assert len(arbre) == 5
    assert arbre.minimum() == Decimal("89")
    assert arbre.maximum() == Decimal("1200")


def test_recherche_dans_une_fourchette_de_prix_triee() -> None:
    arbre = arbre_de(["220", "89", "1200", "149.90", "300", "99.99"])
    trouves = arbre.rechercher_intervalle(Decimal("100"), Decimal("300"))
    assert [p.prix for p in trouves] == [
        Decimal("149.90"),
        Decimal("220"),
        Decimal("300"),
    ]


def test_fourchette_sans_resultat() -> None:
    arbre = arbre_de(["220", "89", "1200"])
    assert arbre.rechercher_intervalle(Decimal("500"), Decimal("600")) == []


def test_un_arbre_rempli_dans_l_ordre_degenere_en_liste() -> None:
    arbre = ArbrePrix()
    for i in range(1, 501):
        arbre.inserer(produit_a(str(i), i % 100))
    assert arbre.hauteur() == 500


def test_un_arbre_rempli_au_hasard_reste_bas() -> None:
    prix = list(range(1, 1001))
    random.Random(42).shuffle(prix)
    arbre = ArbrePrix()
    for valeur in prix:
        arbre.inserer(produit_a(str(valeur), valeur % 100))
    assert arbre.hauteur() < 40


@pytest.mark.parametrize("graine", range(20))
def test_l_arbre_et_le_filtre_lineaire_donnent_le_meme_resultat(graine: int) -> None:
    hasard = random.Random(graine)
    produits = [
        ProduitEnStock(
            f"ART-{i % 100:02d}",
            f"Article {i}",
            Decimal(hasard.randint(1000, 90000)) / 100,
            1,
        )
        for i in range(200)
    ]
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)
    bas = Decimal(hasard.randint(1000, 50000)) / 100
    haut = bas + Decimal(hasard.randint(0, 40000)) / 100
    assert arbre.rechercher_intervalle(bas, haut) == filtrer_lineaire(produits, bas, haut)
