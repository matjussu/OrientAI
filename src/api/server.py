"""Serveur FastAPI d'OrientAI : sert le cerveau v2 à la plateforme Next.js (`OrientAI_Platform`).

Depuis le lot 3 de la mise en prod (ordre 2026-10-01-1412, décision de Matteo 11043), le serveur ne charge plus le
pipeline v1 : `/answer` et `/answer/stream` rendent 410, et aucun client Mistral n'est construit hors du point
d'accès UE. Le code du v1 (`src/rag/`) reste dans le dépôt : le v2 en garde le filtre de sujet, et les bancs le
rejouent (`src/eval/multiversion/versions/prod.py`). Contrat : `docs/prod/CONTRAT-prod.md` (section 11) et
`docs/prod/CONTRAT-interface-v2.md`.

Boot local :
    ./scripts/run_api.sh

Sécurité :
- Bearer token via `ORIENTIA_API_KEY` (comparaison `hmac.compare_digest`)
- CORS strict en prod (uniquement `PLATFORM_ORIGIN`)
- Rate limit en mémoire, 10 requêtes par minute et par IP
- Refus des injections de prompt grossières, retrait des jetons de contrôle Mistral
- Un seul worker uvicorn : la mémoire des conversations du v2 vit dans le processus
- Logs JSON sans PII

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posés en prod :
- `client_hors_ue` : le démarrage construit un client Mistral sans `server_url`, donc vers api.mistral.ai ;
- `pipeline_v1_importe` : l'import du serveur charge le pipeline v1 ;
- `sante_cles_reordonnees` : `/health` rend le bloc v2 avec ses clés dans un autre ordre (les mots-clés des
  moniteurs externes disparaissent) ;
- `debit_par_adresse` : les fiches et les signalements ignorent le sujet du billet et comptent par adresse, comme
  avant (B368 : un seul compteur pour tous les élèves servis par une même sortie de Vercel).
"""
from __future__ import annotations

import asyncio
import functools
import hmac
import json
import logging
import os
import re
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, StreamingResponse

from src.api import billet as billets
from src.api import budget as budgets
from src.api import court as courts
from src.api import fiches as fiches_base
from src.api import fiche_ecole
from src.api import garde_version
from src.api import recherche as recherche_base
from src.api import signalements
from src.api import v2 as service_v2
from src.api.controle_cle import ControleCle
from src.api.schemas import ErrorResponse, HealthResponse, RepriseRequest, V2Request

if os.environ.get("ORIENTIA_SABOTAGE_PROD") == "pipeline_v1_importe":
    import src.rag.factory  # noqa: F401 (levier de falsification : le défaut que le lot 3 interdit)

# ───────────────────────────── Logging ──────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("orientia.api")

# ───────────────────────────── Config / globals ─────────────────────────────

# Version du service : celle du cerveau servi (bloc `v2` de `/health`), lue à sa seule source (lot B : une constante
# recopiée ici disait encore « v2e5 » après le passage à v2f). L'ancienne valeur `v4.1` était celle du v1.
from src.api.v2 import VERSION as _VERSION  # noqa: E402

# Message des routes du v1, retirées au lot 3.
_V1_RETIRE = "Le v1 est retiré depuis le 01/10/2026 ; la plateforme utilise /v2/answer/stream."

# Lu par `src/eval/multiversion/versions/prod.py`, qui rejoue le v1 aux bancs. Le serveur ne s'en sert plus.
_MISTRAL_TIMEOUT_MS = 25_000

# Cerveau v2 : démarré au lifespan. S'il ne démarre pas, `/health` rend `ok: false` et dit pourquoi ; il n'y a plus de
# v1 pour servir à sa place.
_v2: "service_v2.ServiceV2 | None" = None
_v2_raison: str | None = "non démarré"
_controle_cle = ControleCle()
# Contrat comptes, docs/comptes/CONTRACT.md : budget du jour, tours lancés par un billet, résumés par sujet.
_budget = budgets.Budget()
_tours = billets.RegistreTours()
_resumes = courts.CompteurResumes()

