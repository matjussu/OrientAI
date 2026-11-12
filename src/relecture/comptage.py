"""Champs v2 de l'avis de fin de tour : le comptage, sans texte (contrat v2, section B et amendements F ; ordre
2026-11-12-1319). Rien ici n'écrit ni n'envoie : `src/api/avis.py` envoie, `src/api/v2.py` appelle.

Invariants garantis et testés (`tests/relecture/test_comptage_avis.py`) :
- un tour court-circuité, un mur ou une aide seule n'a ni outil, ni fiche, ni « rien trouvé » ;
- E3 : une crise court-circuitée et une aide seule portent `hors_sujet`, sans appel de modèle ;
- un nom d'outil hors du catalogue part en `inconnu`, jamais la chaîne du modèle ;
- `rien_trouve` (O4) : au moins une recherche, et aucune n'a rendu de résultat.
"""
from __future__ import annotations

from types import SimpleNamespace

from src.relecture.sante import detecter

# Outils du catalogue servi (v2s, `src/v2/outils.py` sur 758e27c7), comme les vecteurs du contrat.
OUTILS = ("chercher_formations", "chercher_masters", "trouver_formation", "lire_fiche", "comparer", "trouver_commune",
          "lister_valeurs", "mettre_a_jour_profil", "chercher_connaissance", "suites", "metiers")
RECHERCHES = ("chercher_formations", "chercher_masters", "trouver_formation", "chercher_connaissance", "suites", "metiers")
MAX_OUTILS = 40     # au-delà, le site lit les champs v2 comme illisibles (vecteur AV-R5)


def _n(entree: dict) -> int:
    """Nombre de résultats d'un appel noté dans la trace, par la règle du pipeline (`trouve`) ; une erreur vaut 0."""
    from src.v2.pipeline import trouve
    res = SimpleNamespace(erreur=entree.get("erreur"), meta=entree.get("meta") or {}, ids=entree.get("ids_rendus") or [])
    return trouve(entree.get("nom"), res) or 0


def fiches_lues(trace: dict) -> list[str]:
    """Identifiants des fiches effectivement lues dans ce tour (par le modèle ou d'office par le code), sans doublon."""
    vues: list[str] = []
    for o in (trace or {}).get("outils") or []:
        if o.get("nom") in ("lire_fiche", "comparer") and o.get("execute") and not o.get("erreur"):
            vues += [i for i in o.get("ids_rendus") or [] if i not in vues]
    return vues


def champs_v2(trace: dict, scope, question: str, fin: str, court_circuit: bool, sensible: bool) -> dict:
    """`scope` : ce que le routeur a rendu pour ce tour (`Routage`), ou None s'il n'a rien rendu."""
    trace = trace or {}
    sans_outil = court_circuit or fin in ("mur", "aide_seule")
    appels = [] if sans_outil else [o for o in trace.get("outils") or [] if not o.get("par_le_code")]
    if fin == "aide_seule" or (court_circuit and sensible):
        theme = "hors_sujet"                         # E3 : jamais de classement d'une crise
    elif scope is not None and getattr(scope, "via", None) in ("regex_identity", "regex_greeting"):
        theme = "claire"                              # identité et salutation, par regex, sans modèle
    else:
        theme = getattr(scope, "theme", None)         # None : le site lira les champs v2 comme illisibles (O2)
    recherches = [o for o in appels if o.get("nom") in RECHERCHES and o.get("execute")]
    return {"theme": theme,
            "sante_ecartee": detecter(question).ecarter or getattr(scope, "sante", None) is True,
            "outils": [o.get("nom") if o.get("nom") in OUTILS else "inconnu" for o in appels][:MAX_OUTILS],
            "fiches_lues": 0 if sans_outil else len(fiches_lues(trace)),
            "rien_trouve": bool(recherches) and all(_n(o) == 0 for o in recherches),
            "reformulation": not court_circuit and getattr(scope, "reformulation", None) is True}
