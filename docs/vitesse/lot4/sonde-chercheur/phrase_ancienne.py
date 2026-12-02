"""Générateur de phrases d'attente d'AVANT B810, recopié tel quel pour la sonde du chercheur (ordre 2026-12-02-2258).

Source : `src/v2/pipeline.py` (`phrase_etape`, `_phrase`, `_court` et leurs tables) et `src/v2/outils.py`
(`TYPES_PHRASE`) au commit `42b760ae^`, celui qui a produit les phrases relevées par le pont le 01/12 (B810 a remplacé ce
générateur le 02/12, après la séance). Seul changement : `lire_fiche` avec un `id` seul ne lit pas l'index des fiches
(argument `outils` toujours None) et rend « je lis une fiche ». Fonction déterministe de l'outil et de ses arguments.
"""
from __future__ import annotations

import re

TYPES_PHRASE = {"pass": "PASS", "las": "LAS", "licence": "licences", "but": "BUT", "bts": "BTS",
                "cpge": "prépas (CPGE)", "cupge": "prépas universitaires", "ifsi": "IFSI",
                "diplome_sante": "diplômes paramédicaux", "ecole_ingenieur": "écoles d'ingénieurs",
                "titre_pro": "formations professionnelles (titres et certifications)", "cs": "certificats de spécialisation",
                "dcg": "DCG",
                "efts": "diplômes du travail social", "deust": "DEUST", "dn_made": "DN MADE",
                "dna": "diplômes nationaux d'art (DNA)", "ecole_art": "écoles supérieures d'art", "bpjeps": "BPJEPS",
                "dejeps": "DEJEPS", "iep": "IEP (Sciences Po)", "fcil": "FCIL", "dsp": "DSP",
                "licence_pro": "licences professionnelles"}

CHAMPS_PHRASE = {"type": "les types de formation", "filiere": "les filières", "region": "les régions",
                 "departement": "les départements", "region_academique": "les régions académiques",
                 "secteur_master": "les secteurs de master"}
THEMES_PHRASE = {"T1": "Parcoursup", "T2": "MonMaster", "T3": "l'admission", "T4": "les études de santé",
                 "T5": "les diplômes et concours", "T6": "la réorientation", "T7": "les bourses et aides",
                 "T8": "la césure", "T9": "le handicap, l'apprentissage et la mobilité"}
QUESTION_MAX = 60
PHRASE_ERREUR = "recherche refusée, je la reformule"
# v2g : libellés affichés des 12 domaines, ceux de la vue rangement_lu (base a49826ee3c9f, extraits par script le 04/10).
DOMAINES_PHRASE = {"arts": "arts, design et image", "droit": "droit", "eco_gestion": "économie et gestion",
                   "info": "informatique", "ingenieur": "sciences de l'ingénieur",
                   "lettres_com": "lettres, langues et communication", "maths": "maths",
                   "physique_chimie": "physique-chimie", "sante": "santé", "sciences_humaines": "sciences humaines",
                   "sport": "sport", "vie": "sciences de la vie"}



def _court(texte: str, n: int = QUESTION_MAX) -> str:
    texte = " ".join(str(texte or "").split())
    if len(texte) <= n:
        return texte
    coupe = texte[:n].rsplit(" ", 1)[0] or texte[:n]
    return coupe + "…"


def phrase_etape(nom: str, args: dict, outils=None, precedente: str | None = None) -> str:
    """Phrase affichée pendant l'attente (choix Q2), construite par le code, jamais par le modèle. Une phrase égale à
    la précédente du tour devient « je … encore » (18 répétitions sur 301 étapes v2e5, contrat 4.2)."""
    phrase = _phrase(nom, args, outils)
    if precedente is not None and phrase == re.sub(r"^je (\S+) encore ", r"je \1 ", precedente):
        phrase = re.sub(r"^je (\S+) ", r"je \1 encore ", phrase, count=1)
    return phrase


def _phrase(nom: str, args: dict, outils) -> str:
    a = args if isinstance(args, dict) else {}
    lieu = ""
    if isinstance(a.get("pres_de"), dict):
        lieu = f" près de {a['pres_de'].get('commune')} ({a['pres_de'].get('rayon_km')} km)"
    elif a.get("communes"):
        lieu = " à " + ", ".join(map(str, a["communes"]))
    elif a.get("departements"):
        lieu = " dans le département " + ", ".join(map(str, a["departements"]))
    if nom == "chercher_formations":
        types = [TYPES_PHRASE.get(str(x), str(x)) for x in a.get("types") or []]
        quoi = " ".join(filter(None, [", ".join(types), " ".join(map(str, a.get("filieres") or [])),
                                      a.get("intitule_contient")]))
        if a.get("domaines"):   # v2g seulement
            quoi = " ".join(filter(None, [quoi, "en " + ", ".join(DOMAINES_PHRASE.get(str(d), str(d))
                                                                   for d in a["domaines"])]))
        return " ".join(f"je cherche les formations {quoi}{lieu}".split())
    if nom == "chercher_masters":
        dom = ("en " + ", ".join(DOMAINES_PHRASE.get(str(d), str(d)) for d in a["domaines"])) if a.get("domaines") else ""
        return " ".join(f"je cherche les masters {a.get('mention_contient') or ''} {dom}{lieu}".split())
    if nom == "suites":
        return (f"je cherche les suites officielles de la licence {_court(str(a['mention']))}" if a.get("mention")
                else "je cherche les suites officielles de cette licence")
    if nom == "metiers":   # v2h
        if a.get("metier"):
            return f"je cherche le chemin vers le métier {_court(str(a['metier']))}"
        return (f"je cherche les métiers du {_court(str(a['mention']))}" if a.get("mention")
                else "je cherche les métiers de cette formation")
    if nom == "trouver_formation":
        return f"je retrouve « {_court(a.get('texte', ''))} »"
    if nom == "lire_fiche":
        if a.get("ids"):
            return f"je lis {len(a['ids'])} fiches"
        f = next((x for x in (outils.index if outils else []) if x["id"] == str(a.get("id", "")).strip("[] ")), None)
        return f"je lis la fiche {f['intitule']}, {f['etablissement']}" if f else "je lis une fiche"
    if nom == "comparer":
        return f"je compare {len(a.get('ids') or [])} formations"
    if nom == "trouver_commune":
        return f"je cherche la commune {_court(a.get('nom', ''))}"
    if nom == "lister_valeurs":
        return f"je regarde {CHAMPS_PHRASE.get(a.get('champ'), 'les valeurs possibles')}"
    if nom == "mettre_a_jour_profil":
        return "je note ce que tu m'as dit"
    if nom == "chercher_connaissance":
        sujet = THEMES_PHRASE.get(a.get("theme")) or f"« {_court(a.get('question', ''))} »"
        return f"je cherche dans les procédures officielles : {sujet}"
    return f"j'utilise {nom}"