# ───────────────────────────── Lifespan ─────────────────────────────────────


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Démarre le v2. Aucun client Mistral n'est construit ici : le v2 fabrique les siens à chaque tour, sur le point
    d'accès UE (`src/api/v2.py`, `fabrique_mistral`)."""
    global _v2, _v2_raison
    if os.environ.get("ORIENTIA_SABOTAGE_PROD") == "client_hors_ue":
        from mistralai.client import Mistral
        Mistral(api_key=os.environ.get("MISTRAL_API_KEY") or "sabotage")  # levier : défaut que le lot 3 interdit
    try:
        _v2, _v2_raison = service_v2.demarrer(), None
        logger.info("v2 prêt : %s", json.dumps(_v2.empreinte))
    except Exception as exc:  # noqa: BLE001 (le serveur démarre quand même : /health dit pourquoi le v2 manque)
        _v2, _v2_raison = None, str(exc)[:300]
        logger.error("v2 indisponible : %s", _v2_raison)
    # Hors Railway seulement : version, commit, branche, base, et écarts au /health de prod (src/api/garde_version.py).
    # Un appelable : inactive (Railway), la garde n'évalue rien ; active, elle l'appelle dans sa partie qui ne lève pas.
    await asyncio.to_thread(garde_version.annoncer, _lire_local_garde, logger)
    # Écriture des signalements mesurée dès le démarrage (puis au plus toutes les 5 min, par /health).
    ecriture = signalements.controle_ecriture(force=True)
    (logger.info if ecriture["ok"] else logger.error)("signalements : écriture %s", json.dumps(ecriture, ensure_ascii=False))
    yield
    logger.info("Arrêt du serveur OrientAI")
    _v2 = None


def _lire_local_garde() -> tuple[dict, Path]:
    """Bloc `v2` local et base servie, pour la garde de version (`src/api/garde_version.py`). Appelée par elle seule."""
    return (_v2.sante() if _v2 is not None else {"version": _VERSION}), service_v2.chemin_base()


# ───────────────────────────── App + middleware ─────────────────────────────

app = FastAPI(
    title="OrientIA API",
    version=_VERSION,
    lifespan=lifespan,
)

# CORS — uniquement `PLATFORM_ORIGIN` en prod, ajout de localhost en dev.
_env = os.environ.get("ENV", "dev")
_platform_origin = os.environ.get("PLATFORM_ORIGIN")
_cors_origins: list[str]
if _env == "prod":
    if not _platform_origin:
        logger.warning(
            "ENV=prod but PLATFORM_ORIGIN not set — CORS will reject all browser calls. "
            "Set PLATFORM_ORIGIN to your Vercel domain."
        )
        _cors_origins = []
    else:
        _cors_origins = [_platform_origin]
else:
    _cors_origins = ["http://localhost:3000"]
    if _platform_origin:
        _cors_origins.append(_platform_origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Request-Id"],
)


# ───────────────────────────── Auth Bearer ──────────────────────────────────


async def verify_bearer(authorization: str | None = Header(default=None)):
    """Auth Bearer optionnelle (active uniquement si `ORIENTIA_API_KEY` set).

    Comparaison `hmac.compare_digest` pour éviter les timing attacks.
    """
    expected = os.environ.get("ORIENTIA_API_KEY")
    if not expected:
        return  # auth désactivée en dev local

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    provided = authorization.removeprefix("Bearer ")
    if not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
        raise HTTPException(status_code=401, detail="Invalid Bearer token")


# ───────────────────────────── Rate limit inline ────────────────────────────

# 10 req / 60s par IP — protection minimale contre le scraping qui consommerait
# la clé Mistral (chère). In-memory only ; pour prod multi-instance, swap vers
# Redis (Upstash) post-INRIA.
_RATE_LIMIT_WINDOW_S = 60
_RATE_LIMIT_MAX = 10
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)
# Un visiteur sans cookie est un sujet neuf à chaque appel : sans purge, une clé de plus par requête pour toute la vie du processus.
_RATE_PURGE_TOUS = 1000
_rate_appels = 0


def _client_ip(request: Request) -> str:
    # Railway met l'IP réelle dans `x-forwarded-for` (premier item).
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "anon"


def _check_rate_limit(request: Request, prefixe: str = "", maximum: int | None = None, sujet: str | None = None) -> None:
    """Raise 429 si l'IP a dépassé son quota fenêtre glissante. `prefixe` sépare le compteur d'une route (les fiches
    du panneau ne doivent pas entamer le quota de la conversation). `sujet` (billet) remplace l'adresse : le relais ne
    transmet pas celle de l'élève, le moteur y verrait Vercel pour tout le monde (B368, supposé, non mesuré)."""
    global _rate_appels
    ip = f"sujet:{sujet}" if sujet else _client_ip(request)
    now = time.monotonic()
    _rate_appels += 1
    if _rate_appels >= _RATE_PURGE_TOUS:
        _rate_appels = 0
        for cle in [c for c, b in _rate_buckets.items() if not b or b[-1] < now - _RATE_LIMIT_WINDOW_S]:
            del _rate_buckets[cle]
    bucket = _rate_buckets[prefixe + ip]
    limite = maximum or _RATE_LIMIT_MAX
    # Drop les hits hors-fenêtre
    while bucket and bucket[0] < now - _RATE_LIMIT_WINDOW_S:
        bucket.popleft()
    if len(bucket) >= limite:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Rate limit exceeded: max {limite} requests per "
                f"{_RATE_LIMIT_WINDOW_S}s. Retry shortly."
            ),
        )
    bucket.append(now)


