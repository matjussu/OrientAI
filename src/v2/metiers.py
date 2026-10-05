"""Outil `metiers` de la version v2h (contrat Métiers v0.2, section 6) : lecture seule des vues `metier_lu`,
`etape_lue`, `fait_metier_lu` et `lien_lu` de la base, aucun modèle.

Deux sens :
- d'une fiche ou d'une mention vers les métiers que l'Onisep cite pour ce diplôme (formation minimale requise), et,
  pour une licence, vers les métiers des masters compatibles (outil `suites`) et les étapes génériques (concours) ;
- d'un métier vers les mentions et les étapes qui y donnent accès.

Rien n'est rendu d'un lien non relu (les vues filtrent : statut exposé, source ouverte, période en cours). Aucun salaire :
le résultat le dit, à chaque appel. Libellés à relire par Matteo (contrat 9, P12).
"""
from __future__ import annotations

import difflib
import json
import re
import sqlite3

from src.base_c import outils as bc
from src.collect.insertion import norme_libelle

LIBELLE_METIERS = "Métiers accessibles avec ce diplôme, selon l'Onisep"
PRECISION_SENS = ("L'Onisep cite ce diplôme comme formation minimale pour exercer ces métiers. Ce n'est pas un relevé de "
                  "ce que font les diplômés.")
LIBELLE_APRES_MASTER = "Après un master {mention}, l'Onisep cite"
SANS_SALAIRE = "Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers."
SANS_COMPETENCES = "compétences non disponibles pour ce métier"
PAS_RELIE = "je n'ai pas encore relié cette formation à des métiers (seul le fil des maths l'est, après relecture)."
SANS_METIER_DIRECT = "l'Onisep ne décrit pas de métier pour cette mention seule"
NB_COMPETENCES = 4
VUES = {"metier_lu", "etape_lue", "fait_metier_lu", "lien_lu"}


def verifier_base(con: sqlite3.Connection) -> None:
    vues = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'view'")}
    if not VUES <= vues:
        raise ValueError(f"base sans les vues métiers ({sorted(VUES - vues)}) : la v2h demande la base métiers")


def lexique(con: sqlite3.Connection) -> dict[str, tuple[str, str]]:
    """Formes normées des métiers RELUS (rendus par metier_lu) -> (noeud, libellé Onisep) : libellés masculin et
    féminin de la fiche, et le nom de la fiche. Pas les synonymes : « analyste » y désigne un psychanalyste (05/10)."""
    out: dict[str, tuple[str, str]] = {}
    for noeud, libelle, attributs in con.execute(
            "SELECT DISTINCT n.noeud_id, n.libelle, n.attributs_json FROM metier_lu lu JOIN noeud n "
            "ON n.noeud_id = lu.metier ORDER BY n.noeud_id"):
        a = json.loads(attributs or "{}")
        for forme in (a.get("libelle_masculin"), a.get("libelle_feminin"), libelle):
            if forme and len(norme_libelle(forme)) >= 4:
                out.setdefault(norme_libelle(forme), (noeud, libelle))
    return out


def _faits(con, portee: str) -> dict[str, list[tuple[str, str, str | None]]]:
    out: dict[str, list] = {}
    for ind, val, src, lic, fin in con.execute(
            "SELECT indicateur, valeur_texte, source_libelle, licence, periode_fin FROM fait_metier_lu "
            "WHERE portee = ? ORDER BY indicateur, origine", (portee,)):
        out.setdefault(ind, []).append((val, src, fin))
    return out


def _ligne_metier(con, noeud: str, libelle: str, url: str | None) -> str:
    f = _faits(con, noeud)
    niveau = f.get("niveau_acces_metier", [(None,)])[0][0]
    comp = f.get("competences_metier", [(None,)])[0][0]
    comp = " ; ".join(comp.split(" ; ")[:NB_COMPETENCES]) if comp else SANS_COMPETENCES
    morceaux = [f"niveau d'accès : {niveau}" if niveau else None, f"compétences principales : {comp}",
                f"fiche Onisep : {url}" if url else None]
    return f"- {libelle} (" + " ; ".join(x for x in morceaux if x) + ")"


def _metiers_de(con, mention: str) -> list[tuple[str, str, str | None]]:
    return [tuple(r) for r in con.execute(
        "SELECT metier, libelle_metier, url_onisep FROM metier_lu WHERE de = ? ORDER BY libelle_metier", (mention,))]


