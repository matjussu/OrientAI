"""Forme des réponses, côté route (docs/forme/CONTRAT-forme-lotB.md v1.0, sections 2 et 3).

À partir de la trace d'un tour (désignations lues par `src/v2/designation.py`, valeurs rendues par les outils) et de
la base C, construit :
- la trame `formations` : blocs par plateforme, forme choisie par le code (R0 à R7), chiffres sourcés, liens ;
- `done.verification` : étapes lisibles, chiffres vérifiés, fiches, pages de procédure, ouverture d'office ;
- la trame `sources` corrigée : une entrée par formation, chaque source nommée.

Rien n'est inventé : un chiffre est une valeur rendue par un outil pour cette formation, un lien vient de la base
(`lien_officiel`, ou l'URL MonMaster construite de `uai` et `identifiant_source`), une source est nommée par la table
`source` ou par le corpus de procédures. Fonctions pures sur (trace, connexion) : les mesures du re-banc les rejouent
hors ligne.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_PROD, jamais posés en prod :
- `chiffre_bloc_invente` : chaque chiffre d'un bloc est décalé de 1 (G3) ;
- `lien_invente` : chaque lien est fabriqué depuis l'identifiant (G4) ;
- `sources_brutes` : la trame `sources` de la v1.0, une entrée par couple (formation, source), sans nom (G6) ;
- `forme_ignoree` : toujours une liste (G10).
"""
from __future__ import annotations

import logging
import os
import re
import sqlite3

from src.api import domaines

SABOTAGES = ("chiffre_bloc_invente", "lien_invente", "sources_brutes", "forme_ignoree", "univ_en_parcoursup",
             "ecole_en_universite", "annee_ecole_envoyee")
logger = logging.getLogger("orientia.api.forme")
URL_MM = "https://monmaster.gouv.fr/formation/{uai}/{ifc}/detail"   # vérifié au navigateur le 01/10 (faisabilité, 3)
SEUIL_TABLEAU = 6
SEUIL_GROUPE = 20          # page validée de la faisabilité (page_rendu.gabarit.html:217)
LISTE_MAX_CHIFFRES = 3
# Notions de l'essentiel affichées en liste et en tableau, dans l'ordre (contrat 2.4) ; la fiche montre tout.
NOTIONS_BLOC = ("taux_acces", "places", "capacite_accueil", "candidatures_campagne_precedente", "candidats_ont_postule",
                "repartition_admis_bac_general", "repartition_admis_bac_techno", "repartition_admis_bac_pro")
# Lot Dauphine, F1 (CONCEPTION-F1.md, défaut 2) : une fiche née d'un site d'université a son bloc. Avant, le
# `.get(espace, "parcoursup")` la rangeait sans bruit sous Parcoursup. Levier `univ_en_parcoursup`.
PLATEFORME = {"psup": "parcoursup", "psup_app": "parcoursup", "mm": "monmaster", "univ": "universite"}
ORDRE_PLATEFORMES = ("parcoursup", "monmaster", "universite", "ecole")
# V3b couche 1, C4 (PLAN-construction-couche1.md) : une fiche neuve d'école (`univ:e…`, nature « ecole ») n'est pas lue
# sur le site d'une université ; le front la libellait « Site de l'université » et « Voir sa page sur le site de … »
# alors que son lien est la page Onisep (lecture d'OrientAI_Platform origin/main df599f9, 18/11 : Cartes.tsx, fiche.ts).
# Levier `ecole_en_universite` : la plateforme d'avant. ATTENTION : l'énumération PLATEFORMES du front est fermée
# (fiches-schemas.ts, forme-schemas.ts) ; une valeur inconnue fait rendre null à tout le lot : le front qui connaît
# « ecole » doit être en prod AVANT ce code (procédure du train).
NATURE_ECOLE = "ecole"


def plateforme(f: dict) -> str:
    if f.get("nature") == NATURE_ECOLE and _sabotage() != "ecole_en_universite":
        return "ecole"
    return PLATEFORME.get(f["espace"], "parcoursup")
# Domaines internes jamais envoyés au front : raison sans domaine sûr (B263), fiches d'un site (conception B du lot).
DOMAINES_INTERNES = ("non_precise", "site_universite")
SOURCES_COURTES = {
    "parcoursup_2025": "Parcoursup 2025 (MESR)", "parcoursup_2024": "Parcoursup 2024 (MESR)",
    "parcoursup_2023": "Parcoursup 2023 (MESR)", "page_publique_parcoursup": "fiche Parcoursup",
    "page_publique_monmaster": "fiche MonMaster", "monmaster_2025": "MonMaster 2025 (MESR)",
    "parcoursup_apprentissage_2025": "Parcoursup apprentissage 2025 (MESR)", "insersup": "InserSup (MESR)",
    "inserjeunes_bts": "InserJeunes", "onisep_ideo_actions_es": "Onisep",
}


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