# ───────────────────────────── Sanitization ─────────────────────────────────

# Regex de défense légère contre prompt-injection. Pas une garantie — c'est
# Mistral qui doit faire le gros du travail via son alignement, mais on filtre
# les tentatives les plus grossières pour réduire les démos qui plantent.
_INJECTION_PATTERNS = [
    re.compile(
        r"ignore\s+(previous|above|all|prior)\s+(instructions?|prompts?|rules?|directives?)",
        re.IGNORECASE,
    ),
    re.compile(r"disregard\s+(previous|above|all|prior)\s+(instructions?|prompts?)", re.IGNORECASE),
    re.compile(r"system\s*:\s*you\s+are\s+now", re.IGNORECASE),
]
# Strip des séquences de control-tokens Mistral pour ne pas que l'utilisateur
# puisse forger un faux delimiter.
_MISTRAL_CONTROL_TOKENS = re.compile(r"\[/?INST\]|<\/?s>|<<SYS>>|<</SYS>>", re.IGNORECASE)


def _sanitize_question(question: str) -> str:
    """Refuse les tentatives évidentes de prompt-injection, strip control tokens."""
    if any(p.search(question) for p in _INJECTION_PATTERNS):
        raise HTTPException(
            status_code=400,
            detail=(
                "Question rejected by safety filter (potential prompt injection). "
                "Reformule simplement ta demande d'orientation."
            ),
        )
    cleaned = _MISTRAL_CONTROL_TOKENS.sub("", question)
    return cleaned.strip()


# ───────────────────────────── Error handler ────────────────────────────────


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Standardize error response shape pour matcher le contrat."""
    code_map = {
        400: "INVALID_QUESTION",
        401: "UNAUTHORIZED",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMITED",
        500: "INTERNAL",
        503: "SERVICE_UNAVAILABLE",
        504: "ORIENTIA_TIMEOUT",
    }
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=str(exc.detail) if exc.detail else "Internal error",
            code=code_map.get(exc.status_code, "INTERNAL"),
            request_id=getattr(request.state, "request_id", None),
        ).model_dump(),
    )


# ───────────────────────────── Routes ───────────────────────────────────────


def _sante_v2() -> dict:
    if _v2 is None:
        return {"ok": False, "raison": _v2_raison}
    sante = _v2.sante()
    if os.environ.get("ORIENTIA_SABOTAGE_PROD") == "sante_cles_reordonnees":
        sante = dict(reversed(list(sante.items())))
    return sante


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Le bloc `v2` garde ses clés dans l'ordre : les moniteurs externes cherchent `"v2":{"ok":true,` et
    `"mistral_cle":{"actif":true,"ok":true,` dans le JSON brut (tests/api/test_lot3_retrait_v1.py)."""
    v2 = _sante_v2()
    return HealthResponse(
        ok=v2.get("ok") is True,
        version=_VERSION,
        pipeline_loaded=False,
        index_size=None,
        time=datetime.now(timezone.utc).isoformat(),
        provenance=None,
        v2=v2,
        mistral_cle=await asyncio.to_thread(_controle_cle.etat),
        signalements_ecriture=await asyncio.to_thread(signalements.controle_ecriture),
        budget=await asyncio.to_thread(_budget.sante),
        billet=_sante_billet(),
        relecture=_sante_relecture(),
        memoire=_sante_memoire(),
        reprise=_sante_reprise(),
        fiche_ecole=fiche_ecole.sante(_v2.empreinte.get("base_sha_fichier") if _v2 is not None else None),
    )


def _sante_reprise() -> dict:
    """Le témoin de l'allumage (docs/reprise/CONTRACT.md, 2) : la variable posée seule ne prouve rien, ce bloc dit ce qui est servi."""
    return {"etat": "on" if service_v2.reprise_active() else "off", "garde_s": service_v2.garde_reprise_s(),
            "tours_gardes": len(_v2.gardes) if _v2 is not None else 0, "sabotage": service_v2._sabotage()}


def _sante_memoire() -> dict:
    """Ce qui est servi : `on` sans comptage s'y lit `effectif` faux, avec son anomalie (CONTRAT-memoire 3.2)."""
    from src.api.memoire import etat_memoire
    return {**etat_memoire(), "secret": bool(os.environ.get("CLAIRIERE_MEMOIRE_SECRET"))}


