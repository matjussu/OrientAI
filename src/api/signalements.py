"""Signalements d'une réponse (contrat C3 de la refonte Clairière, docs/clairiere/README.md ; décision de Matteo 12697,
15/10 : option A, conservation 12 mois).

Un signalement est une ligne JSON ajoutée à un fichier, sous verrou, dans un dossier à part du volume Railway (hors des
dossiers de la base C, qu'un changement de base remplace). Rien d'autre n'est écrit que les champs du contrat et
l'horodatage de réception : ni adresse IP, ni en-têtes. La mention de l'écran 4.5 du site (« Nous envoyons cette question
et cette réponse avec votre signalement, rien d'autre de votre conversation ») est une promesse ; le test vérifie la
liste exacte des clés écrites.

- Un même `tour_id` signalé deux fois rend le même identifiant, sans seconde ligne.
- Les lignes de plus de 12 mois sont retirées à chaque écriture (purge), le fichier étant réécrit d'un coup
  (`os.replace`), jamais tronqué en place.

Dossier : `ORIENTIA_SIGNALEMENTS_DIR`, sinon `signalements/` sous le point de montage du volume s'il existe
(`/app/data/embeddings`, relevé par `railway volume list` le 15/10), sinon `data/signalements/` du dépôt (hors git).

Écriture mesurée (`controle_ecriture`, bloc `signalements_ecriture` de `/health`, lu par le canary) : un fichier témoin
écrit, relu puis supprimé dans le dossier, au démarrage puis au plus toutes les `PERIODE_CONTROLE_S` secondes. Le dépôt
d'un signalement n'est pas un témoin : aucun n'arrive peut-être pendant des jours, et le volume peut passer en lecture
seule entre deux.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posés en prod :
- `purge_inerte` : la purge ne retire rien ;
- `doublon` : un tour déjà signalé est réécrit ;
- `cle_en_trop` : une clé hors contrat (une adresse) est écrite.
"""
from __future__ import annotations

import json
import os
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SABOTAGES = ("purge_inerte", "doublon", "cle_en_trop")
VOLUME = Path("/app/data/embeddings")
FICHIER = "signalements.jsonl"
MOIS_CONSERVATION = 12
# Champs écrits, dans cet ordre : ceux du contrat C3 et l'horodatage. Rien d'autre.
CLES = ("id", "recu_le", "conversation_id", "tour_id", "motif", "detail", "question", "reponse", "version")

_verrou = threading.Lock()
PERIODE_CONTROLE_S = 300
_controle: dict = {"t": None, "etat": None}


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


class Signalement(BaseModel):
    """Corps de `POST /v2/signalements` (contrat C3). Plafonds de question et réponse : un appel ne remplit pas le
    stockage (proposés au contrat, 4 000 et 20 000 caractères)."""
    model_config = ConfigDict(extra="ignore")

    conversation_id: str = Field(min_length=1, max_length=100)
    tour_id: str = Field(min_length=1, max_length=100)
    motif: Literal["fausse", "hors_question", "autre"]
    detail: str = Field(default="", max_length=1000)
    question: str = Field(min_length=1, max_length=4000)
    reponse: str = Field(min_length=1, max_length=20000)
    version: str = Field(min_length=1, max_length=20)


def dossier() -> Path:
    d = os.environ.get("ORIENTIA_SIGNALEMENTS_DIR")
    if d:
        return Path(d)
    if VOLUME.is_dir():
        return VOLUME / "signalements"
    return Path(__file__).resolve().parents[2] / "data/signalements"


def _lire(chemin: Path) -> list[dict]:
    if not chemin.exists():
        return []
    out = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.strip():
            out.append(json.loads(ligne))
    return out


def _moins_12_mois(maintenant: datetime) -> datetime:
    """Même jour, 12 mois plus tôt (le 29 février devient le 28)."""
    annee = maintenant.year - MOIS_CONSERVATION // 12
    try:
        return maintenant.replace(year=annee)
    except ValueError:
        return maintenant.replace(year=annee, day=28)