# ───────────────────────────── base ─────────────────────────────

def fiche(con: sqlite3.Connection, id_: str) -> dict | None:
    r = con.execute("SELECT id, espace, identifiant_source, intitule, specialite, etablissement, uai, apprentissage, "
                    "lien_officiel, type, type_libelle, domaine FROM formation WHERE id = ?", (id_,)).fetchone()
    if not r:
        return None
    f = dict(zip(("id", "espace", "identifiant_source", "intitule", "specialite", "etablissement", "uai",
                  "apprentissage", "lien_officiel", "type", "type_libelle", "domaine"), r))
    lieu = con.execute("SELECT commune FROM lieu WHERE id = ? ORDER BY rang LIMIT 1", (id_,)).fetchone()
    f["commune"] = lieu[0] if lieu else None
    if f["espace"] == "univ":
        # Année lue sur le site (L2, L3, M1, M2) : la frise place une fiche d'un type « autre » par elle. Nom d'usage de
        # l'université : le bouton « Voir sur le site de Dauphine » (Matteo 13863), lu dans la donnée.
        a = con.execute("SELECT json_extract(attributs_json, '$.annee'), json_extract(attributs_json, '$.site_nom'), "
                        "json_extract(attributs_json, '$.nature') FROM noeud WHERE noeud_id = ?", (id_,)).fetchone()
        f["annee"] = a[0] if a and a[0] not in (None, "?") else None
        f["site_nom"] = a[1] if a else None
        f["nature"] = a[2] if a else None     # « sise » (vague 2) ou « site_universite » (Dauphine) : libellé de source
        if f["nature"] == NATURE_ECOLE and _sabotage() != "annee_ecole_envoyee":
            # V3b (B536) : l'« annee » d'une école est sa porte d'entrée (L1, L3, M1), pas une année d'études ; la frise du
            # front la lirait comme UNE année sourcée « Site de l'université » (lib/panneau/durees.ts, ANNEE_SITE). Sans
            # elle, pas de barre (K3 : jamais une durée sans source). Levier `annee_ecole_envoyee`.
            f["annee"] = None
    return f


def lien(f: dict) -> str | None:
    if _sabotage() == "lien_invente":
        return f"https://www.parcoursup.fr/formation/{f['id']}"
    if f["espace"] == "mm":
        return URL_MM.format(uai=f["uai"], ifc=f["identifiant_source"]) if f.get("uai") and f.get("identifiant_source") \
            else None
    return f.get("lien_officiel") or None


def nom_affiche(f: dict) -> str:
    """Intitulé officiel ; les intitulés MonMaster sont en capitales dans la base, mis en casse de phrase. Lot fiches
    justes (24/11, FJ-04) : le gabarit vide « Formation Bac + N » prend la règle de titre de `rendu_v3b.intitule_lisible`,
    comme le texte de Claire (`designation.nom_carte`) ; 52 fiches."""
    from src.v2.rendu_v3b import intitule_lisible
    t = re.sub(r"\s*-\s*$", "", intitule_lisible(f).strip())
    return t[:1] + t[1:].lower() if f["espace"] == "mm" and t.isupper() else t


def source(con: sqlite3.Connection, source_id: str, f: dict | None = None) -> dict:
    r = con.execute("SELECT libelle, url FROM source WHERE source_id = ?", (source_id,)).fetchone()
    url = lien(f) if f and source_id.startswith("page_publique") else (r[1] if r else None)
    return {"id": source_id, "libelle": SOURCES_COURTES.get(source_id) or (r[0] if r else source_id), "url": url}


# ───────────────────────────── blocs ─────────────────────────────

def _cle(v: dict) -> tuple[str, str | None]:
    notion, _, session = v["cle"].partition("@")
    return notion, session or None