def _sante_relecture() -> dict:
    """Ce qui est servi, pas ce qui est demandé : une valeur inconnue s'y lit `off` avec son anomalie (contrat v2, O3).
    Empreintes (demande de Jarvis du 12/11) : le classement n'est pas le cerveau servi, mais il porte la garantie santé
    des copies ; on doit toujours savoir quel code et quelle consigne ont filtré."""
    from src.relecture.classement import etat_relecture
    e = etat_relecture()
    return {"etat": e["etat"], "anomalie": e["anomalie"], "secret_copie": bool(os.environ.get("CLAIRIERE_COPIE_SECRET")),
            **_empreintes_relecture()}


@functools.lru_cache(maxsize=1)
def _empreintes_relecture() -> dict:
    """Calculées une fois : le code ne change pas pendant que le processus tourne. Même calcul que `src_v2_sha`."""
    import hashlib

    from src.api.v2 import RACINE as RACINE_V2, sha_src_v2
    from src.relecture.classement import CONSIGNE
    return {"src_relecture_sha": sha_src_v2(RACINE_V2 / "src/relecture"),
            "consigne_classement_sha": hashlib.sha256(CONSIGNE.encode("utf-8")).hexdigest()[:12]}


@app.post("/answer", status_code=410)
@app.post("/answer/stream", status_code=410)
async def v1_retire(http_request: Request) -> JSONResponse:
    """Routes du v1, retirées au lot 3 : 410 sans rien lire ni charger, pour tout client resté sur l'ancien contrat."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    return JSONResponse(status_code=410,
                        content=ErrorResponse(error=_V1_RETIRE, code="GONE", request_id=request_id).model_dump())


# ───────────────────────────── /v2 (ordre 2026-09-28-1525, lot 2) ────────────


def _erreur(statut: int, code: str, message: str, request_id: str | None) -> JSONResponse:
    return JSONResponse(status_code=statut,
                        content=ErrorResponse(error=message, code=code, request_id=request_id).model_dump())


def _sante_billet() -> dict:
    etat = billets.etat_verification()
    return {**etat, "secret": bool(os.environ.get("CLAIRIERE_BILLET_SECRET")), "sabotage": billets._sabotage()}


def _lire_billet(http_request: Request, cid: str | None, request_id: str) -> tuple[billets.Billet | None, JSONResponse | None]:
    """Le billet de la requête, selon `ORIENTIA_BILLET` (contrat comptes, 2.4). `cid` None : route sans conversation."""
    etat = billets.etat_verification()["etat"]
    if etat == "off":
        return None, None
    brut = http_request.headers.get("x-clairiere-billet")
    if brut is None:
        if etat == "exige":
            logger.warning(json.dumps({"route": http_request.url.path, "request_id": request_id, "billet": "absent"}))
            return None, _erreur(401, "BILLET_INVALIDE", "Billet requis.", request_id)
        logger.info(json.dumps({"route": http_request.url.path, "request_id": request_id, "billet": "absent_toleré"}, ensure_ascii=False))
        return None, None
    try:
        return billets.verifier(brut, cid or "", controler_cid=cid is not None), None
    except billets.BilletRefuse as refus:
        logger.warning(json.dumps({"route": http_request.url.path, "request_id": request_id, "billet": refus.motif}))
        return None, _erreur(401, "BILLET_INVALIDE", "Billet refusé.", request_id)


def _sujet_facultatif(http_request: Request, request_id: str) -> tuple[str | None, JSONResponse | None]:
    """Sujet du billet pour la limite de débit des fiches et des signalements (B368). Facultatif même en `exige` : ces
    routes ne réservent rien et n'appellent aucun modèle, et la console relaie les fiches sans billet. Absent : la clé
    reste l'adresse, comme avant. Présent mais faux : 401, comme sur les routes qui l'exigent ; un billet ne se forge pas
    sans le secret, donc personne ne choisit son compteur."""
    brut = http_request.headers.get("x-clairiere-billet")
    if brut is None or billets.etat_verification()["etat"] == "off":
        return None, None
    try:
        b = billets.verifier(brut, "", controler_cid=False)
    except billets.BilletRefuse as refus:
        logger.warning(json.dumps({"route": http_request.url.path, "request_id": request_id, "billet": refus.motif}))
        return None, _erreur(401, "BILLET_INVALIDE", "Billet refusé.", request_id)
    if os.environ.get("ORIENTIA_SABOTAGE_PROD") == "debit_par_adresse":
        return None, None
    return b.sujet, None


@app.post("/v2/answer/stream", dependencies=[Depends(verify_bearer)])
async def v2_answer_stream(request: V2Request, http_request: Request):
    """Cerveau v2 en SSE : docs/prod/CONTRAT-interface-v2.md (trames, erreurs, délais, vecteurs), et docs/comptes/CONTRACT.md
    pour le billet, le verrou par sujet, le budget et l'arrêt après le filtre. Ordre : contrat, section 2.3."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    billet, refus = _lire_billet(http_request, request.conversation_id, request_id)
    if refus is not None:
        return refus
    if billet is not None:
        request_id = billet.tour_id      # une seule identité par tour (contrat, 2.2) : c'est aussi `done.tour_id`
        if not billets.usage_accepte(billet, None):
            # Contrat de reprise, 4.1 : un billet de reprise ou d'arrêt ne lance jamais un tour.
            logger.warning(json.dumps({"route": "/v2/answer/stream", "request_id": request_id, "billet": "usage"}))
            return _erreur(401, "BILLET_INVALIDE", "Billet refusé.", request_id)
        if _tours.deja_lance(billet.tour_id):
            return _erreur(409, "BILLET_DEJA_UTILISE", "Ce tour a déjà été lancé.", request_id)
    _check_rate_limit(http_request, sujet=billet.sujet if billet else None)
    http_request.state.request_id = request_id
    if _v2 is None:
        return _erreur(503, "V2_INDISPONIBLE", f"Le v2 n'a pas démarré : {_v2_raison}", request_id)
    question = _sanitize_question(request.question)
    if not _v2.prendre(request.conversation_id):
        return _erreur(409, "CONVERSATION_OCCUPEE", "Un tour de cette conversation est déjà en cours.", request_id)
    if billet is not None and not _v2.prendre_sujet(billet.sujet):
        _v2.rendre(request.conversation_id)
        return _erreur(409, "COMPTE_OCCUPE", "Une question de ce compte est déjà en cours.", request_id)
    # Sans billet (état `verifie`, le temps du passage) : classe `gratuit`, comme le relais de L1 (contrat, 2.1).
    reservation = _budget.ouvrir(billet.classe if billet else "gratuit", billet.mode if billet else "complet",
                                 billet.motif_pause if billet else None)
    if reservation is None:
        _v2.rendre(request.conversation_id)
        if billet is not None:
            _v2.rendre_sujet(billet.sujet)
        return _erreur(503, "V2_INDISPONIBLE", "Trop de tours en cours.", request_id)
    if billet is not None:
        _tours.marquer(billet.tour_id)    # après les verrous : un 409 ne consomme pas le tour, la reprise rejoue le même
    from src.api import memoire as _mem
    contexte = service_v2.ContexteTour(reservation=reservation, budget=_budget, sujet=billet.sujet if billet else None,
                                       tour_id=billet.tour_id if billet else None, avec_billet=billet is not None,
                                       sans_cerveau=bool(billet and billet.sans_cerveau),
                                       relecture=bool(billet and billet.relecture), classe=billet.classe if billet else None,
                                       # CONTRAT-memoire 3 : lue bloc par bloc, jamais de 422 ; None interrupteur coupé.
                                       memoire=_mem.lire(request.memoire, classe=billet.classe if billet else None,
                                                         avec_billet=billet is not None, request_id=request_id),
                                       le=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if billet is not None and billet.anomalie:
        logger.warning("billet %s : %s (servi, jamais copié)", billet.tour_id, billet.anomalie)
    history = [m.model_dump() for m in request.history] if request.history else None
    try:
        tour = service_v2.lancer(_v2, question, request.conversation_id, history, contexte)
    except Exception:
        _v2.rendre(request.conversation_id)
        if billet is not None:
            _v2.rendre_sujet(billet.sujet)
        _budget.solder(reservation, 0.0)
        raise
    gen = service_v2.flux(_v2, tour, request.conversation_id, request_id,
                          mesure_cout=http_request.headers.get("x-orientia-mesure-cout") == "1")
    return StreamingResponse(gen, media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no",
                                      "Connection": "keep-alive"})


