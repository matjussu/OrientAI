"""Mémoire de l'élève, côté cerveau (CONTRAT-memoire v1.4 ; version v2w) : le profil de départ d'un tour (4.1 à 4.4).

Reçoit la mémoire déjà lue et filtrée par `src/api/memoire.py` (blocs valides seulement, santé écartée à l'entrée) et
l'état de la conversation. Rend le profil de départ, la règle suivie (`memoire`, `reprise`, `etat`, rendue au site comme
`depart`), d'où vient chaque valeur, et les propositions encore en attente d'un oui.

Ce module ne dépend pas de `src/api` : le cerveau servi reste couvert par `src_v2_sha`.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import date

from src.v2.profil import Profil

# 4.3 : ce qui vieillit au 1er septembre de l'année scolaire en cours.
DATES = ("niveau_actuel", "statut", "voeux")
CHAMPS_DU_COMPTE = ("niveau_actuel", "statut", "voie_bac")

# 4.4, écrit d'après le texte du contrat. Les vecteurs M-P4 le comparent aux listes du site (test du lot M0).
_NIVEAU = {"Seconde": "seconde", "Première": "premiere", "Terminale": "terminale", "Licence 1": "bac+1", "Licence 2": "bac+2",
           "Licence 3": "bac+3", "Master 1": "bac+4", "Master 2": "bac+5"}
_STATUT = {**{c: "lyceen" for c in ("Seconde", "Première", "Terminale")},
           **{c: "etudiant" for c in ("BTS", "BUT", "Prépa", "Licence 1", "Licence 2", "Licence 3", "Master 1", "Master 2")}}
_VOIE = {"Générale": "generale", "Professionnelle": "professionnelle"}


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") or None
    return s if s in ("depart_toujours_reprise", "reponses_ignorees") else None


def debut_annee(jour: date) -> date:
    """Le 1er septembre de l'année scolaire de `jour` (mêmes repères que `prompt.note_date`)."""
    return date(jour.year if jour.month >= 9 else jour.year - 1, 9, 1)


def _jour(texte: str) -> date:
    return date.fromisoformat(texte[:10])


def depuis_compte(compte: dict) -> dict:
    """4.4 : ce que la classe et la voie disent du profil."""
    sortie = {}
    if n := _NIVEAU.get(compte.get("classe")):
        sortie["niveau_actuel"] = n
    if s := _STATUT.get(compte.get("classe")):
        sortie["statut"] = s
    if v := _VOIE.get(compte.get("voie")):
        sortie["voie_bac"] = v
    return sortie


def _depuis_memoire(memoire: dict, aujourd_hui: date) -> dict:
    """Règle 1 sans reprise : `profil` et `compte`, la valeur la plus récente champ par champ ; ce qui a vieilli est ignoré."""
    seuil = debut_annee(aujourd_hui)
    plat: dict = {}
    dates: dict = {}
    for champ, brut in (memoire.get("profil") or {}).items():
        if isinstance(brut, list):
            valeurs = [e["valeur"] for e in brut if not (champ in DATES and _jour(e["maj_le"]) < seuil)]
            if valeurs:
                plat[champ] = valeurs
        elif not (champ in DATES and _jour(brut["maj_le"]) < seuil):
            plat[champ], dates[champ] = brut["valeur"], _jour(brut["maj_le"])
    compte = memoire.get("compte")
    if compte:
        le = _jour(compte["classe_le"])
        for champ, valeur in depuis_compte(compte).items():
            if champ in DATES and le < seuil:
                continue
            if champ not in plat or le > dates[champ]:
                plat[champ] = valeur
    return plat


def _vieillir_reprise(profil: dict, le: str, aujourd_hui: date) -> dict:
    """4.3, pour la reprise : la date est `reprise.le`."""
    if _jour(le) >= debut_annee(aujourd_hui):
        return dict(profil)
    return {k: v for k, v in profil.items() if k not in DATES}


def appliquer(profil: Profil, proposition: dict) -> Profil:
    """Une proposition acceptée : `modif` pose la valeur (et `code_insee` pour une commune), `retrait` retire l'élément, ou le
    champ entier quand `valeur` est null."""
    d = profil.model_dump()
    champ, valeur = proposition["champ"], proposition.get("valeur")
    if proposition["type"] == "modif":
        if isinstance(d.get(champ), list) or champ in ("interets", "a_eviter", "voeux", "specialites", "zone_visee"):
            d[champ] = list(dict.fromkeys([*(d.get(champ) or []), valeur]))
        else:
            d[champ] = valeur
        if champ == "commune":
            d["code_insee"] = (proposition.get("lies") or {}).get("code_insee")
    elif valeur is None:
        d[champ] = None
        if champ == "commune":
            d["code_insee"] = None
    else:
        reste = [x for x in (d.get(champ) or []) if x != valeur]
        d[champ] = reste or None
    return Profil(**d)


@dataclass
class Depart:
    profil: Profil
    regle: str                                   # `memoire`, `reprise` ou `etat` (4.1 ; `depart` de l'envoi, 5.2)
    sources: dict = field(default_factory=dict)  # champ -> `memoire` | `reprise` (`avant_de`, 5.2)
    en_attente: list = field(default_factory=list)
    tour_propositions: str | None = None


def depart(memoire: dict, etat, aujourd_hui: date) -> Depart:
    """4.1, règles 1 à 4. `etat.dernier_tour` None : état perdu (premier tour, 2 h passées, redémarrage)."""
    reprise, reponses = memoire.get("reprise"), memoire.get("reponses")
    allumee = memoire.get("allumee") is True
    perdu = etat.dernier_tour is None
    sabote = _sabotage()
    if perdu and reprise:                                                  # règle 1 avec reprise
        plat = _vieillir_reprise(reprise["profil"], reprise["le"], aujourd_hui)
        d = Depart(Profil(**plat), "reprise", {k: "reprise" for k in plat}, list(reprise.get("propositions") or []),
                   reprise["tour_id"])
    elif perdu:                                                            # règle 1 sans reprise
        plat = _depuis_memoire(memoire, aujourd_hui) if allumee else {}
        d = Depart(Profil(**plat), "memoire", {k: "memoire" for k in plat})
    elif reprise and reprise["tour_id"] == etat.dernier_tour:              # règle 2
        plat = _vieillir_reprise(reprise["profil"], reprise["le"], aujourd_hui)
        plat["formations_citees"] = list(etat.profil.formations_citees)   # l'état les garde entières
        d = Depart(Profil(**plat), "reprise", {k: "reprise" for k in plat if k != "formations_citees"},
                   list(reprise.get("propositions") or []), reprise["tour_id"])
    else:                                                                  # règle 3
        d = Depart(etat.profil.model_copy(deep=True), "reprise" if sabote == "depart_toujours_reprise" else "etat",
                   dict(etat.sources), list(etat.propositions), etat.dernier_tour)
    # Règle 4 (D2) : les réponses aux boutons du dernier tour, quelle que soit la règle. Oui : la valeur entre au profil de
    # départ, sans changement dans l'envoi (le site l'a rangée). Non : rien. Dans les deux cas, plus en attente.
    if reponses and reponses["tour_id"] == d.tour_propositions and sabote != "reponses_ignorees":
        for r in reponses["items"]:
            p = next((p for p in d.en_attente if p["n"] == r["n"]), None)
            if p is None:
                continue
            d.en_attente.remove(p)
            if r["reponse"] == "oui":
                d.profil = appliquer(d.profil, p)
                d.sources.setdefault(p["champ"], "memoire")
    return d
