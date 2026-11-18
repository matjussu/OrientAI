"""Champs de la refonte Clairière dans la trame `done` (contrats C1 à C4 du site, docs/clairiere/README.md).

AJOUTS SEULEMENT : aucun champ existant n'est modifié ni retiré, le texte de la trame `token` reste celui d'avant à
l'octet. Les champs ajoutés doublent ce texte sous une forme structurée, pour le site Clairière ; le site de prod
(fb1ca08) les ignore (schéma `done` sans `.strict()`, témoin dans docs/clairiere/README.md).

- C1 `crise` : présent seulement quand le routage du tour est `urgent` (absent pour le hors sujet, la salutation,
  l'identité, qui passent aussi par `court_circuit`).
- C2 `aide` : pour un encart complet, titre, introduction, numéros et ligne « autour de soi » en plus des clés
  existantes (`niveau`, `type`, `position`, `texte`).
- C3 `tour_id` : le `request_id` du tour, pour joindre un signalement à son tour.
- C4 `verification` : fiches lues, pages officielles, recherches sans résultat, en plus des comptes existants.

Textes affichés : ceux de l'atelier Clairière, fixés par les vecteurs partagés docs/clairiere/vecteurs/*.json (copie à
l'octet de ceux du site, empreintes épinglées dans tests/api/test_clairiere.py). Les constantes ci-dessous ont été
produites depuis ces vecteurs par script ; le test les compare aux vecteurs et échoue si l'une diffère.
"""
from __future__ import annotations

import re
import sqlite3
from typing import Any

from src.api import forme

CRISE = {'intro': 'Je perçois dans ton message une **détresse importante**. Avant tout, ta sécurité et ton bien-être passent '
          "avant les questions d'orientation.",
 'titre': "Numéros d'écoute gratuits et anonymes",
 'numeros': [{'libelle': 'Urgence vitale immédiate', 'numero': '15', 'detail': 'SAMU', 'tel': 'tel:15'},
             {'libelle': 'Prévention du suicide',
              'numero': '3114',
              'detail': '24h/24, gratuit, confidentiel, professionnels formés',
              'tel': 'tel:3114'},
             {'libelle': 'Violences faites aux femmes',
              'numero': '3919',
              'detail': '24h/24, gratuit, anonyme',
              'tel': 'tel:3919'},
             {'libelle': 'Enfance en danger, maltraitance', 'numero': '119', 'detail': '24h/24', 'tel': 'tel:119'},
             {'libelle': 'Harcèlement scolaire et cyberharcèlement',
              'numero': '3018',
              'detail': '7j/7, 9h-23h',
              'tel': 'tel:3018'},
             {'libelle': 'SOS Amitié, écoute généraliste',
              'numero': '09 72 39 40 50',
              'detail': 'anxiété, isolement, 24h/24',
              'tel': 'tel:0972394050'}],
 'fin': 'Tu peux aussi en parler à une personne de confiance autour de toi\xa0: Psy-EN du lycée, infirmier·ère '
        'scolaire, médecin traitant, parent, ami·e.',
 'mention': "Je suis un outil d'orientation, pas un professionnel de santé mentale. Mais ces personnes et numéros "
            "sauront t'écouter et t'aider."}

AIDE_STRUCTUREE = {'titre': "Besoin d'en parler ?",
 'intro': 'Des personnes formées écoutent, gratuitement.',
 'numeros': [{'libelle': 'SOS Amitié',
              'numero': '09 72 39 40 50',
              'detail': 'écoute généraliste, 24h/24',
              'tel': 'tel:0972394050'},
             {'libelle': 'Prévention du suicide',
              'numero': '3114',
              'detail': 'numéro national, 24h/24, confidentiel',
              'tel': 'tel:3114'}],
 'autour': "Autour de soi\xa0: le Psy-EN ou l'infirmier·ère du lycée, un médecin, une personne de confiance."}