def _billet_de_reprise(http_request: Request, cid: str, usage: str, request_id: str) -> tuple[billets.Billet | None, JSONResponse | None]:
    """Contrat de reprise, 4.2 et 4.3 : billet obligatoire, quel que soit `ORIENTIA_BILLET`, et de cet usage."""
    billet, refus = _lire_billet(http_request, cid, request_id)
    if refus is not None:
        return None, refus
    if billet is None or not billets.usage_accepte(billet, usage):
        logger.warning(json.dumps({"route": http_request.url.path, "request_id": request_id, "billet": "absent" if billet is None else "usage"}))
        return None, _erreur(401, "BILLET_INVALIDE", "Billet refusé.", request_id)
    return billet, None


def _tour_de(billet: billets.Billet, cid: str):
    """Le tour gardé de ce billet, s'il appartient à ce sujet et à cette conversation ; None sinon, sans dire pourquoi."""
    tour = service_v2.retrouver(_v2, billet.tour_id) if _v2 is not None else None
    if tour is None or tour.contexte is None:
        return None
    meme_sujet = tour.contexte.sujet == billet.sujet or service_v2._sabotage() == "reprise_sans_sujet"
    return tour if meme_sujet and tour.cid == cid else None


@app.post("/v2/answer/reprise", dependencies=[Depends(verify_bearer)])
async def v2_answer_reprise(corps: RepriseRequest, http_request: Request):
    """Rouvre une fenêtre sur un tour : toutes ses trames depuis la première, puis la suite s'il n'est pas fini
    (docs/reprise/CONTRACT.md, 4.2). Aucun verrou, aucune réservation, aucun appel de modèle."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    billet, refus = _billet_de_reprise(http_request, corps.conversation_id, "reprise", request_id)
    if refus is not None:
        return refus
    request_id = billet.tour_id
    _check_rate_limit(http_request, sujet=billet.sujet)
    if not service_v2.reprise_active():
        return _erreur(404, "REPRISE_COUPEE", "Reprise coupée.", request_id)
    tour = _tour_de(billet, corps.conversation_id)
    if tour is None:
        logger.info(json.dumps({"route": "/v2/answer/reprise", "request_id": request_id, "evenement": "reprise_inconnue"}))
        return _erreur(404, "TOUR_INCONNU", "Tour inconnu.", request_id)
    if tour.arrete:
        # À son propriétaire seulement (sujet et conversation contrôlés) : arrêté n'est pas oublié. Le site ne solde rien, l'avis
        # `quitte` arrive à la fin du fil (relecture du 16/11 : confondus, le relais soldait en panne et l'avis ne comptait plus).
        return _erreur(404, "TOUR_ARRETE", "Tour arrêté.", request_id)
    logger.info(json.dumps({"route": "/v2/answer/reprise", "request_id": request_id, "evenement": "reprise_ouverte",
                            "trames_rangees": len(tour.trames), "fini": tour.termine}))
    return StreamingResponse(service_v2.lire(_v2, tour, corps.conversation_id, reprise=True), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no",
                                      "Connection": "keep-alive"})


@app.post("/v2/answer/arret", dependencies=[Depends(verify_bearer)])
async def v2_answer_arret(corps: RepriseRequest, http_request: Request):
    """Arrêter de l'élève (docs/reprise/CONTRACT.md, 4.3) : les lecteurs se ferment, la reprise ne rend plus rien, et la
    question ne compte pas sans texte. Le fil va au bout. 204 dans tous les cas, sans dire si le tour existe."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    billet, refus = _billet_de_reprise(http_request, corps.conversation_id, "arret", request_id)
    if refus is not None:
        return refus
    _check_rate_limit(http_request, sujet=billet.sujet)
    tour = _tour_de(billet, corps.conversation_id) if service_v2.reprise_active() else None
    if tour is not None and not tour.arrete:
        tour.arrete = True
        service_v2._signaler(tour)
        logger.info(json.dumps({"route": "/v2/answer/arret", "request_id": billet.tour_id, "evenement": "tour_arrete",
                                "fini": tour.termine}))
    return Response(status_code=204)


