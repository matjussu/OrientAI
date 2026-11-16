"""Billet signé du site vers le moteur (contrat comptes, docs/comptes/CONTRACT.md, section 2 ; ordre 2026-11-05-0135).

La clé commune ne suffit plus : une route oubliée sur le site ou une clé qui fuit donneraient un accès illimité au cerveau
(étude du 03/11, section 6.2). Le billet porte le tour, un sujet opaque, la classe et le mode, pour 300 s, une seule fois.

Vecteurs : docs/comptes/CONTRACT-vecteurs.json, rejoués par tests/api/test_billet.py.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posés en prod :
- `billet_non_verifie` : la signature n'est plus contrôlée ;
- `billet_rejouable` : un `tour_id` déjà lancé repart ;
- `usage_ignore` : le champ `usage` n'est plus contrôlé par les routes (contrat de reprise, docs/reprise/CONTRACT.md, 4).
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import os
import re
import threading
import time
from dataclasses import dataclass, field

CLASSES = ("sans_compte", "gratuit", "premium", "temoin")
MODES = ("complet", "quota", "pause")
MOTIFS_PAUSE = ("quarante", "blocage", "indisponible", "budget")
ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
DUREE_MAX_S = 300
AVANCE_MAX_S = 30
# Un tour ne vit pas plus que la route (240 s, limite_tour) : au-delà, son `tour_id` ne peut plus revenir, le billet ayant
# expiré à 300 s. Le titre part à la première trame : 10 minutes le couvrent (contrat, section 5).
GARDE_TOUR_S = 900.0
ETATS = ("off", "verifie", "exige")
# Contrat de reprise (docs/reprise/CONTRACT.md, 4) : absent pour le billet d'un envoi ; `reprise` et `arret` ne valent que
# pour leur route. Une valeur inconnue est une forme refusée.
USAGES = ("reprise", "arret")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in ("billet_non_verifie", "billet_rejouable", "usage_ignore") else None


class BilletRefuse(Exception):
    """Le motif va au journal, jamais dans la réponse."""

    def __init__(self, motif: str):
        super().__init__(motif)
        self.motif = motif


@dataclass(frozen=True)
class Billet:
    tour_id: str
    sujet: str
    cid: str
    classe: str
    mode: str
    motif_pause: str | None
    sans_cerveau: bool = False
    # Contrat v2 (A modifié, O1) : la case « Aider à améliorer Claire » effective au moment du billet. Absent : faux. Levé
    # sur un visiteur ou un témoin : servi, jamais copié (`anomalie`).
    relecture: bool = False
    anomalie: str | None = None
    usage: str | None = None


def usage_accepte(billet: Billet, attendu: str | None) -> bool:
    """Le billet sert à cette route (contrat de reprise, 4) : `None` pour l'envoi et le titre, `reprise`, `arret`."""
    return billet.usage == attendu or _sabotage() == "usage_ignore"


def etat_verification() -> dict:
    """`ORIENTIA_BILLET` : absente, `verifie`, pour qu'une fusion seule ne change rien au service (procédure de L1). Valeur
    inconnue : `exige` et une anomalie, une faute de frappe ne rouvre jamais le service."""
    brut = os.environ.get("ORIENTIA_BILLET")
    if brut is None or not brut.strip():
        return {"etat": "verifie", "anomalie": None}
    if brut.strip() in ETATS:
        return {"etat": brut.strip(), "anomalie": None}
    return {"etat": "exige", "anomalie": f"ORIENTIA_BILLET={brut.strip()!r} inconnue ; connues : {', '.join(ETATS)}"}


def _secrets() -> list[str]:
    return [s for s in (os.environ.get("CLAIRIERE_BILLET_SECRET"), os.environ.get("CLAIRIERE_BILLET_SECRET_PRECEDENT")) if s]


def _b64(texte: str) -> bytes:
    if not re.fullmatch(r"[A-Za-z0-9_-]*", texte):
        raise BilletRefuse("forme")
    try:
        return base64.urlsafe_b64decode(texte + "=" * (-len(texte) % 4))
    except (binascii.Error, ValueError) as exc:
        raise BilletRefuse("forme") from exc


