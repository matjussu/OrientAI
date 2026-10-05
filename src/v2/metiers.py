"""Outil `metiers` de la version v2h (contrat Métiers v0.4, section 6) : lecture seule des vues `metier_lu`,
`etape_lue`, `fait_metier_lu` et `lien_lu` de la base, aucun modèle.

Deux sens :
- d'une fiche ou d'une mention vers les métiers que l'Onisep cite pour ce diplôme (formation minimale requise), et,
  pour une licence, vers les métiers des masters compatibles (outil `suites`) et les étapes génériques (concours) ;
- d'un métier vers les mentions et les étapes qui y donnent accès.

v0.4 (ordre 2026-10-05-1805, banc du 05/10) : un métier se cherche dans sa **table des noms**, dérivée de la fiche
Onisep par la construction (nom, libellés masculin et féminin, synonymes, chacun aussi sans parenthèse et sans marque de
féminin : `formes_nom`), jamais écrite à la main. Un nom porté par plusieurs fiches de l'Onisep n'est jamais résolu en
silence : l'outil liste les fiches (`resoudre`). Le contrôle C5 lit la même table (`lexique`) : un nom que l'outil
résout est un nom que C5 voit. Sortie raccourcie (mesure : `docs/metiers/mesures/sortie_outil_*.json`).

Rien n'est rendu d'un lien non relu (les vues filtrent : statut exposé, source ouverte, période en cours). Aucun salaire :
le résultat le dit, à chaque appel. Libellés relus par Matteo (contrat 9, P12).
"""
from __future__ import annotations

import difflib
import json
import re
import sqlite3
from dataclasses import dataclass, field
from urllib.parse import urlparse

from src.base_c import outils as bc
from src.collect.insertion import norme_libelle

LIBELLE_METIERS = "Métiers accessibles avec ce diplôme, selon l'Onisep"
PRECISION_SENS = ("L'Onisep cite ce diplôme comme formation minimale pour exercer ces métiers. Ce n'est pas un relevé de "
                  "ce que font les diplômés.")
LIBELLE_APRES_MASTER = "Après un master {mention}, l'Onisep cite"
SANS_SALAIRE = "Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers."
PAS_RELIE = "je n'ai pas encore relié cette formation à des métiers (seul le fil des maths l'est, après relecture)."
SANS_METIER_DIRECT = "l'Onisep ne décrit pas de métier pour cette mention seule"
METIER_PAS_RELIE = ("« {metier} » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths "
                    "l'est, après relecture).")
PLUSIEURS_FICHES = ("« {metier} » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. "
                    "Fiches :")
NOM_NON_EXACT = ("« {metier} » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom contient ces "
                 "mots :")
RAPPELER = "Rappelle metiers avec le nom exact du métier voulu."
ATTRIBUTION = "Source des métiers cités : {source}, licence {licence}."
ATTRIBUTION_ETAPES = "Source des étapes vers {metier} : {source}."
SOURCE_ETAPES = ("Source des étapes : {sources}. L'Onisep ne porte que la fiche du métier (niveau d'accès) ; ces étapes ne "
                 "viennent pas de lui, et ce n'est pas une « formation minimale » au sens de l'Onisep.")
# v0.4 ter (Matteo 11567) : ce qu'une réponse doit écrire pour citer une source (texte minuscule sans accents). La
# vérification d'attribution (C5) cherche l'une de ces marques pour chaque source du lien qui a rendu le métier.
MARQUES_SOURCE = {"onisep_ideo_fiches_metiers": ("onisep",),
                  "devenirenseignant_2026": ("devenirenseignant", "education nationale", "ministere"),
                  "arrete_doctorat_2016": ("arrete", "legifrance", "formation doctorale")}
VUES = {"metier_lu", "etape_lue", "fait_metier_lu", "lien_lu"}
SOURCE_FICHES = "onisep_ideo_fiches_metiers"
MAX_CANDIDATS = 12

# ── Table des noms (contrat Métiers v0.4, 6.2) ──────────────────────────────────────────────
# Marques de féminin de l'Onisep (« statisticien/ne », « développeur/euse », « conseiller/ère ») : la forme sans la
# marque est la forme masculine. Liste fermée, relevée sur les 1 124 fiches du brut du 15/09/2026
# (`docs/metiers/mesures/noms_metiers.py`, champ `marques_hors_liste` : ce qui reste n'est pas une marque, ex.
# « actif/passif », « barman/woman », « chef/cheffe »).
_FEMININ = re.compile(r"/(?:e|ne|le|re|fe|se|sse|euse|eure|trice|ère|ere|ive|ve|ière|iere|esse|rice|drice|oresse|ète|ete"
                      r"|ée|ee)\b", re.I)
