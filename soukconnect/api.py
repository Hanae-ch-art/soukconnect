"""API REST /api/v1 : reçoit, valide, délègue, répond. Aucune règle métier."""

from decimal import Decimal
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, Query, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from soukconnect.catalogue import ProduitIntrouvable
from soukconnect.client import Client
from soukconnect.depots import RessourceIntrouvable
from soukconnect.donnees_demo import Etat, creer_etat_demo
from soukconnect.exceptions import (
    ErreurSoukConnect,
    PaiementRefuse,
    PanierVide,
    StockInsuffisant,
    TransitionInterdite,
)
from soukconnect.schemas import (
    CategorieDto,
    CommandeDto,
    CommandeIn,
    LigneIn,
    PanierDto,
    PanierIn,
    ProduitDto,
    QuestionIn,
    ReponseDto,
)

CODES_HTTP: list[tuple[type[Exception], int]] = [
    (PaiementRefuse, 402),
    (ProduitIntrouvable, 404),
    (RessourceIntrouvable, 404),
    (StockInsuffisant, 409),
    (TransitionInterdite, 409),
    (PanierVide, 400),
    (KeyError, 404),
    (ValueError, 400),
    (ErreurSoukConnect, 400),
]


def creer_app(etat: Etat | None = None) -> FastAPI:
    etat = etat or creer_etat_demo()
    app = FastAPI(title="SoukConnect", version="1.0.0")

    def obtenir_etat() -> Etat:
        return etat

    for type_erreur, code in CODES_HTTP:

        def fabrique(code_http: int):
            async def gerer_erreur(request: Request, exc: Exception) -> JSONResponse:
                return JSONResponse(status_code=code_http, content={"detail": str(exc)})

            return gerer_erreur

        app.add_exception_handler(type_erreur, fabrique(code))

    @app.get("/api/v1/produits", response_model=list[ProduitDto])
    def lister_produits(
        etat: Annotated[Etat, Depends(obtenir_etat)],
        q: str | None = None,
        categorie: str | None = None,
        prix_min: int | None = Query(default=None, alias="prixMin", ge=0),
        prix_max: int | None = Query(default=None, alias="prixMax", ge=0),
    ) -> list[ProduitDto]:
        produits = etat.catalogue.rechercher(
            texte=q,
            categorie=categorie,
            prix_min=Decimal(prix_min) / 100 if prix_min is not None else None,
            prix_max=Decimal(prix_max) / 100 if prix_max is not None else None,
        )
        return [ProduitDto.depuis(p, etat.catalogue.categorie_de(p)) for p in produits]

    @app.get("/api/v1/produits/{sku}", response_model=ProduitDto)
    def detail_produit(sku: str, etat: Annotated[Etat, Depends(obtenir_etat)]) -> ProduitDto:
        produit = etat.catalogue.catalogue.trouver(sku)
        return ProduitDto.depuis(produit, etat.catalogue.categorie_de(produit))

    @app.get("/api/v1/categories", response_model=CategorieDto)
    def categories(etat: Annotated[Etat, Depends(obtenir_etat)]) -> CategorieDto:
        return CategorieDto.depuis(etat.catalogue.categories)

    @app.post("/api/v1/paniers", response_model=PanierDto, status_code=201)
    def creer_panier(entree: PanierIn, etat: Annotated[Etat, Depends(obtenir_etat)]) -> PanierDto:
        identifiant, panier = etat.paniers.creer(Client(entree.nom, entree.email, entree.ville))
        return PanierDto.depuis(identifiant, panier)

    @app.get("/api/v1/paniers/{panier_id}", response_model=PanierDto)
    def voir_panier(panier_id: str, etat: Annotated[Etat, Depends(obtenir_etat)]) -> PanierDto:
        return PanierDto.depuis(panier_id, etat.paniers.obtenir(panier_id))

    @app.post("/api/v1/paniers/{panier_id}/lignes", response_model=PanierDto)
    def ajouter_ligne(
        panier_id: str, entree: LigneIn, etat: Annotated[Etat, Depends(obtenir_etat)]
    ) -> PanierDto:
        panier = etat.paniers.obtenir(panier_id)
        panier.ajouter(etat.catalogue.catalogue.trouver(entree.sku), entree.quantite)
        return PanierDto.depuis(panier_id, panier)

    @app.delete("/api/v1/paniers/{panier_id}/lignes/{sku}", response_model=PanierDto)
    def retirer_ligne(
        panier_id: str, sku: str, etat: Annotated[Etat, Depends(obtenir_etat)]
    ) -> PanierDto:
        panier = etat.paniers.obtenir(panier_id)
        panier.retirer(etat.catalogue.catalogue.trouver(sku))
        return PanierDto.depuis(panier_id, panier)

    @app.post("/api/v1/commandes", response_model=CommandeDto, status_code=201)
    def passer_commande(
        entree: CommandeIn, etat: Annotated[Etat, Depends(obtenir_etat)]
    ) -> CommandeDto:
        panier = etat.paniers.obtenir(entree.panier_id)
        moyen = etat.paiements.creer(
            entree.moyen,
            {"numero_carte": entree.numero_carte, "telephone": entree.telephone},
        )
        return CommandeDto.depuis(etat.service_commande.passer_commande(panier, moyen))

    @app.get("/api/v1/commandes/{numero}", response_model=CommandeDto)
    def voir_commande(
        numero: str,
        etat: Annotated[Etat, Depends(obtenir_etat)],
        x_client_email: str | None = Header(default=None),
    ) -> CommandeDto | JSONResponse:
        commande = etat.commandes.obtenir(numero)
        if x_client_email and x_client_email != commande.client.email:
            return JSONResponse(status_code=403, content={"detail": "Accès refusé"})
        return CommandeDto.depuis(commande)

    @app.post("/api/v1/commandes/{numero}/expedition", response_model=CommandeDto)
    def expedier_commande(numero: str, etat: Annotated[Etat, Depends(obtenir_etat)]) -> CommandeDto:
        return CommandeDto.depuis(etat.service_commande.expedier(numero))

    @app.delete("/api/v1/commandes/{numero}", status_code=204)
    def annuler_commande(numero: str, etat: Annotated[Etat, Depends(obtenir_etat)]) -> Response:
        etat.service_commande.annuler(numero)
        return Response(status_code=204)

    @app.post("/api/v1/assistant/questions", response_model=ReponseDto)
    def poser_question(
        entree: QuestionIn, etat: Annotated[Etat, Depends(obtenir_etat)]
    ) -> ReponseDto:
        reponse = etat.assistant.repondre(entree.question)
        return ReponseDto(reponse=reponse.texte, sources=reponse.sources, score=reponse.score)

    dossier_web = Path(__file__).resolve().parent.parent / "web"
    if dossier_web.exists():
        app.mount("/", StaticFiles(directory=dossier_web, html=True), name="web")
    return app


app = creer_app()
