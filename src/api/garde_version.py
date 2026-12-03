"""Garde-fou de version au démarrage local : un moteur lancé hors Railway dit tout seul s'il n'est pas la prod.

Origine (ordre 2026-11-28-2047) : le 27/11, un agent extérieur a lancé le moteur depuis `~/projets/OrientIA`, resté sur
une branche du 04/10 avec la base d'octobre ; son test de 56 questions a tourné en v2g alors que la prod servait la v2w,
sans un avertissement, et ses conclusions ont été jetées. Décision de Matteo du 28/11 (16059) : « moteur = prod,
worktrees = travail en cours ».

Au démarrage (`lifespan` de `src/api/server.py`, donc aussi par `scripts/run_api.sh`), une ligne donne version, commit,
branche et base servie, puis compare au `/health` public de la prod :
- les cinq empreintes du cerveau (`EMPREINTES`) ;
- les trois réglages propres à la prod (`REGLAGES`), écarts lus le 28/11 dans les deux `/health` par Jarvis : secours
  (null en local, scaleway en prod), vérificateur (actif contre observation), limite du tour (120 contre 210 s).
Branche autre que `main`, empreinte différente : avertissement net (niveau WARNING). Prod injoignable : on le dit, on
ne bloque pas. Rien ne bloque jamais le démarrage.

Aucun effet en prod : Railway injecte `RAILWAY_PROJECT_ID` dans le service (relevé des noms de variables du service
Clairiere-API, environnement production, le 28/11 : 15 variables `RAILWAY_*`, dont celle-ci), et la garde ne fait rien
quand elle est posée. L'image n'embarque pas `.git` (`.dockerignore`) : la lecture du commit y échouerait de toute façon.
`ORIENTIA_GARDE_VERSION=off` l'éteint (posée par `tests/conftest.py` : la suite reste hors ligne).
"""
from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path
from typing import Callable

URL_PROD = "https://orientia-api-production.up.railway.app/health"
EMPREINTES = ("version", "prompt_fichier_sha", "src_v2_sha", "base_sha_fichier", "corpus_sha")
RACINE = Path(__file__).resolve().parents[2]
# Ce que des empreintes égales ne prouvent pas (lu le 28/11 dans `sha_src_v2`, `src/api/v2.py` : `.py` et `.json` de
# `src/v2` à plat). Un changement dans `src/api`, `src/base_c` ou `src/eval` laisse les empreintes égales ; ce lot-ci en
# est un. Le commit servi ne se lit pas dans `/health` (B734) : seule la branche le borne ici.
PORTEE = "elles couvrent src/v2 à plat, consigne, base et corpus, pas src/api ni src/base_c : même code non prouvé"


def _secours(s: dict) -> str | None:
    sec = (s.get("cerveau") or {}).get("secours")
    return sec.get("fournisseur") if isinstance(sec, dict) else sec


# Nom affiché, lecture dans le bloc `v2` de /health, variable qui le règle (noms relus sur Railway le 28/11).
REGLAGES: tuple[tuple[str, Callable[[dict], object], str], ...] = (
    ("secours du cerveau", _secours, "ORIENTIA_CERVEAU_SECOURS"),
    ("vérificateur", lambda s: (s.get("verificateur") or {}).get("mode"), "ORIENTIA_VERIFICATEUR"),
    ("limite du tour (s)", lambda s: (s.get("limite_tour") or {}).get("echeance_s"), "ORIENTIA_ECHEANCE_S"),
    # Lot 2 (ordre 2026-12-03-0027) : clé absente des deux côtés tant que l'interrupteur est éteint, aucun écart.
    ("relance du cerveau", lambda s: (s.get("cerveau") or {}).get("relance"), "ORIENTIA_CERVEAU_RELANCE"),
)


def active() -> bool:
    return not os.environ.get("RAILWAY_PROJECT_ID") and os.environ.get("ORIENTIA_GARDE_VERSION") != "off"


def lire_git(racine: Path = RACINE) -> dict:
    def git(*args: str) -> str | None:
        try:
            r = subprocess.run(["git", "-C", str(racine), *args], capture_output=True, text=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return r.stdout.strip() if r.returncode == 0 else None
    return {"commit": (git("rev-parse", "--short=8", "HEAD") or "inconnu"),
            "branche": git("symbolic-ref", "--short", "-q", "HEAD") or "détachée"}


def lire_prod(url: str = URL_PROD, delai_s: float = 5.0) -> tuple[dict | None, str | None]:
    """Le bloc `v2` du /health de prod, ou (None, raison)."""
    try:
        with urllib.request.urlopen(url, timeout=delai_s) as r:
            return json.load(r)["v2"], None
    except Exception as exc:  # noqa: BLE001 (injoignable, refus, forme inattendue : on le dit, on ne bloque pas)
        return None, f"{type(exc).__name__}: {exc}"[:200]


def bilan(local: dict, git: dict, base: Path, prod: dict | None, erreur_prod: str | None) -> list[tuple[str, str]]:
    """Les lignes à journaliser, (niveau, texte). Pure : testée sans réseau ni dépôt."""
    lignes = [("info", f"moteur local : version {local.get('version')}, commit {git['commit']}, branche {git['branche']}, "
                       f"base {base} (sha {local.get('base_sha_fichier')})")]
    if git["branche"] != "main":
        lignes.append(("alerte", f"ATTENTION : branche {git['branche']}, pas main : ce moteur n'est pas le reflet de la prod"))
    if prod is None:
        lignes.append(("alerte", f"prod injoignable ({erreur_prod}) : empreintes non comparées"))
    else:
        ecarts = [f"{k} local {local.get(k)} / prod {prod.get(k)}" for k in EMPREINTES if local.get(k) != prod.get(k)]
        if ecarts:
            lignes.append(("alerte", "ATTENTION : ce moteur n'est pas la prod : " + " ; ".join(ecarts)))
        else:
            lignes.append(("info", "empreintes identiques à la prod (" + ", ".join(EMPREINTES) + ") ; " + PORTEE))
    for nom, lire, variable in REGLAGES:
        v_local = lire(local)
        if prod is None:
            lignes.append(("info", f"réglage {nom} : local {v_local} ({variable})"))
        elif v_local != lire(prod):
            lignes.append(("alerte", f"réglage {nom} : local {v_local} / prod {lire(prod)} ({variable} ; "
                                     "scripts/run_api.sh --comme-prod pour les réglages de la prod)"))
    return lignes


def annoncer(lire_local: Callable[[], tuple[dict, Path]], journal,
             lire: Callable[[], tuple[dict | None, str | None]] | None = None) -> list:
    """Appelée au démarrage du serveur. Ne lève jamais.

    `lire_local` rend (bloc `v2` local, base servie) : un appelable et non des valeurs, pour qu'inactive (en prod) la garde
    n'évalue RIEN, et qu'active une exception de `sante()` reste dans la partie qui ne lève pas (relecture de Jarvis du
    28/11, PR #361 : des arguments évalués avant l'appel l'étaient aussi en prod, hors de tout `try`)."""
    if not active():
        return []
    try:
        local, base = lire_local()
        prod, erreur = (lire or lire_prod)()
        lignes = bilan(local, lire_git(), base, prod, erreur)
    except Exception as exc:  # noqa: BLE001
        lignes = [("alerte", f"garde de version en échec : {exc}"[:300])]
    for niveau, texte in lignes:
        (journal.warning if niveau == "alerte" else journal.info)("garde de version : %s", texte)
    return lignes
