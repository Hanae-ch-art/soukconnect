"""DTO de l'API : montants en centimes entiers à la frontière."""

from decimal import ROUND_HALF_UP, Decimal
from typing import Literal

from pydantic import BaseModel, Field

from soukconnect.categories import Categorie
from soukconnect.commande import Commande
from soukconnect.panier import Panier
from soukconnect.produit import Produit, ProduitEnStock, ProduitNumerique


def centimes(montant: Decimal) -> int:
    return int((montant * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class ProduitDto(BaseModel):
    sku: str
    nom: str
    prix: int
    type: Literal["en_stock", "sur_mesure", "numerique"]
    stock: int | None
    disponible: bool
    categorie: str | None
    cooperative: str | None
    delai_livraison_jours: int

    @classmethod
    def depuis(cls, produit: Produit, categorie: str | None = None) -> "ProduitDto":
        if isinstance(produit, ProduitEnStock):
            type_produit, stock = "en_stock", produit.stock
        elif isinstance(produit, ProduitNumerique):
            type_produit, stock = "numerique", None
        else:
            type_produit, stock = "sur_mesure", None
        return cls(
            sku=produit.sku,
            nom=produit.nom,
            prix=centimes(produit.prix),
            type=type_produit,
            stock=stock,
            disponible=produit.est_disponible(),
            categorie=categorie,
            cooperative=produit.cooperative.nom if produit.cooperative else None,
            delai_livraison_jours=produit.delai_livraison_jours(),
        )


class CategorieDto(BaseModel):
    nom: str
    nombre_produits: int
    enfants: list["CategorieDto"]

    @classmethod
    def depuis(cls, categorie: Categorie) -> "CategorieDto":
        return cls(
            nom=categorie.nom,
            nombre_produits=categorie.nombre_produits(),
            enfants=[cls.depuis(enfant) for enfant in categorie.enfants],
        )


class LignePanierDto(BaseModel):
    sku: str
    nom: str
    prix: int
    quantite: int
    sous_total: int


class PanierDto(BaseModel):
    id: str
    lignes: list[LignePanierDto]
    nombre_articles: int
    sous_total: int

    @classmethod
    def depuis(cls, identifiant: str, panier: Panier) -> "PanierDto":
        return cls(
            id=identifiant,
            lignes=[
                LignePanierDto(
                    sku=ligne.produit.sku,
                    nom=ligne.produit.nom,
                    prix=centimes(ligne.produit.prix),
                    quantite=ligne.quantite,
                    sous_total=centimes(ligne.produit.prix * ligne.quantite),
                )
                for ligne in panier.lignes
            ],
            nombre_articles=panier.nombre_articles(),
            sous_total=centimes(panier.sous_total()),
        )


class LigneCommandeDto(BaseModel):
    sku: str
    nom: str
    prix_unitaire: int
    quantite: int
    sous_total: int


class CommandeDto(BaseModel):
    numero: str
    statut: str
    lignes: list[LigneCommandeDto]
    sous_total: int
    frais_livraison: int
    total: int
    delai_livraison_jours: int
    paiement: str | None
    reference_paiement: str | None

    @classmethod
    def depuis(cls, commande: Commande) -> "CommandeDto":
        recu = commande.recu
        return cls(
            numero=commande.numero,
            statut=commande.statut.value,
            lignes=[
                LigneCommandeDto(
                    sku=ligne.produit.sku,
                    nom=ligne.produit.nom,
                    prix_unitaire=centimes(ligne.prix_unitaire),
                    quantite=ligne.quantite,
                    sous_total=centimes(ligne.sous_total()),
                )
                for ligne in commande.lignes
            ],
            sous_total=centimes(commande.sous_total()),
            frais_livraison=centimes(commande.frais_livraison()),
            total=centimes(commande.total()),
            delai_livraison_jours=commande.delai_livraison_jours(),
            paiement=recu.moyen if recu else None,
            reference_paiement=recu.reference if recu else None,
        )


class ReponseDto(BaseModel):
    reponse: str
    sources: list[str]
    score: float


class PanierIn(BaseModel):
    nom: str = "Client invité"
    email: str = "invite@example.ma"
    ville: str = "Casablanca"


class LigneIn(BaseModel):
    sku: str
    quantite: int = Field(default=1, ge=1, le=99)


class CommandeIn(BaseModel):
    panier_id: str
    moyen: Literal["carte", "virement", "livraison", "mobile"]
    numero_carte: str | None = None
    telephone: str | None = None


class QuestionIn(BaseModel):
    question: str = Field(min_length=3, max_length=300)
