# Héritage et interfaces (TP3)

```mermaid
classDiagram
    class Produit {
        <<abstract>>
        -sku: str
        -prix: Decimal
        +poids_kg()*
        +delai_livraison_jours()*
        +est_disponible(quantite)
        +reserver(quantite)
        +valeur_stock()
    }
    class ProduitEnStock {
        -stock: int
        +reapprovisionner(quantite)
    }
    class ProduitSurMesure {
        -delai_fabrication_jours: int
    }
    class ProduitNumerique
    Produit <|-- ProduitEnStock
    Produit <|-- ProduitSurMesure
    Produit <|-- ProduitNumerique
    class MoyenPaiement {
        <<interface>>
        +payer(montant)* RecuPaiement
    }
    class PaiementCarte
    class PaiementVirement
    class PaiementLivraison
    class PaiementMobile
    MoyenPaiement <|.. PaiementCarte
    MoyenPaiement <|.. PaiementVirement
    MoyenPaiement <|.. PaiementLivraison
    MoyenPaiement <|.. PaiementMobile
    PaiementCarte --> PasserelleBancaire : dépend d'une abstraction
    Commande --> MoyenPaiement : payer(moyen)
```

## Décisions

- `Produit` est abstraite : le commun y vit, chaque sorte définit
  son poids et son délai.
- Substitution de Liskov : un produit numérique pèse 0 kg au lieu
  de lever une exception ; aucun `isinstance` dans le calcul des frais.
- `Commande.payer(moyen)` : ajouter un moyen de paiement ne modifie
  pas `Commande` (ouvert/fermé).
- La passerelle bancaire est injectée dans `PaiementCarte` ;
  `PasserelleSimulee` la remplace en test.