def purger(lignes: list[dict], maintenant: datetime) -> list[dict]:
    if _sabotage() == "purge_inerte":
        return lignes
    limite = _moins_12_mois(maintenant)
    return [x for x in lignes if datetime.fromisoformat(x["recu_le"]) >= limite]


TEXTE_RETIRE = "[retiré : message sensible]"


def _porte_detresse(s: Signalement) -> bool:
    """D4 : le texte d'une détresse ne se garde pas, et ce fichier vit 12 mois en clair (revue du 05/11). Mêmes expressions que le filtre, sur ce que l'élève a écrit, sans appel au modèle.
    Ce que seul le modèle a reconnu : le site retire le texte avant l'envoi (`corpsSignalement`, côté site)."""
    from src.v2.routeur import mal_etre, vital
    return any(vital(t) or mal_etre(t)[0] != "aucun" for t in (s.question, s.detail) if t)


def enregistrer(s: Signalement, maintenant: datetime | None = None) -> tuple[str, bool]:
    """Ajoute le signalement ; rend (identifiant, créé). Un `tour_id` déjà présent rend son identifiant, sans écrire."""
    if _porte_detresse(s):
        s = s.model_copy(update={"question": TEXTE_RETIRE, "reponse": TEXTE_RETIRE, "detail": ""})
    maintenant = maintenant or datetime.now(timezone.utc)
    d = dossier()
    d.mkdir(parents=True, exist_ok=True)
    chemin = d / FICHIER
    with _verrou:
        lignes = _lire(chemin)
        gardees = purger(lignes, maintenant)
        deja = next((x for x in gardees if x["tour_id"] == s.tour_id), None)
        if deja and _sabotage() != "doublon":
            if len(gardees) != len(lignes):
                _ecrire(chemin, gardees)
            return deja["id"], False
        ligne = {"id": uuid.uuid4().hex, "recu_le": maintenant.isoformat(), **{k: getattr(s, k) for k in CLES[2:]}}
        if _sabotage() == "cle_en_trop":
            ligne["client"] = "127.0.0.1"
        if len(gardees) != len(lignes):
            _ecrire(chemin, gardees + [ligne])
        else:
            with chemin.open("a", encoding="utf-8") as f:
                f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        return ligne["id"], True


def controle_ecriture(force: bool = False) -> dict:
    """`{"ok": True, "mesure_le": ...}` si un fichier témoin s'écrit, se relit et se supprime dans le dossier des
    signalements ; `{"ok": False, "raison": ..., "mesure_le": ...}` sinon. Mesure gardée `PERIODE_CONTROLE_S` secondes."""
    maintenant = time.monotonic()
    if not force and _controle["t"] is not None and maintenant - _controle["t"] < PERIODE_CONTROLE_S:
        return _controle["etat"]
    mesure_le = datetime.now(timezone.utc).isoformat()
    temoin = dossier() / f".temoin-ecriture-{os.getpid()}-{uuid.uuid4().hex[:8]}"
    try:
        temoin.parent.mkdir(parents=True, exist_ok=True)
        jeton = uuid.uuid4().hex
        temoin.write_text(jeton, encoding="utf-8")
        if temoin.read_text(encoding="utf-8") != jeton:
            raise OSError("relecture différente de l'écriture")
        temoin.unlink()
        etat = {"ok": True, "mesure_le": mesure_le}
    except OSError as exc:
        etat = {"ok": False, "raison": f"{type(exc).__name__}: {exc.strerror or exc}", "mesure_le": mesure_le}
    _controle.update(t=maintenant, etat=etat)
    return etat


def _ecrire(chemin: Path, lignes: list[dict]) -> None:
    tmp = chemin.with_suffix(".jsonl.tmp")
    tmp.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes), encoding="utf-8")
    os.replace(tmp, chemin)