def verifier(brut: str, cid: str, maintenant: float | None = None, controler_cid: bool = True) -> Billet:
    """Rend le billet, ou lève `BilletRefuse`. La signature porte sur les octets du corps, donc rien n'est relu avant elle."""
    morceaux = brut.split(".") if isinstance(brut, str) else []
    if len(morceaux) != 3 or morceaux[0] != "v1":
        raise BilletRefuse("forme")
    secrets_ = _secrets()
    if not secrets_:
        raise BilletRefuse("secret_absent")
    sig = _b64(morceaux[2])
    entete = f"v1.{morceaux[1]}".encode("ascii", "replace")
    bonne = any(hmac.compare_digest(sig, hmac.new(s.encode(), entete, hashlib.sha256).digest()) for s in secrets_)
    if not bonne and _sabotage() != "billet_non_verifie":
        raise BilletRefuse("signature")
    try:
        c = json.loads(_b64(morceaux[1]).decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise BilletRefuse("forme") from exc
    if not isinstance(c, dict) or c.get("v") != 1:
        raise BilletRefuse("forme")
    motif = c.get("motif_pause")
    for nom in ("tour_id", "sujet", "cid"):
        if not isinstance(c.get(nom), str) or not ID.fullmatch(c[nom]):
            raise BilletRefuse("forme")
    if c.get("classe") not in CLASSES or c.get("mode") not in MODES or (motif is not None and motif not in MOTIFS_PAUSE):
        raise BilletRefuse("forme")
    iat, exp = c.get("iat"), c.get("exp")
    if type(iat) is not int or type(exp) is not int:
        raise BilletRefuse("forme")
    t = time.time() if maintenant is None else maintenant
    if exp < t:
        raise BilletRefuse("expire")
    if iat > t + AVANCE_MAX_S:
        raise BilletRefuse("horloge")
    if exp - iat > DUREE_MAX_S:
        raise BilletRefuse("duree")
    if controler_cid and c["cid"] != cid:
        raise BilletRefuse("conversation")
    if "relecture" in c and type(c["relecture"]) is not bool:
        raise BilletRefuse("forme")
    usage = c.get("usage")
    if usage is not None and usage not in USAGES:
        raise BilletRefuse("forme")
    relecture, anomalie = c.get("relecture") is True, None
    if relecture and c["classe"] in ("sans_compte", "temoin"):
        relecture, anomalie = False, f"relecture_{'sans_compte' if c['classe'] == 'sans_compte' else 'temoin'}"
    return Billet(c["tour_id"], c["sujet"], c["cid"], c["classe"], c["mode"], motif, c.get("sans_cerveau") is True,
                  relecture, anomalie, usage)


def signer(charge: dict, secret: str | None = None) -> str:
    """Pour les témoins (`scripts/prod/fumee_v2.py`, classe `temoin`) et les tests. En prod, c'est le site qui signe."""
    corps = base64.urlsafe_b64encode(json.dumps(charge, ensure_ascii=False).encode("utf-8")).rstrip(b"=").decode("ascii")
    entete = f"v1.{corps}"
    cle = secret or os.environ["CLAIRIERE_BILLET_SECRET"]
    sig = base64.urlsafe_b64encode(hmac.new(cle.encode(), entete.encode("ascii"), hashlib.sha256).digest()).rstrip(b"=").decode("ascii")
    return f"{entete}.{sig}"


@dataclass
class RegistreTours:
    """Les tours lancés par un billet, en mémoire : une seule instance (CONTRAT-prod). Un redémarrage l'oublie : un billet
    déjà servi peut alors repartir une fois pendant ses 300 s, borné par le budget (limite assumée, contrat section 11)."""

    garde_s: float = GARDE_TOUR_S
    horloge: object = time.monotonic
    _tours: dict = field(default_factory=dict)
    _verrou: threading.Lock = field(default_factory=threading.Lock)

    def _purger(self, t: float) -> None:
        for k in [k for k, v in self._tours.items() if t - v["lance_a"] > self.garde_s]:
            del self._tours[k]

    def deja_lance(self, tour_id: str) -> bool:
        with self._verrou:
            self._purger(self.horloge())
            return tour_id in self._tours and _sabotage() != "billet_rejouable"

    def marquer(self, tour_id: str) -> None:
        with self._verrou:
            self._tours[tour_id] = {"lance_a": self.horloge(), "titre": False}

    def prendre_titre(self, tour_id: str) -> str:
        """`ok`, `inconnu` ou `deja`. Une seule fois par tour, et de façon atomique : deux demandes, un titre."""
        with self._verrou:
            self._purger(self.horloge())
            tour = self._tours.get(tour_id)
            if tour is None:
                return "inconnu"
            if tour["titre"]:
                return "deja"
            tour["titre"] = True
            return "ok"