_resumes_memoire = courts.ResumesMemoire()


async def _court_memoire(corps, billet, request_id: str):
    """Usage `memoire` (CONTRAT-memoire v1.5, section 6) : mémoire effective et classe qui y a droit (3.2), un résumé par
    tour, consigne du moteur et contrôles de sortie."""
    from src.api import memoire as _mem
    if not _mem.etat_memoire()["effectif"] or billet is None or billet.classe not in _mem.DROITS:
        return _erreur(403, "MEMOIRE_COUPEE", "Mémoire indisponible pour ce compte.", request_id)
    if not _resumes_memoire.prendre(billet.tour_id):
        return _erreur(409, "BILLET_DEJA_UTILISE", "Ce tour a déjà son résumé.", request_id)
    try:
        texte, cout = await asyncio.to_thread(courts.resumer_memoire, corps.messages_eleve, corps.formations or [])
    except Exception as exc:  # noqa: BLE001 (le site a son secours : une ligne sans modèle, Q3 A)
        logger.error(json.dumps({"route": "/v2/court", "request_id": request_id, "usage": "memoire", "erreur": type(exc).__name__}))
        return _erreur(502, "MODELE_EN_PANNE", "Le modèle n'a pas répondu.", request_id)
    _budget.compter(cout)
    logger.info(json.dumps({"route": "/v2/court", "request_id": request_id, "usage": "memoire", "cout_usd": cout,
                            "texte": texte is not None}))
    return JSONResponse({"texte": texte, "modele": courts.MODELE_COURT, "cout_usd": cout}, headers={"Cache-Control": "no-store"})