_PARENTHESE = re.compile(r"\s*\([^()]*\)+")
_VIDES = {"DE", "DU", "DES", "D", "L", "LA", "LE", "LES", "EN", "ET", "OU", "A", "AU", "AUX", "UN", "UNE", "POUR"}


def formes_nom(nom: str | None) -> set[str]:
    """Formes normées d'un nom de métier de la source : tel quel, sans parenthèse, sans marque de féminin, et sans les
    deux. Rien d'autre : aucun synonyme n'est inventé (« professeur de mathématiques » n'est pas une forme de « professeur/e
    de maths ou de physique-chimie »)."""
    out = set()
    for v in {nom or "", _PARENTHESE.sub(" ", nom or "")}:
        for w in {v, _FEMININ.sub("", v)}:
            k = norme_libelle(w)
            if len(k) >= 4:
                out.add(k)
    return out


def noms_fiche(fiche: dict) -> tuple[set[str], set[str]]:
    """(noms propres, tous les noms) d'une fiche Onisep normalisée (`src.collect.ideo_fiches`) : les noms propres sont
    ceux du nom et des libellés masculin et féminin ; tous ajoutent les synonymes."""
    propres = set().union(*(formes_nom(fiche.get(k)) for k in ("nom_metier", "libelle_masculin", "libelle_feminin")))
    return propres, propres.union(*(formes_nom(s) for s in fiche.get("synonymes") or []))


def _sabotage() -> str | None:
    from src.v2.verificateur import _sabotage as sabotage_v2   # registre unique des leviers de la v2
    return sabotage_v2()


@dataclass
class TableNoms:
    """Noms des métiers relus de la base (rendus par `metier_lu`), lus dans les attributs de leur noeud."""
    libelle: dict[str, str] = field(default_factory=dict)          # noeud relu -> libellé Onisep
    porteurs: dict[str, set[str]] = field(default_factory=dict)    # forme -> noeuds relus qui la portent
    propres: dict[str, set[str]] = field(default_factory=dict)     # forme -> noeuds relus dont c'est un nom propre
    autres: dict[str, dict[str, tuple[str, bool]]] = field(default_factory=dict)  # forme -> fiche hors relus -> (nom, propre)

    def resoudre(self, nom: str) -> tuple[str, list[str]]:
        """("un", [noeud]) si le nom désigne une seule fiche ; ("plusieurs", [noeuds relus ou MET.n hors relus]) s'il en
        désigne plusieurs ; ("aucun", []) sinon. Un nom propre d'une seule fiche la désigne, même si d'autres fiches le
        portent en synonyme ; un nom que la source partage n'est jamais tranché ici."""
        cles = formes_nom(nom)
        relus = set().union(*(self.porteurs.get(c, set()) for c in cles))
        autres: dict[str, tuple[str, bool]] = {}
        for c in cles:
            autres.update(self.autres.get(c, {}))
        if not relus and not autres:
            return "aucun", []
        if len(relus) == 1 and not autres:
            return "un", sorted(relus)
        propres = set().union(*(self.propres.get(c, set()) for c in cles)) | {m for m, (_, p) in autres.items() if p}
        if len(propres) == 1 and propres <= relus:
            return "un", sorted(propres)
        return "plusieurs", sorted(relus) + sorted(autres)


def verifier_base(con: sqlite3.Connection) -> None:
    vues = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'view'")}
    if not VUES <= vues:
        raise ValueError(f"base sans les vues métiers ({sorted(VUES - vues)}) : la v2h demande la base métiers")