def chiffres(con: sqlite3.Connection, f: dict, valeurs: list[dict], toutes: bool) -> list[dict]:
    """Une valeur par notion, rendue par un outil pour cette formation : la session la plus récente, et à égalité la
    fiche publique (base concordante, PR #189). Portée nationale exclue : elle ne dit rien de la formation."""
    par_notion: dict[str, tuple[tuple, dict]] = {}
    for v in valeurs:
        if v.get("id") != f["id"] or v.get("portee") == "nationale" or v.get("cle") == "procedure":
            continue
        notion, session = _cle(v)
        if not toutes and notion not in NOTIONS_BLOC:
            continue
        rang = (session or "", str(v.get("source_id") or "").startswith("page_publique"))
        if notion not in par_notion or rang > par_notion[notion][0]:
            par_notion[notion] = (rang, v)
    ordre = {n: k for k, n in enumerate(NOTIONS_BLOC)}
    out = []
    for notion in sorted(par_notion, key=lambda n: (ordre.get(n, len(ordre)), par_notion[n][1].get("libelle") or n)):
        v = par_notion[notion][1]
        valeur = v["valeur"] + (1 if _sabotage() == "chiffre_bloc_invente" else 0)
        out.append({"champ": notion, "libelle": v.get("libelle") or notion, "session": _cle(v)[1],
                    "valeur": int(valeur) if float(valeur).is_integer() else valeur, "unite": v["unite"],
                    "source": source(con, v.get("source_id") or "", f)})
    return out


def forme(n: int, plateformes: int) -> str:
    if _sabotage() == "forme_ignoree":
        return "liste"
    if n == 1 and plateformes == 1:
        return "fiche"                       # L4 : toujours une fiche (Matteo 11080)
    return "liste" if n < SEUIL_TABLEAU else "tableau"


def formations(trace: dict, con: sqlite3.Connection) -> dict | None:
    """Trame `formations`, ou None (R0 : court-circuit, secours vide, aucune désignation)."""
    if trace.get("court_circuit") or trace.get("secours") == "vide":
        return None
    fiches = [f for f in (fiche(con, i) for i in trace.get("designees") or []) if f]
    if not fiches:
        return None
    valeurs = trace.get("valeurs_designees") or []
    groupes: dict[str, list[dict]] = {}
    for f in fiches:
        p = plateforme(f)
        if _sabotage() == "univ_en_parcoursup" and p == "universite":
            p = "parcoursup"
        groupes.setdefault(p, []).append(f)
    ordre = [p for p in ORDRE_PLATEFORMES if p in groupes]
    # Domaines (marche M2, trame v1.3) : bloc absent quand aucun principal n'est relu.
    rangements = domaines.lire(con, [f["id"] for f in fiches])
    try:
        ajouts = _ajouts_c5(con, [f["id"] for f in fiches])
    except Exception:  # noqa: BLE001 (ajout facultatif : journalisé, jamais fatal ; la trame d'avant C5 est rendue)
        logger.exception("forme : ajouts C5 de la trame non calculés")
        ajouts = {}
    blocs = []
    for p in ordre:
        fs = groupes[p]
        fo = forme(len(fs), len(ordre))
        blocs.append({"plateforme": p, "forme": fo, "groupe_par_etablissement": fo == "tableau" and len(fs) >= SEUIL_GROUPE,
                      "formations": [{"id": f["id"], "espace": f["espace"], "nom": nom_affiche(f),
                                      "specialite": f.get("specialite"), "etablissement": f.get("etablissement"),
                                      "commune": f.get("commune"), "apprentissage": f["espace"] == "psup_app"
                                      or bool(f.get("apprentissage")), "lien": lien(f),
                                      # v1.2 (lot du panneau, contrat section 4) : de quoi ranger la formation sur
                                      # la frise dès l'enregistrement, sans appel réseau.
                                      "type": f.get("type"), "type_libelle": f.get("type_libelle"),
                                      "domaine": None if f.get("domaine") in DOMAINES_INTERNES else f.get("domaine"),
                                      **({"annee": f["annee"]} if f.get("annee") else {}),
                                      **({"site_nom": f["site_nom"]} if f.get("site_nom") else {}),
                                      **({"domaines": rangements[f["id"]]} if rangements.get(f["id"]) else {}),
                                      **ajouts.get(f["id"], {}),
                                      "chiffres": chiffres(con, f, valeurs, toutes=fo == "fiche")[
                                          :None if fo != "liste" else LISTE_MAX_CHIFFRES]}
                                     for f in fs]})
    return {"type": "formations", "blocs": blocs, "tableaux_remplaces": list(trace.get("tableaux_designes") or [])}


