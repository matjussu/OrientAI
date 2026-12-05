"""Trace des appels d'outils d'un tour, pour la ligne de journal (B844, ordre 2026-12-03-0949).

Pourquoi : le journal d'un tour ne portait que des compteurs (`outils` : N). Mesure du lot 3 (rapport
`docs/verite/lot3-seances-01-12/RAPPORT.md`, section 7) : aucune des 9 contradictions des séances du 01/12 ne se
rejoue à l'identique, faute de savoir quels outils Claire a appelés, avec quels arguments, et ce qu'ils ont rendu.

Ce que la trace porte, par appel et dans l'ordre : le nom de l'outil, ses arguments filtrés (ci-dessous), les
identifiants rendus, une empreinte et la longueur de la sortie lue par le modèle, la durée, et si l'appel a échoué.
Plus, pour un tour avec mémoire, les identifiants de « Ma liste » reçus au début du tour.

Ce qu'elle ne porte jamais : le texte de l'élève, la sortie d'un outil, un message d'erreur (il peut recopier un
argument), une valeur du profil. Les arguments passent par une table fermée, champ par champ (`CLASSES`) ; un champ
qu'elle ne connaît pas est traité comme du texte libre (empreinte), et `tests/api/test_trace_outils.py` rougit dès
qu'un champ du catalogue n'y est pas classé. Les lieux des recherches (commune, département, région, `pres_de`) y sont
en clair, bornés, sous la même forme que le modèle les ait envoyés en objet ou en chaîne JSON (ordre 2026-12-03-1055).

Lu après la réponse, dans `_journal` (`src/api/v2.py`), qui l'écrit sur une ligne à part (`"trace": "outils"`, même
`request_id` que la ligne du tour) : la trace ne change rien à ce que l'élève reçoit ; elle vit dans
`src/api`, hors de `src/v2`, et ne touche donc pas `src_v2_sha` (`sha_src_v2` ne hache que `src/v2` à plat).
"""
from __future__ import annotations

import hashlib
import json
import re

# Classes de champs d'argument, par nom de champ (le même nom se traite pareil d'un outil à l'autre). Relevé le 03/12
# sur le catalogue servi en v2x (`catalogue(...)` avec mémoire, liste, licence pro, L4 ; schémas `PresDe` et `Tri`
# compris) : 12 outils, 42 noms de champs hors `mettre_a_jour_profil`, tous classés ici (`test_t2a`).
#  - `garde` : vocabulaire fermé (énumérations, identifiants, nombres, booléens, termes du catalogue). Valeur gardée ;
#    une chaîne au-delà de `TERME_MAX` caractères passe en empreinte.
#  - `lieu` : le lieu d'une recherche (commune, département, région ; dans `pres_de` aussi). Gardé en clair : décision
#    de Matteo (16445 puis 16450, ordre 2026-12-03-1055), la ville sert à rejouer une recherche et dit peu de l'élève.
#    Avant, seul le nombre de valeurs était gardé, sauf dans `pres_de`, recopié tel quel quand il arrivait en chaîne
#    JSON (contrôle réel du 03/12, `ref/controle-trace-2026-12-03/journal_controle.txt`) : la ville passait par
#    accident dans un cas sur deux. Une empreinte n'aurait rien protégé : elle se retrouve en hachant les 35 000
#    communes. Bornes : `LIEU_MAX` caractères (au-delà, empreinte), `LIEUX_MAX` valeurs par liste. Le lieu du profil
#    n'est pas concerné : `mettre_a_jour_profil` ne garde que des noms de champs (`PROFIL`).
#  - `libre` : texte que le modèle peut recopier du message de l'élève. Empreinte et longueur.
CLASSES = {
    # énumérations et vocabulaire fermé
    "domaines": "garde", "session": "garde", "statut": "garde", "types": "garde", "theme": "garde", "famille": "garde",
    "action": "garde", "champ": "garde", "sens": "garde", "tri": "garde",
    # identifiants
    "id": "garde", "ids": "garde",
    # nombres et booléens
    "apprentissage": "garde", "alternance": "garde", "detail": "garde", "limite": "garde", "profil_sante": "garde",
    "part_bac_pro_min": "garde", "part_bac_techno_min": "garde", "places_min": "garde", "capacite_min": "garde",
    "taux_acces_max": "garde", "taux_acces_min": "garde", "rayon_km": "garde",
    # termes du catalogue, écrits par le modèle
    "filieres": "garde", "intitule_contient": "garde", "mention_contient": "garde", "secteurs": "garde",
    "mention": "garde", "metier": "garde", "concours": "garde", "champs": "garde",
    # lieux
    "communes": "lieu", "commune": "lieu", "departements": "lieu", "departement": "lieu", "regions": "lieu",
    "regions_academiques": "lieu", "nom": "lieu", "pres_de": "garde",
    # texte libre
    "texte": "libre", "question": "libre",
}
# Outils dont tous les arguments disent quelque chose de l'élève : seuls les noms des champs sont gardés.
PROFIL = {"mettre_a_jour_profil"}
TERME_MAX = 80
# 80 : la borne du schéma pour un nom de commune (`PresDe.commune`, `TrouverCommune.nom`, `src/v2/outils.py`) ; 20 : celle
# des listes de communes et de départements (`max_length=20`).
LIEU_MAX = 80
LIEUX_MAX = 20
# Champs objet ou liste du catalogue servi, hors profil (relevé du 03/12, garde `test_t2c`). Le modèle peut les envoyer
# en chaîne JSON ; le code des outils les décode alors (`_objets_decodes`, `src/v2/outils.py`), la trace aussi, pour
# rendre la même forme. Mesure du 03/12 sur les traces archivées de `results/` (7 784 appels distincts) : `pres_de` en
# chaîne 1 156 fois sur 1 162, `tri` 220 sur 222, `communes` 2 sur 295, les autres listes jamais.
NON_CHAINE = {"champs", "communes", "departements", "domaines", "filieres", "ids", "pres_de", "regions",
              "regions_academiques", "secteurs", "tri", "types"}