# Libellé au singulier d'un type de formation, pour « BUT informatique en apprentissage » (C4). Un type sans libellé
# donne un libellé nul plutôt qu'un code brut ; le test exige une entrée pour chaque type filtrable.
TYPES_SINGULIER = {"pass": "PASS", "las": "LAS", "licence": "licence", "but": "BUT", "bts": "BTS",
                   "cpge": "prépa (CPGE)", "cupge": "prépa universitaire", "ifsi": "IFSI",
                   "diplome_sante": "diplôme paramédical", "ecole_ingenieur": "école d'ingénieurs",
                   "titre_pro": "formation professionnelle", "cs": "certificat de spécialisation",   # M6d
                   "dcg": "DCG"}           # lot 1 éco-gestion : type calculé du diplôme de comptabilité et de gestion
RECHERCHES = ("chercher_formations", "chercher_masters", "trouver_formation")
# Filtres que le libellé sait dire ; tout autre filtre posé rend le libellé nul (le site montre alors la phrase de
# l'étape), plutôt qu'un libellé qui tairait une partie de la recherche.
DICIBLES = {"chercher_formations": {"types", "filieres", "intitule_contient", "apprentissage", "pres_de", "communes",
                                    "departements", "limite", "tri"},
            "chercher_masters": {"mention_contient", "alternance", "departements", "limite", "tri"}}
NOTE_VIDE = "Aucune formation dans nos données."
NOTE_VIDE_APPRENTISSAGE = "Aucune formation dans nos données, qui ne recensent l'apprentissage qu'en partie."
NBSP = "\u00a0"
PLATEFORMES = {"psup": "Parcoursup", "psup_app": "Parcoursup", "mm": "MonMaster"}
SOURCES_SESSION = re.compile(r"^(parcoursup|parcoursup_apprentissage|monmaster)_\d{4}$")


# ───────────────────────────── C1, C2, C3 ─────────────────────────────

def crise(trace: dict) -> dict | None:
    return {**CRISE, "numeros": [dict(n) for n in CRISE["numeros"]]} \
        if (trace.get("filtre") or {}).get("label") == "urgent" else None


def aide(champ: dict | None) -> dict | None:
    """Le champ `aide` existant, enrichi pour un encart complet ; inchangé sinon (doux, absent)."""
    if not champ or champ.get("type") != "complet":
        return champ
    return {**champ, **{k: (v if k != "numeros" else [dict(n) for n in v]) for k, v in AIDE_STRUCTUREE.items()}}


# ───────────────────────────── C4 ─────────────────────────────

def _nombre(x: Any) -> str:
    f = float(x)
    return str(int(f)) if f.is_integer() else str(f).replace(".", ",")


def libelle_recherche(nom: str, args: Any) -> str | None:
    """Groupe nominal des filtres d'une recherche (contrat C4), ou None si un filtre posé n'est pas dicible."""
    if not isinstance(args, dict) or nom not in DICIBLES:
        return None
    poses = {k for k, v in args.items() if v not in (None, [], "", False)}
    if poses - DICIBLES[nom]:
        return None
    if nom == "chercher_formations":
        types = [TYPES_SINGULIER.get(str(t)) for t in args.get("types") or []]
        if None in types:
            return None
        quoi = " ".join(filter(None, [" ou ".join(types), " ou ".join(str(f).lower() for f in args.get("filieres") or []),
                                      args.get("intitule_contient")]))
        quoi = quoi or "formation"
        if args.get("apprentissage"):
            quoi += " en apprentissage"
    else:
        quoi = " ".join(filter(None, ["master", args.get("mention_contient")]))
        if args.get("alternance"):
            quoi += " en alternance"
    p = args.get("pres_de")
    if isinstance(p, dict) and p.get("commune") and p.get("rayon_km") is not None:
        quoi += f", à moins de {_nombre(p['rayon_km'])}{NBSP}km de {p['commune']}"
    elif args.get("communes"):
        quoi += ", à " + ", ".join(map(str, args["communes"]))
    elif args.get("departements"):
        d = list(map(str, args["departements"]))
        quoi += (", dans le département " if len(d) == 1 else ", dans les départements ") + ", ".join(d)
    return quoi[:1].upper() + quoi[1:]


def note_recherche(args: Any) -> str:
    a = args if isinstance(args, dict) else {}
    return NOTE_VIDE_APPRENTISSAGE if a.get("apprentissage") or a.get("alternance") else NOTE_VIDE