def table_noms(con: sqlite3.Connection) -> TableNoms:
    """Table des noms des métiers relus. Sabotage `noms_libelles_seuls` : la table d'avant le 05/10 (libellés de la
    fiche seulement, sans synonyme, parenthèse ni marque de féminin retirées) ; C5 redevient aveugle à « data
    scientist »."""
    t = TableNoms()
    rangs = con.execute("SELECT DISTINCT n.noeud_id, n.libelle, n.attributs_json FROM metier_lu lu JOIN noeud n "
                        "ON n.noeud_id = lu.metier ORDER BY n.noeud_id").fetchall()
    relus = {noeud[4:] for noeud, _, _ in rangs}
    for noeud, libelle, attributs in rangs:
        a = json.loads(attributs or "{}")
        t.libelle[noeud] = libelle
        if _sabotage() == "noms_libelles_seuls":
            noms = {norme_libelle(x) for x in (a.get("libelle_masculin"), a.get("libelle_feminin"), libelle)
                    if x and len(norme_libelle(x)) >= 4}
            propres, homonymes = noms, {}
        else:
            if "noms" not in a:
                raise ValueError(f"{noeud} sans table de noms : la v2h demande une base construite depuis la v0.4")
            noms, propres, homonymes = set(a["noms"]), set(a["noms_propres"]), a.get("homonymes") or {}
        for f in noms:
            t.porteurs.setdefault(f, set()).add(noeud)
        for f in propres:
            t.propres.setdefault(f, set()).add(noeud)
        for f, fiches in homonymes.items():
            for met, nom, propre in fiches:
                if met not in relus:
                    t.autres.setdefault(f, {})[met] = (nom, bool(propre))
    return t


def lexique(con: sqlite3.Connection, table: TableNoms | None = None) -> dict[str, tuple[str, str]]:
    """Lexique du contrôle C5 : formes de la table que l'outil résout vers UN métier relu -> (noeud, libellé). Une forme
    que la source partage entre plusieurs fiches n'y entre pas : C5 ne saurait pas quelle fiche demander à l'outil."""
    t = table or table_noms(con)
    out = {}
    for f in t.porteurs:
        quoi, noeuds = _resoudre_forme(t, f)
        if quoi == "un":
            out[f] = (noeuds[0], t.libelle[noeuds[0]])
    return out


def _resoudre_forme(t: TableNoms, forme: str) -> tuple[str, list[str]]:
    """Résolution d'une forme déjà normée (même règle que `TableNoms.resoudre`, sans recalcul des formes)."""
    relus, autres = t.porteurs.get(forme, set()), t.autres.get(forme, {})
    if len(relus) == 1 and not autres:
        return "un", sorted(relus)
    propres = t.propres.get(forme, set()) | {m for m, (_, p) in autres.items() if p}
    if len(propres) == 1 and propres <= relus:
        return "un", sorted(propres)
    return "plusieurs", sorted(relus) + sorted(autres)


def _faits(con, portee: str) -> dict[str, list[tuple[str, str, str | None]]]:
    out: dict[str, list] = {}
    for ind, val, src, fin in con.execute(
            "SELECT indicateur, valeur_texte, source_id, periode_fin FROM fait_metier_lu "
            "WHERE portee = ? ORDER BY indicateur, origine", (portee,)):
        out.setdefault(ind, []).append((val, src, fin))
    return out


def _court(con, source_id: str) -> str:
    """Étiquette courte d'une source (son site) ; la ligne « Source : » complète est en fin de résultat."""
    url = (con.execute("SELECT url FROM source WHERE source_id = ?", (source_id,)).fetchone() or [""])[0]
    return (urlparse(url).hostname or source_id).removeprefix("www.").removeprefix("api.opendata.")


def _niveau(con, noeud: str) -> str | None:
    return _faits(con, noeud).get("niveau_acces_metier", [(None,)])[0][0]


def _ligne_metier(con, noeud: str, libelle: str) -> str:
    # R2 (Matteo 11546) : pas de compétences ROME montrées ; v0.4 : le lien de fiche n'est rendu que par le sens métier
    # vers parcours (une ligne par métier d'une liste, c'était 75 caractères chacun).
    niveau = _niveau(con, noeud)
    return f"- {libelle}" + (f" (niveau d'accès : {niveau})" if niveau else "")


def _metiers_de(con, mention: str) -> list[tuple[str, str]]:
    return [tuple(r) for r in con.execute(
        "SELECT metier, libelle_metier FROM metier_lu WHERE de = ? ORDER BY libelle_metier", (mention,))]


