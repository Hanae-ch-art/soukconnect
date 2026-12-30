# Modèle objet de SoukConnect (TP2)

```mermaid
classDiagram
    class Cooperative {
        -nom: str
        -ville: str
        +publier(produit)
        +valeur_stock() Decimal
    }
    class Produit {
        -sku: str
        -nom: str
        -prix: Decimal
        -stock: int
        +reserver(quantite)
        +liberer(quantite)
        +est_disponible(quantite) bool
    }
    class Client {
        -nom: str
        -email: str
        +est_pro() bool
    }
    class Panier {
        +ajouter(produit, quantite)
        +retirer(produit, quantite)
        +sous_total() Decimal
    }
    class LignePanier {
        +quantite: int
        +sous_total() Decimal
    }
    class Commande {
        -numero: str
        -statut: StatutCommande
        +depuis_panier(panier)$ Commande
        +payer()
        +expedier()
        +annuler()
        +total() Decimal
    }
    class LigneCommande {
        +prix_unitaire: Decimal
        +quantite: int
    }
    Cooperative "1" o-- "*" Produit : publie
    Panier "1" *-- "*" LignePanier
    LignePanier --> Produit
    Panier --> Client
    Commande "1" *-- "1..*" LigneCommande
    LigneCommande --> Produit
    Commande --> Client
```

## Choix de conception

- Le stock ne change que par `reserver()`, `liberer()` et
  `reapprovisionner()` : il ne devient jamais négatif.
- L'argent est représenté en `Decimal`, jamais en `float`
  (`0.1 + 0.2 != 0.3` en flottant).
- Le panier vérifie la disponibilité sans réserver ; la commande
  réserve le stock, en tout ou rien.
- La ligne de commande fige le prix au moment de la commande.
- Le cycle de vie d'une commande est décrit par la table
  `TRANSITIONS`, consultée à un seul endroit.