# Bornes. Identifiants par appel : 50, la `limite` la plus haute que le schéma permet aux recherches (`le=50`,
# `src/v2/outils.py`) ; mesure du 03/12 (`docs/verite/trace-outils/MESURE.md`) : 33 au plus sur le tour large rejoué.
# Appels par tour : 30 ; le pipeline en exécute au plus 6 recherches, 4 gratuits et 1 lecture d'office
# (`PLAFOND_OUTILS`, `GRATUITS_MAX`, `src/v2/pipeline.py`), les appels refusés au plafond ne sont pas bornés par lui.
IDS_MAX = 50
APPELS_MAX = 30
ERREURS_CODES = {"plafond"}
ID = re.compile(r"^[a-z][a-z0-9_]*:[A-Za-z0-9_.:-]+$")


def empreinte(texte: str) -> str:
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()[:12]


def _libre(v) -> dict:
    s = v if isinstance(v, str) else repr(v)
    return {"empreinte": empreinte(s), "car": len(s)}


def _lieu(v):
    if isinstance(v, list):
        return [_lieu(x) for x in v[:LIEUX_MAX]] + ([{"tronque": len(v) - LIEUX_MAX}] if len(v) > LIEUX_MAX else [])
    if isinstance(v, str):
        return v if len(v) <= LIEU_MAX else _libre(v)
    if v is None or isinstance(v, (bool, int, float)):
        return v
    return _libre(v)


def _valeur(champ: str, v):
    if isinstance(v, str) and champ in NON_CHAINE and v.strip()[:1] in ("{", "["):
        # Objet ou liste envoyé en chaîne JSON : décodé comme le fait le code des outils, puis filtré pareil. Une chaîne
        # qui ne se décode pas n'a pas de champs à classer : empreinte.
        try:
            v = json.loads(v)
        except ValueError:
            return _libre(v)
    classe = CLASSES.get(champ, "libre")
    if classe == "lieu":
        return _lieu(v)
    if classe == "libre":
        return None if v is None else _libre(v)
    if isinstance(v, dict):
        return {k: _valeur(k, x) for k, x in v.items()}
    if isinstance(v, list):
        return [_valeur(champ, x) for x in v]
    if isinstance(v, str):
        if champ in ("id", "ids") and not ID.match(v):
            return _libre(v)
        return v if len(v) <= TERME_MAX else _libre(v)
    return v


def arguments(nom: str, args) -> dict | list | None:
    """Arguments d'un appel, filtrés champ par champ. Des arguments illisibles (chaîne que le modèle a mal formée)
    deviennent une empreinte."""
    if isinstance(args, str):
        return {"illisible": _libre(args)} if args.strip() else {}
    if not isinstance(args, dict):
        return None if args is None else {"illisible": _libre(args)}
    if nom in PROFIL:
        return {"champs": sorted(k for k, v in args.items() if v not in (None, "", [], {}))}
    return {k: _valeur(k, v) for k, v in args.items()}


def appel(o: dict) -> dict:
    texte = o.get("texte")
    ids = list(o.get("ids_rendus") or [])
    e = o.get("erreur")
    sortie = {"nom": o.get("nom"), "args": arguments(o.get("nom") or "", o.get("arguments")),
              "ids": ids[:IDS_MAX], "n_ids": len(ids),
              "sortie": empreinte(texte) if isinstance(texte, str) else None,
              "car": len(texte) if isinstance(texte, str) else None,
              "s": o.get("secondes"), "erreur": (e if e in ERREURS_CODES else bool(e))}
    if not o.get("execute", True):
        sortie["execute"] = False
    if o.get("par_le_code"):
        sortie["par_le_code"] = True
    return sortie


def appels_outils(trace: dict | None) -> list[dict] | None:
    """Une entrée par appel d'outil du tour, dans l'ordre de `trace["outils"]` (`src/v2/pipeline.py`) ; None quand le
    tour n'a pas de trace (tour coupé avant la fin du pipeline : sa fin dans le fil écrit une seconde ligne, avec elle)."""
    if not trace or "outils" not in trace:
        return None
    outils = list(trace.get("outils") or [])
    out = [appel(o) for o in outils[:APPELS_MAX]]
    if len(outils) > APPELS_MAX:
        out.append({"tronque": len(outils) - APPELS_MAX})
    return out


def liste_depart(tour_memoire) -> list[str] | None:
    """Identifiants de « Ma liste » reçus au début du tour (`TourMemoire.liste`, que `ma_liste` ne modifie pas : les
    mouvements vont dans `liste_ajouts` et `liste_retraits`). None : tour sans mémoire, ou pas encore connu."""
    if tour_memoire is None:
        return None
    return [i for i in (getattr(tour_memoire, "liste", None) or []) if isinstance(i, str)]