def _etapes(con, depart: str, deja: set[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """Chaîne des étapes génériques depuis un noeud (licence -> concours -> M2E -> métier ; master -> doctorat), avec
    les faits relus de chaque étape (extraits verbatim). Rend (lignes, métiers atteints)."""
    lignes, metiers, file = [], [], [depart]
    while file:
        noeud = file.pop(0)
        for vers, lib, src in con.execute("SELECT vers, libelle_vers, source_id FROM etape_lue WHERE de = ? "
                                          "ORDER BY vers", (noeud,)).fetchall():
            if vers in deja:
                continue
            deja.add(vers)
            lignes.append(f"Étape possible : {lib}.")
            for ind, faits in sorted(_faits(con, vers).items()):
                for val, source, fin in faits:
                    jusqu = f" (disposition transitoire, jusqu'en {fin})" if fin else ""
                    lignes.append(f"  « {val} »{jusqu} [{source}]")
            for m, lm, url in _metiers_de(con, vers):
                lignes.append(f"  Métier accessible après cette étape : {lm}" + (f" (fiche Onisep : {url})" if url else ""))
                metiers.append((m, lm))
            file.append(vers)
    return lignes, metiers


def _sources(con, ids: set[str]) -> list[str]:
    return [f"Source : {lib}, licence {lic}." for lib, lic in con.execute(
        f"SELECT libelle, licence FROM source WHERE source_id IN ({','.join('?' * len(ids))}) ORDER BY source_id",
        sorted(ids))] if ids else []


def depuis_formation(con, par_id: dict, fid: str | None, mention: str | None) -> tuple[str, dict]:
    if fid:
        fid = fid.strip("[] ")
        if fid not in par_id:
            raise bc.FiltreInvalide(f"formation {fid!r} inconnue")
        mentions = [r[0] for r in con.execute(
            "SELECT vers FROM lien_lu WHERE de = ? AND nature = 'releve_de' AND type_vers = 'diplome_national' "
            "ORDER BY regle_id, vers", (fid,))]
        quoi = f"[{fid}] {par_id[fid]['intitule']}"
    else:
        m = re.match(r"\s*(licence|master)s?\s+(?:mention\s+|en\s+|de\s+)?(.+)$", mention or "", re.I)
        if not m:
            raise bc.FiltreInvalide("précise le niveau et la mention, ex. « master Actuariat » ou « licence "
                                    "Mathématiques »")
        niveau, cle = m.group(1).lower(), f"dn:{m.group(1).lower()}:{norme_libelle(m.group(2))}"
        connues = {r[0]: r[1] for r in con.execute(
            "SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national' AND noeud_id LIKE ?",
            (f"dn:{niveau}:%",))}
        if cle not in connues:
            proches = difflib.get_close_matches(cle, list(connues), n=5, cutoff=0.6)
            raise bc.FiltreInvalide(f"mention {mention!r} inconnue de ma base ; mentions proches : "
                                    f"{[connues[p] for p in proches]}")
        mentions, quoi = [cle], f"{niveau} {connues[cle]}"
    lignes, metiers, sources, deja = [], [], set(), set()
    for men in mentions:
        lib = con.execute("SELECT libelle, type_formation FROM noeud WHERE noeud_id = ?", (men,)).fetchone()
        directs = _metiers_de(con, men)
        suites = []
        if men.startswith("dn:licence:"):
            suites = [r[0] for r in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = "
                                                "'compatible_reglementaire' ORDER BY vers", (men,))]
        etapes, metiers_etapes = _etapes(con, men, deja)
        if not directs and not etapes and not any(_metiers_de(con, s) for s in suites):
            continue
        lignes.append(f"{lib[1].capitalize()} {lib[0]} :")
        if directs:
            lignes += [f"{LIBELLE_METIERS} :", *[_ligne_metier(con, *d) for d in directs], PRECISION_SENS]
            metiers += [(d[0], d[1]) for d in directs]
            sources.add("onisep_ideo_fiches_metiers")
        else:
            lignes.append(f"{SANS_METIER_DIRECT}.")
        for s in suites:
            ms = _metiers_de(con, s)
            if ms:
                ls = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (s,)).fetchone()[0]
                lignes.append(f"{LIBELLE_APRES_MASTER.format(mention=ls)} : " + ", ".join(x[1] for x in ms) + ".")
                metiers += [(x[0], x[1]) for x in ms]
                sources |= {"onisep_ideo_fiches_metiers", "annexe_compat_licence_master_2026"}
        if etapes:
            lignes += etapes
            metiers += metiers_etapes
            sources |= {r[0] for r in con.execute("SELECT DISTINCT source_id FROM etape_lue WHERE de = ? OR vers IN "
                                                  f"({','.join('?' * len(deja))})", (men, *sorted(deja)))}
    if not lignes:
        return f"{quoi} : {PAS_RELIE}", {"nb": 0, "metiers": [], "metiers_ids": []}
    texte = "\n".join([f"Métiers de {quoi}.", *lignes, SANS_SALAIRE, *_sources(con, sources)])
    ids = list(dict.fromkeys(m for m, _ in metiers))
    return texte, {"nb": len(ids), "metiers": list(dict.fromkeys(l for _, l in metiers)), "metiers_ids": ids}


