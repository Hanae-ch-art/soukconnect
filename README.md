# SoukConnect

Plateforme SaaS de vente en ligne pour les coopératives d'artisans marocains.
Projet fil rouge du module M114 à l'INNIA (Université Hassan 1er).

## Installation

```powershell
git clone https://github.com/Hanae-ch-art/soukconnect.git
cd soukconnect
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sous macOS/Linux : `python3 -m venv .venv` puis `source .venv/bin/activate`.

## Tests

```powershell
python -m pytest
ruff check .
```

## Structure

```
soukconnect/
├── soukconnect/        # paquet Python
│   ├── __init__.py
│   └── outils.py
├── tests/              # tests automatisés
│   └── test_environnement.py
├── web/                # pages web
│   └── index.html
├── docs/               # documentation
├── pyproject.toml
├── requirements.txt
├── README.md
└── IA.md
```

## Binôme

| Rôle | Nom | Compte GitHub |
|---|---|---|
| Pilote | Hanae | Hanae-ch-art |
| Copilote | À compléter | À compléter |

## Journal IA

Voir [IA.md](IA.md).

## Licence

Projet pédagogique INNIA.

## Qualité

- Tests : `python -m pytest --cov` (couverture mesurée : 92,80 %, seuil 80 %)
- Lint et formatage : `ruff check .` et `ruff format --check .`
- CI GitHub Actions (`.github/workflows/ci.yml`) : lint, tests et
  couverture sur Python 3.12 et 3.15, analyse SonarQube Cloud quand le
  secret `SONAR_TOKEN` est configuré.

## Fonctionnalités

- US-31 · Avis clients (clients livrés seulement, signalements)
- US-32 · Alerte de stock bas après commande payée
- US-33 · Recherche par mots-clés, sans accents ni majuscules
- US-34 · Liste de favoris (50 produits au plus)
- US-35 · Export des ventes d'une coopérative (CSV et texte)
- US-36 · Frais de livraison par ville (25 DH à Casablanca et Rabat)