def _etapes(con, depart: str, deja: set[str]) -> tuple[list[str], list[tuple[str, str]], dict[str, set[str]]]:
    """Chaîne des étapes génériques depuis un noeud (licence -> concours -> M2E -> métier ; master -> doctorat ->
    métier), par leurs noms. Les extraits officiels de chaque étape sont rendus par le sens métier vers parcours (v0.4 :
    ils faisaient 3 400 des 6 094 caractères de la licence Mathématiques). Rend (lignes, métiers atteints, sources de
    chaque métier atteint : celles des étapes de la chaîne et du lien relu vers le métier, v0.4 ter)."""
    lignes, metiers, sources = [], [], {}
    for vers, lib in con.execute("SELECT vers, libelle_vers FROM etape_lue WHERE de = ? ORDER BY vers",
                                 (depart,)).fetchall():
        if vers in deja:
            continue
        chaine, cur = [lib], vers
        deja.add(vers)
        vues = {r[0] for r in con.execute("SELECT source_id FROM etape_lue WHERE vers = ?", (vers,))}
        while True:
            for m, lm in _metiers_de(con, cur):
                metiers.append((m, lm))
                chaine.append(f"métier : {lm}")
                sources.setdefault(m, set()).update(vues | {sources_lien(con, cur, m)})
            suite = con.execute("SELECT vers, libelle_vers FROM etape_lue WHERE de = ? ORDER BY vers LIMIT 1",
                                (cur,)).fetchone()
            if not suite or suite[0] in deja:
                break
            deja.add(suite[0])
            chaine.append(suite[1])
            vues |= {r[0] for r in con.execute("SELECT source_id FROM etape_lue WHERE de = ? AND vers = ?",
                                               (cur, suite[0]))}
            cur = suite[0]
        lignes.append("Étape possible : " + " ; puis ".join(chaine) + ".")
    if lignes:
        lignes.append("Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.")
    return lignes, metiers, sources


def _sources(con, ids: set[str]) -> list[str]:
    return [f"Source : {lib}, licence {lic}." for lib, lic in con.execute(
        f"SELECT libelle, licence FROM source WHERE source_id IN ({','.join('?' * len(ids))}) ORDER BY source_id",
        sorted(ids))] if ids else []


def attribution(con) -> str:
    lib, lic = con.execute("SELECT libelle, licence FROM source WHERE source_id = ?", (SOURCE_FICHES,)).fetchone()
    return ATTRIBUTION.format(source=lib, licence=lic)


def _meta(con, metiers: list[tuple[str, str]], sens: bool, sources: dict[str, set[str]] | None = None,
          minimale: set[str] | None = None, **autres) -> dict:
    """v0.4 ter (Matteo 11567) : l'attribution suit la source réelle du lien rendu.
    - `sources_metiers` : métier -> sources de son lien (Onisep pour une formation minimale requise ; ministère, arrêté
      ou fiche Onisep pour un métier atteint par une étape relue) ;
    - `minimale` : les métiers rendus par un lien de l'Onisep (formation minimale requise), seuls à porter ce sens ;
    - `attributions` : ligne à reprendre par source (et par métier pour une étape), telle quelle, si la réponse l'omet ;
    - `sens` : la phrase de sens, seulement si un lien de l'Onisep a été rendu."""
    ids = list(dict.fromkeys(m for m, _ in metiers))
    libelle = dict(metiers)
    sources = {m: sorted(v) for m, v in (sources or {}).items() if m in ids}
    lignes: dict[str, str] = {}
    for m, srcs in sources.items():
        for sid in srcs:
            if sid == SOURCE_FICHES:
                lignes.setdefault(sid, attribution(con))
            else:
                lib = con.execute("SELECT libelle FROM source WHERE source_id = ?", (sid,)).fetchone()[0]
                lignes.setdefault(f"{sid}|{m}", ATTRIBUTION_ETAPES.format(metier=libelle[m], source=lib))
    return {"nb": len(ids), "metiers": list(dict.fromkeys(l for _, l in metiers)), "metiers_ids": ids,
            "sources_metiers": sources, "minimale": [m for m in ids if m in (minimale or set())],
            "attributions": lignes, "sens": [PRECISION_SENS] if ids and sens else [], **autres}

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
    lignes, metiers, sources, deja, sens = [], [], set(), set(), False
    par_metier: dict[str, set[str]] = {}       # v0.4 ter : sources du lien qui rend chaque métier
    minimale: set[str] = set()
    for men in mentions:
        lib = con.execute("SELECT libelle, type_formation FROM noeud WHERE noeud_id = ?", (men,)).fetchone()
        directs = _metiers_de(con, men)
        suites = []
        if men.startswith("dn:licence:"):
            suites = [r[0] for r in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = "
                                                "'compatible_reglementaire' ORDER BY vers", (men,))]
        etapes, metiers_etapes, sources_etapes = _etapes(con, men, deja)
        if not directs and not etapes and not any(_metiers_de(con, s) for s in suites):
            continue
        lignes.append(f"{lib[1].capitalize()} {lib[0]} :")
        if directs:
            lignes += [f"{LIBELLE_METIERS} :", *[_ligne_metier(con, *d) for d in directs], PRECISION_SENS]
            metiers += directs
            sources.add(SOURCE_FICHES)
            sens = True
            for d in directs:
                par_metier.setdefault(d[0], set()).add(SOURCE_FICHES)
                minimale.add(d[0])
        else:
            lignes.append(f"{SANS_METIER_DIRECT}.")
        for s in suites:
            ms = _metiers_de(con, s)
            if ms:
                ls = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (s,)).fetchone()[0]
                lignes.append(f"{LIBELLE_APRES_MASTER.format(mention=ls)} : " + ", ".join(x[1] for x in ms) + ".")
                metiers += ms
                sources |= {SOURCE_FICHES, "annexe_compat_licence_master_2026"}
                sens = True
                for x in ms:
                    par_metier.setdefault(x[0], set()).add(SOURCE_FICHES)
                    minimale.add(x[0])
        if etapes:
            lignes += etapes
            metiers += metiers_etapes
            for m, v in sources_etapes.items():
                par_metier.setdefault(m, set()).update(v)
            sources |= {r[0] for r in con.execute("SELECT DISTINCT source_id FROM etape_lue WHERE de = ? OR vers IN "
                                                  f"({','.join('?' * len(deja))})", (men, *sorted(deja)))}
            sources.add(SOURCE_FICHES)
    if not lignes:
        return f"{quoi} : {PAS_RELIE}", _meta(con, [], False)
    texte = "\n".join([f"Métiers de {quoi}.", *lignes, SANS_SALAIRE, *_sources(con, sources)])
    return texte, _meta(con, metiers, sens, par_metier, minimale)