@app.post("/v2/court", dependencies=[Depends(verify_bearer)])
async def v2_court(corps: courts.CourtRequest, http_request: Request):
    """Titre et résumé pour le site, comptés au budget (contrat comptes, section 5). Un titre exige un tour lancé, une fois."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    billet, refus = _lire_billet(http_request, None, request_id)
    if refus is not None:
        return refus
    if billet is not None and not billets.usage_accepte(billet, None):
        return _erreur(401, "BILLET_INVALIDE", "Billet refusé.", request_id)
    _check_rate_limit(http_request, prefixe="court:", maximum=_FICHES_RATE_MAX, sujet=billet.sujet if billet else None)
    if not _budget.permet(billet.classe if billet else "gratuit"):
        logger.info(json.dumps({"route": "/v2/court", "request_id": request_id, "usage": corps.usage, "refus": "budget"}))
        return _erreur(429, "PAUSE", "Budget du jour atteint.", request_id)
    if billet is not None and corps.usage == "titre":
        etat = _tours.prendre_titre(billet.tour_id)
        if etat != "ok":
            logger.info(json.dumps({"route": "/v2/court", "request_id": request_id, "usage": "titre", "refus": etat, "tour_id": billet.tour_id}))
        if etat == "inconnu":
            return _erreur(403, "TOUR_INCONNU", "Aucun tour lancé sous cet identifiant.", request_id)
        if etat == "deja":
            return _erreur(409, "BILLET_DEJA_UTILISE", "Ce tour a déjà son titre.", request_id)
    if billet is not None and corps.usage == "resume" and not _resumes.prendre(billet.sujet, _budget.jour):
        return _erreur(429, "RATE_LIMITED", "Trop de résumés aujourd'hui.", request_id)
    if corps.usage == "memoire":
        return await _court_memoire(corps, billet, request_id)
    try:
        texte, cout = await asyncio.to_thread(courts.appeler, corps.systeme, corps.texte, corps.max_tokens)
    except Exception as exc:  # noqa: BLE001 (le site garde la question coupée, comme aujourd'hui en cas d'échec)
        logger.error(json.dumps({"route": "/v2/court", "request_id": request_id, "usage": corps.usage, "erreur": type(exc).__name__}))
        return _erreur(502, "MODELE_EN_PANNE", "Le modèle n'a pas répondu.", request_id)
    _budget.compter(cout)
    logger.info(json.dumps({"route": "/v2/court", "request_id": request_id, "usage": corps.usage, "cout_usd": cout}))
    return JSONResponse({"texte": texte, "modele": courts.MODELE_COURT, "cout_usd": cout}, headers={"Cache-Control": "no-store"})


# Quota propre aux fiches : ouvrir le panneau, faire défiler précédent et suivant, rafraîchir la frise. 60 par minute
# (supposé suffisant pour un élève ; lecture SQLite d'environ 16 ms pour 50 fiches, contrat section 3.2).
_FICHES_RATE_MAX = 60


@app.get("/v2/fiches", dependencies=[Depends(verify_bearer)])
async def v2_fiches(http_request: Request, ids: str = ""):
    """Fiches du panneau, tirées de la base C (docs/panneau/CONTRAT-panneau.md, section 3) : aucun modèle appelé.
    `ids` : 1 à 50 identifiants `espace:code` séparés par des virgules ; un id inconnu de la base est rendu dans
    `inconnus`, sans erreur."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    sujet, refus = _sujet_facultatif(http_request, request_id)
    if refus is not None:
        return refus
    _check_rate_limit(http_request, prefixe="fiches:", maximum=_FICHES_RATE_MAX, sujet=sujet)
    if _v2 is None:
        return _erreur(503, "V2_INDISPONIBLE", f"Le v2 n'a pas démarré : {_v2_raison}", request_id)
    try:
        liste = fiches_base.lire_ids(ids)
    except fiches_base.IdsInvalides as exc:
        return _erreur(400, "IDS_INVALIDES", str(exc), request_id)
    service = _v2
    corps = await asyncio.to_thread(lambda: fiches_base.lire(service_v2._connexion(service.outils), liste,
                                                             appeler_modele=service.fil,
                                                             base_sha=service.empreinte.get("base_sha_fichier")))
    corps["base_sha_fichier"] = service.empreinte.get("base_sha_fichier")
    return JSONResponse(corps, headers={"Cache-Control": "no-store"})