def vers_parcours(con, lexique_releves: dict[str, tuple[str, str]], metier: str) -> tuple[str, dict]:
    cle = norme_libelle(metier)
    if cle not in lexique_releves:
        proches = difflib.get_close_matches(cle, list(lexique_releves), n=5, cutoff=0.6)
        noms = list(dict.fromkeys(lexique_releves[p][1] for p in proches))
        suite = f" Métiers proches que je connais : {noms}." if noms else ""
        return (f"« {metier} » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths "
                f"l'est, après relecture).{suite}", {"nb": 0, "metiers": [], "metiers_ids": []})
    noeud, libelle = lexique_releves[cle]
    url = con.execute("SELECT url_onisep FROM metier_lu WHERE metier = ? LIMIT 1", (noeud,)).fetchone()[0]
    lignes = [f"Métier : {libelle}.", _ligne_metier(con, noeud, libelle, url)[2:]]
    sources, par_onisep = {"onisep_ideo_fiches_metiers"}, False
    for de, lib_de, type_de, niveau, regle in con.execute(
            "SELECT DISTINCT de, libelle_de, type_de, niveau, regle_id FROM metier_lu WHERE metier = ? "
            "ORDER BY niveau DESC, libelle_de", (noeud,)).fetchall():
        precedentes = con.execute("SELECT de, libelle_de, type_de, source_id FROM etape_lue WHERE vers = ?",
                                  (de,)).fetchall()
        if precedentes:
            # Étape générique (M2E) : la chaîne se lit à rebours jusqu'aux licences, puis s'écrit dans l'ordre.
            chaine, cur = [(de, lib_de)], precedentes
            while cur:
                d, ld, td, src = cur[0]
                sources.add(src)
                if td == "diplome_national":
                    n = len(cur)
                    chaine.insert(0, (None, f"une licence ({n} mentions de licence de ma base y sont reliées)"))
                    break
                chaine.insert(0, (d, ld))
                cur = con.execute("SELECT de, libelle_de, type_de, source_id FROM etape_lue WHERE vers = ?",
                                  (d,)).fetchall()
            lignes.append("Accès par étapes : " + " ; puis ".join(x[1] for x in chaine) + ".")
            for et, lib_et in chaine:
                if et is None:
                    continue
                for ind, faits in sorted(_faits(con, et).items()):
                    lignes += [f"  {lib_et} : « {v} »" + (f" (disposition transitoire, jusqu'en {fin})" if fin else "")
                               + f" [{src}]" for v, src, fin in faits]
            continue
        par_onisep = par_onisep or regle == "onisep_formation_min_requise"
        nb = con.execute("SELECT count(*) FROM lien_lu WHERE vers = ? AND nature = 'releve_de'", (de,)).fetchone()[0]
        ligne = f"- {niveau} {lib_de} : {nb} formation{'s' if nb > 1 else ''} de cette mention dans ma base"
        if niveau == "master":
            licences = [r[0] for r in con.execute("SELECT libelle_de FROM lien_lu WHERE vers = ? AND nature = "
                                                  "'compatible_reglementaire' ORDER BY libelle_de", (de,))]
            if licences:
                ligne += f" ; licences compatibles (liste officielle 2026) : {', '.join(licences)}"
                sources.add("annexe_compat_licence_master_2026")
        lignes.append(ligne)
    # La précision de sens ne vaut que pour un lien de l'Onisep (formation minimale requise), pas pour une étape.
    texte = "\n".join([*lignes, *([PRECISION_SENS] if par_onisep else []), SANS_SALAIRE, *_sources(con, sources)])
    return texte, {"nb": 1, "metiers": [libelle], "metiers_ids": [noeud]}
