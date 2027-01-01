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
| Copilote |Mouhssine lakhdissi| mlakhdissi |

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

## API web et assistant (TP8)

Lancer l'application : `uvicorn soukconnect.api:app --reload`, puis
ouvrir http://127.0.0.1:8000/ (interface) ou http://127.0.0.1:8000/docs
(documentation OpenAPI). Évaluer l'assistant :
`python -m mesures.evaluer_assistant` (hit@1 93 %, hit@3 100 % sur
14 cas).

| Méthode | Ressource | Succès | Erreurs |
| --- | --- | --- | --- |
| GET | /api/v1/produits?q=&categorie=&prixMin=&prixMax= | 200 | 422 |
| GET | /api/v1/produits/{sku} | 200 | 404 |
| GET | /api/v1/categories | 200 | |
| POST | /api/v1/paniers | 201 | |
| POST | /api/v1/paniers/{id}/lignes | 200 | 404, 409, 422 |
| DELETE | /api/v1/paniers/{id}/lignes/{sku} | 200 | 404 |
| POST | /api/v1/commandes | 201 | 400, 402, 409 |
| GET | /api/v1/commandes/{numero} | 200 | 403, 404 |
| POST | /api/v1/commandes/{numero}/expedition | 200 | 404, 409 |
| DELETE | /api/v1/commandes/{numero} | 204 | 404, 409 |
| POST | /api/v1/assistant/questions | 200 | 422 |

Montants en centimes entiers dans les DTO. Architecture : interface
web → API (validation, DTO) → services (façade commandes, catalogue)
→ domaine et dépôts en mémoire ; l'assistant RAG TF-IDF répond depuis
`donnees/faq/` avec sources, seuil de pertinence et filtre
anti-injection, sans clé API (Ollama local optionnel via `SOUK_IA`).

Limites connues : données en mémoire (perdues au redémarrage), pas
d'authentification réelle (`X-Client-Email` simulé), stock concurrent
non protégé.
