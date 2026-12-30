"""Tests des structures linéaires du TP4."""

from decimal import Decimal

import pytest

from soukconnect.actions_panier import (
    AjouterArticle,
    ChangerQuantite,
    Historique,
    RetirerArticle,
)
from soukconnect.catalogue import Catalogue, ProduitIntrouvable
from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.file_commandes import FileChainee, FileCommandes, FileVide
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.pile import Pile, PileVide
from soukconnect.produit import ProduitEnStock

YOUSSEF = Client("Youssef Alaoui", "youssef@example.ma", "Casablanca")


def huile() -> ProduitEnStock:
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 20)


def commande_payee() -> Commande:
    panier = Panier(YOUSSEF)
    panier.ajouter(huile(), 1)
    commande = Commande.depuis_panier(panier)
    commande.payer(PaiementLivraison())
    return commande


def test_pile_lifo() -> None:
    pile: Pile[str] = Pile()
    for element in ["A", "B", "C"]:
        pile.empiler(element)
    assert [pile.depiler(), pile.depiler(), pile.depiler()] == ["C", "B", "A"]


def test_depiler_une_pile_vide() -> None:
    with pytest.raises(PileVide):
        Pile().depiler()


def test_file_chainee_fifo() -> None:
    file: FileChainee[int] = FileChainee()
    for element in [1, 2, 3]:
        file.enfiler(element)
    assert file.defiler() == 1
    file.enfiler(4)
    assert list(file) == [2, 3, 4]
    assert len(file) == 3


def test_file_chainee_se_vide_proprement() -> None:
    file: FileChainee[str] = FileChainee()
    file.enfiler("SC-1001")
    assert file.defiler() == "SC-1001"
    assert file.est_vide()
    file.enfiler("SC-1002")
    assert file.tete() == "SC-1002"


def test_defiler_une_file_vide() -> None:
    with pytest.raises(FileVide):
        FileChainee().defiler()


def test_les_commandes_sont_preparees_dans_l_ordre_d_arrivee() -> None:
    premiere, deuxieme = commande_payee(), commande_payee()
    file = FileCommandes()
    file.ajouter(premiere)
    file.ajouter(deuxieme)
    assert file.position(deuxieme.numero) == 2
    assert file.prochaine() is premiere
    assert file.consulter() is deuxieme


def test_une_commande_non_payee_ne_rentre_pas_dans_la_file() -> None:
    panier = Panier(YOUSSEF)
    panier.ajouter(huile(), 1)
    commande = Commande.depuis_panier(panier)
    with pytest.raises(ValueError):
        FileCommandes().ajouter(commande)


def test_annuler_le_dernier_ajout() -> None:
    produit = huile()
    panier = Panier(YOUSSEF)
    historique = Historique()
    historique.executer(AjouterArticle(panier, produit, 2))
    historique.executer(AjouterArticle(panier, produit, 3))
    assert panier.quantite_de(produit) == 5
    historique.annuler()
    assert panier.quantite_de(produit) == 2


def test_annuler_un_retrait_remet_la_bonne_quantite() -> None:
    produit = huile()
    panier = Panier(YOUSSEF)
    historique = Historique()
    historique.executer(AjouterArticle(panier, produit, 4))
    historique.executer(RetirerArticle(panier, produit))
    assert panier.est_vide()
    historique.annuler()
    assert panier.quantite_de(produit) == 4


def test_annuler_puis_retablir_un_changement_de_quantite() -> None:
    produit = huile()
    panier = Panier(YOUSSEF)
    historique = Historique()
    historique.executer(AjouterArticle(panier, produit, 1))
    historique.executer(ChangerQuantite(panier, produit, 6))
    assert historique.annuler() == "Quantité de Huile d'argan 250 ml passée à 6"
    assert panier.quantite_de(produit) == 1
    historique.retablir()
    assert panier.quantite_de(produit) == 6


def test_annuler_sans_historique_ne_fait_rien() -> None:
    historique = Historique()
    assert historique.annuler() is None
    assert historique.peut_annuler() is False


def test_une_nouvelle_action_efface_les_actions_retablissables() -> None:
    produit = huile()
    panier = Panier(YOUSSEF)
    historique = Historique()
    historique.executer(AjouterArticle(panier, produit, 1))
    historique.annuler()
    assert historique.peut_retablir()
    historique.executer(AjouterArticle(panier, produit, 2))
    assert historique.peut_retablir() is False


def test_trouver_par_reference() -> None:
    catalogue = Catalogue()
    produit = huile()
    catalogue.ajouter(produit)
    assert catalogue.trouver("ARG-250") is produit
    assert "ARG-250" in catalogue
    assert catalogue.rechercher_lineaire("ARG-250") is produit


def test_reference_inconnue() -> None:
    with pytest.raises(ProduitIntrouvable):
        Catalogue().trouver("ARG-250")


def test_un_sku_ne_peut_pas_etre_ajoute_deux_fois() -> None:
    catalogue = Catalogue()
    catalogue.ajouter(huile())
    with pytest.raises(ValueError):
        catalogue.ajouter(huile())


def test_index_par_cooperative() -> None:
    cooperative = Cooperative("Coopérative Argan Mogador", "Essaouira")
    catalogue = Catalogue()
    catalogue.ajouter(
        ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 20, cooperative)
    )
    catalogue.ajouter(
        ProduitEnStock("ARG-310", "Amlou aux amandes 300 g", Decimal("89.00"), 12, cooperative)
    )
    catalogue.ajouter(ProduitEnStock("POT-12", "Tajine de Safi", Decimal("220.00"), 5))
    index = catalogue.par_cooperative("Coopérative Argan Mogador")
    assert [p.sku for p in index] == ["ARG-250", "ARG-310"]
    catalogue.retirer("ARG-250")
    assert len(catalogue) == 2
    index = catalogue.par_cooperative("Coopérative Argan Mogador")
    assert [p.sku for p in index] == ["ARG-310"]