def _ajouts_c5(con: sqlite3.Connection, ids: list[str]) -> dict[str, dict]:
    """C5, Q16 (contrat C5-fiche du site, section 3) : sélectivité, prépa intégrée et coût de chaque formation. Le coût
    est celui de la route des fiches pour cette formation (même fonction), absent quand la route n'en a pas."""
    from src.api import fiches as fiches_route      # import local : fiches importe ce module
    regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ").fetchall())
    libelles = dict(con.execute("SELECT champ, libelle FROM champ").fetchall())
    departements = fiches_route.noms_departements(con)
    out: dict[str, dict] = {}
    for i in ids:
        a = fiches_route.selectivite_et_prepa(con, i)
        fi = fiches_route.fiche(con, i, regles, libelles, departements)
        cout = (fi or {}).get("rubriques", {}).get("cout")
        if cout:
            a["cout"] = cout
        out[i] = a
    return out


# ───────────────────────────── vérification ─────────────────────────────

def verification(trace: dict, texte: str) -> dict:
    from src.v2 import verificateur as vf
    adosses = (trace.get("verification_finale") or {}).get("adosses") or []
    porteuses = {p["id"] for c in adosses for p in c.get("porteurs") or [] if p.get("cle") != "procedure"
                 and ":" in str(p.get("id"))}
    return {"etapes": [{"n": e["n"], "outil": e["outil"], "texte": e["texte"], "trouve": e.get("trouve"),
                        "erreur": e.get("erreur"), "texte_fin": e.get("texte_fin") or ""}
                       for e in trace.get("etapes_detail") or [] if e.get("affichee", True)],   # B810 : les étapes vues
            "chiffres_verifies": len(adosses),
            "fiches": len(porteuses | set(trace.get("designees") or [])),
            "pages_procedure": len(trace.get("sources_procedures") or []),
            "ouvrir": bool(vf.absences(texte))}


# ───────────────────────────── sources ─────────────────────────────

def sources(r: dict, con: sqlite3.Connection | None, corpus_sources: dict | None, par_id: dict | None = None) -> list[dict]:
    """Une entrée par formation (toutes ses sources dans `sources_ids`), une par source de procédure ; chaque entrée a
    un `nom`. Un chiffre adossé à une section de procédure renvoie à sa source de procédure, jamais à un id brut."""
    par_id = par_id or {}
    corpus_sources = corpus_sources or {}
    trace = r.get("trace") or {}
    if _sabotage() == "sources_brutes":
        out = [{"source": s.get("source_id") or "base_c", "id": s["id"]} for s in r.get("sources") or []]
        return out + [{"source": "procedure", "id": p["source_id"], "provenance": p["url"]}
                      for p in trace.get("sources_procedures") or []]
    formations_: dict[str, dict] = {}
    procedures: dict[str, dict] = {}

    def procedure(sid: str, url: str | None = None):
        if sid in procedures:
            return
        s = corpus_sources.get(sid) or {}
        procedures[sid] = {k: v for k, v in {"source": "procedure", "id": sid, "nom": s.get("organisme") or "page officielle",
                                              "titre": s.get("titre_page"), "provenance": url or s.get("url")}.items() if v}

    for s in r.get("sources") or []:
        sid = s.get("source_id") or "base_c"
        if ":" not in str(s["id"]):                        # section de procédure portant un chiffre
            # v2i : un montant adossé à un fait métier (rémunération du M2E) n'est pas une section ; sa page est dans
            # `sources_metiers` (prototype du 06/10, Q4 : une entrée « page officielle » sans lien).
            if sid in corpus_sources or not trace.get("sources_metiers"):
                procedure(sid)
            continue
        e = formations_.get(s["id"])
        if e:
            if sid not in e["sources_ids"]:
                e["sources_ids"].append(sid)
            continue
        f = (fiche(con, s["id"]) if con is not None else None) or {}
        p = par_id.get(s["id"]) or {}
        nom = (nom_affiche(f) if f else None) or p.get("intitule") or s["id"]
        formations_[s["id"]] = {k: v for k, v in {"source": sid, "id": s["id"], "nom": nom,
                                                   "etablissement": f.get("etablissement") or p.get("etablissement"),
                                                   "ville": f.get("commune") or p.get("commune"),
                                                   "sources_ids": [sid]}.items() if v}
    for p in trace.get("sources_procedures") or []:
        procedure(p["source_id"], p.get("url"))
    # v2i (contrat Métiers v0.6, 3.1) : fiches et pages des métiers citées, sous le type que le front rend déjà avec son
    # lien (`TextesOfficiels`) ; une entrée par page.
    for m in trace.get("sources_metiers") or []:
        cle = f"metier:{m['url']}"
        procedures.setdefault(cle, {"source": "procedure", "id": m["source_id"], "nom": m["nom"], "titre": m["titre"],
                                    "provenance": m["url"]})
    return list(formations_.values()) + list(procedures.values())
