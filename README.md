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