def recherches_vides(trace: dict) -> list[dict]:
    """Recherches exécutées sans erreur qui ont rendu 0, dans l'ordre du tour. Les appels exécutés par le modèle et
    les étapes sont ajoutés dans la même boucle et le même ordre (src/v2/pipeline.py, `_cerveau`) ; les appels refusés
    au plafond (`execute` faux) et la lecture d'office (`par_le_code`) n'ont pas d'étape."""
    appels = [o for o in trace.get("outils") or [] if o.get("execute") and not o.get("par_le_code")]
    etapes = trace.get("etapes_detail") or []
    out = []
    for o, e in zip(appels, etapes):
        if o.get("nom") not in RECHERCHES or o.get("erreur") or e.get("outil") != o.get("nom"):
            continue
        nb = (o.get("meta") or {}).get("nb_resultats", e.get("trouve"))
        if nb != 0:
            continue
        args = o.get("arguments") if isinstance(o.get("arguments"), dict) else {}
        out.append({"outil": o["nom"], "filtres": args, "libelle": libelle_recherche(o["nom"], args),
                    "note": note_recherche(args)})
    return out


def _session(con: sqlite3.Connection, f: dict) -> str:
    plateforme = PLATEFORMES.get(f.get("espace"), "Parcoursup")
    try:
        lignes = con.execute("SELECT DISTINCT session, source_id FROM valeur WHERE id = ?", (f["id"],)).fetchall()
    except sqlite3.Error:
        lignes = []        # base sans table `valeur` (doublure) : la plateforme seule
    annees = [r[0] for r in lignes if r[1] and SOURCES_SESSION.match(r[1]) and str(r[0]).isdigit()]
    return f"{plateforme} {max(annees)}" if annees else plateforme


def fiches_lues(trace: dict, con: sqlite3.Connection) -> list[dict]:
    """Les fiches que compte `verification.fiches` (porteuses d'un chiffre adossé, plus les désignées), une par id :
    désignées d'abord dans leur ordre, puis porteuses dans leur ordre d'apparition."""
    adosses = (trace.get("verification_finale") or {}).get("adosses") or []
    porteuses = [p["id"] for c in adosses for p in c.get("porteurs") or [] if p.get("cle") != "procedure"
                 and ":" in str(p.get("id"))]
    ids = list(dict.fromkeys([*(trace.get("designees") or []), *porteuses]))
    out = []
    for i in ids:
        f = forme.fiche(con, i)
        if f:
            out.append({"id": i, "etablissement": f.get("etablissement"), "formation": forme.nom_affiche(f),
                        "commune": f.get("commune"), "session": _session(con, f)})
    return out


def pages(trace: dict, corpus_sources: dict | None) -> list[dict]:
    src = corpus_sources if isinstance(corpus_sources, dict) else {}
    out = []
    for p in trace.get("sources_procedures") or []:
        s = src.get(p.get("source_id")) or {}
        url = p.get("url") or s.get("url")
        out.append({"provenance": s.get("organisme") or "page officielle", "titre": s.get("titre_page"),
                    "lien": url if isinstance(url, str) and url.startswith("http") else None})
    return out


def verification(base: dict, trace: dict, con: sqlite3.Connection | None, corpus_sources: dict | None) -> dict:
    """`verification` existante, plus les trois listes. Sans base (doublure de test), les listes sont absentes : le
    site retombe sur les comptes (repli C4-R1)."""
    if con is None:
        return base
    return {**base, "fiches_lues": fiches_lues(trace, con), "pages": pages(trace, corpus_sources),
            "recherches_vides": recherches_vides(trace)}


def champs(trace: dict, aide_existante: dict | None, verification_existante: dict, request_id: str,
           con: sqlite3.Connection | None, corpus_sources: dict | None) -> dict:
    """Les champs de `done` après ajout (C1 à C4), à fusionner dans la trame construite par la route."""
    out: dict = {"tour_id": request_id,
                 "verification": verification(verification_existante, trace, con, corpus_sources)}
    c = crise(trace)
    if c:
        out["crise"] = c
    out["aide"] = aide(aide_existante)
    return out