def _proches(t: TableNoms, nom: str) -> list[str]:
    """Métiers relus dont un nom contient tous les mots du nom demandé, au genre près (un mot vaut l'autre s'il en est le
    début à deux lettres près : « professeur » et « professeure », « statisticien » et « statisticienne » ; pas « math »
    et « mathématicien »). Propositions, jamais une réponse."""
    def mots(f: str) -> list[str]:
        return [m.rstrip("S") for m in f.split() if m not in _VIDES]
    cles = [mots(c) for c in formes_nom(nom)]
    out = set()
    for f, noeuds in t.porteurs.items():
        mf = mots(f)
        for c in cles:
            if c and all(any(len(min(q, m, key=len)) >= 4 and abs(len(q) - len(m)) <= 2
                             and (q.startswith(m) or m.startswith(q)) for m in mf)
                         for q in c):
                out |= noeuds
    return sorted(out, key=lambda n: t.libelle[n])


def vers_parcours(con, table: TableNoms, metier: str) -> tuple[str, dict]:
    quoi, noeuds = table.resoudre(metier)
    if quoi == "plusieurs":
        lignes = [PLUSIEURS_FICHES.format(metier=metier)]
        for x in noeuds:
            if x in table.libelle:
                lignes.append(f"- {table.libelle[x]} : relié à ma base.")
            else:
                nom = next(v[0] for d in table.autres.values() for k, v in d.items() if k == x)
                lignes.append(f"- {nom} : pas encore relié à ma base.")
        return "\n".join([*lignes, RAPPELER]), _meta(con, [], False, candidats=[table.libelle.get(x, x) for x in noeuds])
    if quoi == "aucun":
        proches = _proches(table, metier)
        if proches:
            reste = len(proches) - MAX_CANDIDATS
            lignes = [NOM_NON_EXACT.format(metier=metier), *[f"- {table.libelle[x]}" for x in proches[:MAX_CANDIDATS]],
                      *([f"(et {reste} autres)"] if reste > 0 else []), RAPPELER]
            return "\n".join(lignes), _meta(con, [], False, candidats=[table.libelle[x] for x in proches])
        flous = difflib.get_close_matches(norme_libelle(metier), list(table.porteurs), n=5, cutoff=0.6)
        noms = list(dict.fromkeys(table.libelle[n] for f in flous for n in sorted(table.porteurs[f])))
        suite = f" Métiers proches que je connais : {noms}." if noms else ""
        return METIER_PAS_RELIE.format(metier=metier) + suite, _meta(con, [], False, candidats=noms)
    noeud = noeuds[0]
    libelle = table.libelle[noeud]
    url = con.execute("SELECT url_onisep FROM metier_lu WHERE metier = ? LIMIT 1", (noeud,)).fetchone()[0]
    niveau = _niveau(con, noeud)
    lignes = [f"Métier : {libelle}" + (f" (niveau d'accès : {niveau})" if niveau else "") + "."]
    if url:
        lignes.append(f"Fiche Onisep : {url}")
    sources, par_onisep = {SOURCE_FICHES}, False
    du_lien: set[str] = set()                  # v0.4 ter : sources du lien qui rend ce métier
    sources_etapes: set[str] = set()
    for de, lib_de, niveau_de, regle, preuve in con.execute(
            "SELECT DISTINCT de, libelle_de, niveau, regle_id, preuve FROM metier_lu WHERE metier = ? "
            "ORDER BY niveau DESC, libelle_de", (noeud,)).fetchall():
        precedentes = con.execute("SELECT de, libelle_de, type_de, source_id FROM etape_lue WHERE vers = ?",
                                  (de,)).fetchall()
        if precedentes:
            # Étape générique (M2E, doctorat) : la chaîne se lit à rebours jusqu'aux diplômes nationaux, puis s'écrit
            # dans l'ordre. v0.4 : le niveau des diplômes de départ est lu (le doctorat part de masters, pas de licences).
            chaine, cur = [(de, lib_de)], precedentes
            while cur:
                d, ld, td, src = cur[0]
                sources.add(src)
                sources_etapes.add(src)
                if td == "diplome_national":
                    niv = {con.execute("SELECT type_formation FROM noeud WHERE noeud_id = ?", (x[0],)).fetchone()[0]
                           for x in cur}
                    niv = niv.pop() if len(niv) == 1 else "diplôme"
                    chaine.insert(0, (None, f"{'un' if niv != 'licence' else 'une'} {niv} ({len(cur)} mentions de "
                                            f"{niv} de ma base y sont reliées)"))
                    break
                chaine.insert(0, (d, ld))
                cur = con.execute("SELECT de, libelle_de, type_de, source_id FROM etape_lue WHERE vers = ?",
                                  (d,)).fetchall()
            libs = [r[0] for r in con.execute(
                f"SELECT libelle FROM source WHERE source_id IN ({','.join('?' * len(sources_etapes))}) "
                "ORDER BY source_id", sorted(sources_etapes))]
            lignes.append(SOURCE_ETAPES.format(sources=" ; ".join(libs)))
            lignes.append("Accès par étapes : " + " ; puis ".join(x[1] for x in chaine) + ".")
            for et, lib_et in chaine:
                if et is None:
                    continue
                faits = [(v, src, fin) for _, fs in sorted(_faits(con, et).items()) for v, src, fin in fs]
                if faits:
                    lignes.append(f"{lib_et} :")
                    lignes += [f"  « {v} »" + (f" (disposition transitoire, jusqu'en {fin})" if fin else "")
                               + f" [{_court(con, src)}]" for v, src, fin in faits]
            m = re.match(r"\S+ : « (.*) »$", preuve or "", re.S)
            if m:
                src_lien = sources_lien(con, de, noeud)
                sources.add(src_lien)
                du_lien |= sources_etapes | {src_lien}
                lignes.append(f"Accès au métier : « {m.group(1)} » [{_court(con, src_lien)}]")
            continue
        par_onisep = par_onisep or regle == "onisep_formation_min_requise"
        if regle == "onisep_formation_min_requise":
            du_lien.add(SOURCE_FICHES)
        nb = con.execute("SELECT count(*) FROM lien_lu WHERE vers = ? AND nature = 'releve_de'", (de,)).fetchone()[0]
        ligne = f"- {niveau_de} {lib_de} : {nb} formation{'s' if nb > 1 else ''} de cette mention dans ma base"
        if niveau_de == "master":
            licences = [r[0] for r in con.execute("SELECT libelle_de FROM lien_lu WHERE vers = ? AND nature = "
                                                  "'compatible_reglementaire' ORDER BY libelle_de", (de,))]
            if licences:
                ligne += f" ; licences compatibles (liste officielle 2026) : {', '.join(licences)}"
                sources.add("annexe_compat_licence_master_2026")
        lignes.append(ligne)
    # La précision de sens ne vaut que pour un lien de l'Onisep (formation minimale requise), pas pour une étape.
    texte = "\n".join([*lignes, *([PRECISION_SENS] if par_onisep else []), SANS_SALAIRE, *_sources(con, sources)])
    return texte, _meta(con, [(noeud, libelle)], par_onisep, {noeud: du_lien},
                        {noeud} if par_onisep else set())


def sources_lien(con, de: str, vers: str) -> str:
    return con.execute("SELECT source_id FROM metier_lu WHERE de = ? AND metier = ?", (de, vers)).fetchone()[0]