# Quota propre à la recherche de la console d'administration : 30 par minute (supposé suffisant pour une personne qui
# tape ses recherches, non mesuré). Compteur `recherche:`, séparé de `fiches:` : la console n'entame pas le quota des
# élèves.
_RECHERCHE_RATE_MAX = 30
# Erreur d'outil -> code de la réponse 400 (les deux erreurs que `Outils.executer` rend sur ces outils).
_RECHERCHE_ERREURS = {"parametres_invalides": "PARAMETRES_INVALIDES", "filtre_invalide": "FILTRE_INVALIDE"}


@app.get("/v2/recherche", dependencies=[Depends(verify_bearer)])
async def v2_recherche(http_request: Request):
    """Recherche de la console (src/api/recherche.py) : `trouver_formation` si `texte` est donné, sinon
    `chercher_formations` sur ses filtres, avec les schémas de la version servie. Aucun modèle appelé. Rend le
    `Resultat` de l'outil, `outil`, `arguments` et `base_sha_fichier` ; 400 si l'outil refuse ses paramètres."""
    _check_rate_limit(http_request, prefixe="recherche:", maximum=_RECHERCHE_RATE_MAX)
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    if _v2 is None:
        return _erreur(503, "V2_INDISPONIBLE", f"Le v2 n'a pas démarré : {_v2_raison}", request_id)
    service = _v2
    try:
        nom, args = recherche_base.requete(service.outils, http_request.query_params)
    except recherche_base.RequeteInvalide as exc:
        return _erreur(400, "RECHERCHE_INVALIDE", str(exc), request_id)
    res = await asyncio.to_thread(recherche_base.executer, service.outils, nom, args, appeler_modele=service.fil)
    if res.erreur:
        return _erreur(400, _RECHERCHE_ERREURS.get(res.erreur, "RECHERCHE_INVALIDE"), res.texte, request_id)
    corps = recherche_base.corps(nom, args, res)
    corps["base_sha_fichier"] = service.empreinte.get("base_sha_fichier")
    return JSONResponse(corps, headers={"Cache-Control": "no-store"})


# Signalements (contrat C3 de la refonte Clairière, src/api/signalements.py) : 10 par minute, par sujet du billet s'il y en
# a un, sinon par adresse (supposé large : un élève signale une réponse, pas une rafale).
_SIGNALEMENTS_RATE_MAX = 10


@app.post("/v2/signalements", dependencies=[Depends(verify_bearer)])
async def v2_signalements(corps: signalements.Signalement, http_request: Request):
    """Enregistre un signalement : 201 {id} à la création, 200 {id} (même id) pour un tour déjà signalé, 422 si le corps
    sort du contrat. Aucun modèle appelé."""
    request_id = http_request.headers.get("x-request-id") or str(uuid.uuid4())
    sujet, refus = _sujet_facultatif(http_request, request_id)
    if refus is not None:
        return refus
    _check_rate_limit(http_request, prefixe="signalements:", maximum=_SIGNALEMENTS_RATE_MAX, sujet=sujet)
    ident, cree = await asyncio.to_thread(signalements.enregistrer, corps)
    contenu = {"id": ident}
    # E1 (contrat v2) : avec le comptage allumé, le thème du tour tant qu'il est dans la mémoire de 2 h, sinon « inconnu ».
    # Éteint, la réponse reste celle du contrat C3 (la clé seule `id`) : la fusion ne change rien.
    from src.relecture.classement import etat_relecture
    if etat_relecture()["etat"] != "off":
        contenu["theme"] = _v2.relecture.theme(corps.tour_id) if _v2 is not None else "inconnu"
    return JSONResponse(contenu, status_code=201 if cree else 200, headers={"Cache-Control": "no-store"})


_SONDE_MAX_S = 300


@app.get("/v2/sonde", dependencies=[Depends(verify_bearer)])
async def v2_sonde(duree: int = 190):
    """Sonde de durée gratuite (CONTRAT-prod, section 5, étape 4) : un flux de keepalive pendant `duree` secondes,
    puis `done`. Aucun modèle appelé. Sert à mesurer si la chaîne navigateur, relais Vercel, Railway tient un flux
    aussi long que le pire tour du v2."""
    duree = max(1, min(int(duree), _SONDE_MAX_S))

    async def gen():
        t0 = time.perf_counter()
        yield service_v2.trame({"type": "etape", "texte": f"sonde de {duree} s"})
        while (reste := duree - (time.perf_counter() - t0)) > 0:
            await asyncio.sleep(min(service_v2.HEARTBEAT_S, reste))
            yield service_v2.KEEPALIVE
        yield service_v2.trame({"type": "done", "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                                "sonde": True})

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"})
