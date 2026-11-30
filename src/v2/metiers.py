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
# Couverture, lot 4 (ordre 2026-10-08-0820) : liens ajoutés par nous sur le programme national du diplôme (règle
# `programme_national_metier`, liens_metiers_ajoutes.csv, Matteo 11821) : jamais présentés comme une formation minimale.
REGLE_AJOUT = "programme_national_metier"
LIBELLE_AJOUTS = "Métiers cités par le programme national de ce diplôme (ajout relu, pas une formation minimale Onisep)"
BLOC_AJOUTS = "Cité par le programme national du diplôme (ajout relu, pas une formation minimale Onisep) :"
PRECISION_SENS = ("L'Onisep cite ce diplôme comme formation minimale pour exercer ces métiers. Ce n'est pas un relevé de "
                  "ce que font les diplômés.")
LIBELLE_APRES_MASTER = "Après un master {mention}, l'Onisep cite"
SANS_SALAIRE = "Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers."
# Couverture, lots 1 et 2 (07/10) : « seul le fil des maths » était devenu faux ; sont reliées, après relecture de Matteo,
# les licences et masters des maths et de l'informatique, et des diplômes de santé (11546, 11784).
# Texte figé d'avant la suite du rebanc, gardé pour le levier `relies_fige` : périmé depuis le lot 4 (la base relie aussi
# des BUT, des BTS et des CS). La phrase servie est `phrase_relies`, construite depuis la base.
RELIES = "les licences et masters des maths et de l'informatique, et des diplômes de santé"
PAS_RELIE = f"je n'ai pas encore relié cette formation à des métiers (sont reliés, après relecture : {RELIES})."
PAS_RELIE_MODELE = "je n'ai pas encore relié cette formation à des métiers (sont reliés, après relecture : {relies})."
# Train P2 (B225, Matteo 13739 : « aucun métier relié » n'est jamais montré tel quel à l'élève ; texte validé par Jarvis
# le 28/10, à valider par Matteo avec trois réponses rendues de la recette) : information interne et consigne au modèle.
PAS_DE_METIERS = ("Pas de métiers dans les sources de Clairière pour cette formation (information interne, à ne pas "
                  "répéter). Pour l'élève : dis ce que tu sais de la formation (ce qu'elle prépare, ses suites, sa fiche "
                  "officielle), et pour les métiers oriente-le vers la fiche Onisep de la formation ou vers un conseiller "
                  "d'orientation ; ne parle ni de base, ni de relecture, ni de « relié ».")
# R8 (contre-relecture de la PR A, 18/11) : « dis ce que tu sais [...] ses suites » invitait à citer des suites de
# mémoire, alors que l'outil suites répond « aucune suite connue » pour la même fiche (G4-13, G5 N2, DSP psup:51905).
# La consigne renvoie aux deux outils qui ont une source. Levier `metiers_r8_avant` : le texte d'avant.
PAS_DE_METIERS_SOURCE = ("Pas de métiers dans les sources de Clairière pour cette formation (information interne, à ne "
                         "pas répéter). Pour l'élève : dis ce que sa fiche dit de la formation (lire_fiche, sa fiche "
                         "officielle) et seulement les suites que l'outil suites rend, sans en ajouter de mémoire ; pour "
                         "les métiers oriente-le vers la fiche Onisep de la formation ou vers un conseiller "
                         "d'orientation ; ne parle ni de base, ni de relecture, ni de « relié ».")
# Suite du rebanc B.3 (Matteo 11894) : libellé lisible de chaque type de `metier_lu`, dans l'ordre de la phrase. Un type
# relié sans libellé fait échouer l'ouverture (`verifier_base`) plutôt que d'être tu.
LIBELLES_RELIES = {"licence": "des licences", "master": "des masters", "doctorat": "des doctorats", "but": "des BUT",
                   "bts": "des BTS", "cs": "des certificats de spécialisation", "diplome_etat": "des diplômes de santé",
                   "certificat_capacite": "des diplômes de santé", "dts": "des diplômes de santé",
                   "dcg": "le DCG",   # lot 1 éco-gestion : le diplôme de comptabilité et de gestion
                   # Train P2 (B225) : formations spécifiques du lot L4, reliées après la relecture de Matteo.
                   "efts": "des diplômes du travail social", "dn_made": "des DN MADE", "dna": "des DNA",
                   "deust": "des DEUST", "dejeps": "des DEJEPS", "titre_pro": "des titres professionnels",
                   "iep": "des IEP",
                   # Vague métiers, L3 (Matteo 15603, 17/11) : licences pro de la vague 2 reliées par la règle de niveau.
                   "licence_pro": "des licences professionnelles"}
SANS_METIER_DIRECT = "l'Onisep ne décrit pas de métier pour cette mention seule"
METIER_PAS_RELIE = ("« {metier} » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après "
                    "relecture : {relies}).")
# Train P2 (B225, même décision) : le pendant côté métier, validé par Jarvis le 28/10.
METIER_SANS_FORMATION = ("« {metier} » : ce métier n'est relié à aucune formation dans les sources de Clairière "
                         "(information interne). Pour l'élève : dis ce que la fiche métier dit de l'accès s'il y en a une, "
                         "et oriente vers la fiche Onisep du métier ou un conseiller ; ne parle pas de base.")
PLUSIEURS_FICHES = ("« {metier} » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. "
                    "Fiches :")
# Rebanc du 07/10 soir (P3 Q8.1, B11) : « dont le nom contient ces mots » était faux pour 11 des 25 candidats de
# « ingénieur », trouvés par un autre nom de leur fiche (actuaire par « ingénieur en assurances »), et le modèle l'a
# recopié ; la ligne d'un tel candidat le dit (PAR_AUTRE_NOM).
NOM_NON_EXACT = ("« {metier} » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom "
                 "de leur fiche Onisep, contient ces mots :")
PAR_AUTRE_NOM = " (par un autre nom de sa fiche Onisep)"
RAPPELER = "Rappelle metiers avec le nom exact du métier voulu."
ATTRIBUTION = "Source des métiers cités : {source}, licence {licence}."
ATTRIBUTION_ETAPES = "Source des étapes vers {metier} : {source}."
# v0.5 (contrat 14, M4) : la phrase générale de la v0.4 ter disparaît, elle était fausse (la fiche Onisep MET.85 décrit
# le concours dès la L3 et le M2E, fait voie_acces_metier). Gardée seulement pour le levier `source_generale`.
SOURCE_ETAPES_V04 = ("L'Onisep ne porte que la fiche du métier (niveau d'accès) ; ces étapes ne viennent pas de lui, et ce "
                     "n'est pas une « formation minimale » au sens de l'Onisep.")
# v0.5 (contrat 14, G1, M3, M4) : la sortie métier vers parcours se lit par blocs de source.
BLOC_ONISEP = "Selon l'Onisep, formation minimale requise pour ce métier, parmi les mentions de ma base :"
LISTE_LIMITEE = ("Liste limitée aux formations de ma base déjà reliées ; la fiche Onisep cite d'autres "
                 "formations (voir sa voie d'accès ci-dessous).")
LISTE_LIMITEE_SANS_VOIE = ("Liste limitée aux formations de ma base déjà reliées ; la fiche Onisep peut citer "
                           "d'autres formations.")
BLOC_COMPAT = ("Selon le MESR (arrêté du 29/06/2026, liste officielle de compatibilité licence vers master ; ce n'est pas "
               "l'Onisep), licences compatibles avec chacun de ces masters :")
BLOC_VOIE = ("Voie d'accès décrite par la fiche Onisep (texte de la fiche, ce n'est pas une liste de formations "
             "minimales) :")
SUITES_PAR_SOURCE = ("Masters compatibles avec cette licence (liste officielle du MESR, arrêté du 29/06/2026) et, pour "
                     "chacun, les métiers que l'Onisep cite :")
# v0.5 (contrat 14, M1, décision de Matteo 11579) : la physique-chimie aura sa propre voie (chantier sciences).
# B15 (ordre 2026-10-08-0820) : la section NSI du CAPES, dont la clé est le dernier segment de son étape
# (`etape:capes_externe:numerique_sciences_informatiques`, `_discipline_etape`).
DISCIPLINES = {"mathematiques": ("MATH",), "physique-chimie": ("PHYSIQUE", "CHIMIE"),
               "numerique_sciences_informatiques": ("INFORMATI",)}
DISCIPLINES_LIBELLE = {"mathematiques": "des mathématiques", "physique-chimie": "de la physique-chimie",
                       "numerique_sciences_informatiques": "du numérique et des sciences informatiques"}
VOIE_NON_RELIEE = ("La fiche Onisep « {metier} » couvre plusieurs disciplines. Ma base ne relie que la voie {reliee} "
                   "(sa section du concours) ; celle {autre} (sa propre section du concours) n'est pas encore reliée, "
                   "je ne la décris pas.")
VOIE_PARTIELLE = ("Voie reliée : celle {reliee} seulement ; celle {autre} (sa propre section du concours) n'est pas encore "
                  "reliée.")
# v0.5 (contrat 14, M2 ; contrat 5.2).
MISE_EN_GARDE_CONCOURS = "Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques."
MISE_EN_GARDE_AUTRE = "Une licence {mention} n'y prépare pas à elle seule."
# B15 : la même mise en garde pour la section NSI (texte à relire par Matteo, RELECTURE-b15.md).
MISE_EN_GARDE_SECTION = {"numerique_sciences_informatiques": "Le concours demande une licence (bac+3) ; la section "
                         "numérique et sciences informatiques évalue cette discipline."}
# v0.5 (contrat 14, M7) : public de la disposition transitoire, tiré du fait (« étudiants en cours de master »).
TRANSITION_PUBLIC = ("Cette disposition transitoire ne concerne que les candidats déjà en master pendant ces sessions ; un "
                     "lycéen ou un étudiant de licence passera le concours à bac+3.")
TRANSITION_CONCERNE = "D'après ton niveau ({niveau}), elle peut te concerner."
TRANSITION_PAS_CONCERNE = "D'après ton niveau ({niveau}), elle ne te concernera pas."
NIVEAUX_EN_MASTER = ("bac+4", "bac+5")
# v0.5 (contrat 14, G4) : les marques de source sont celles de `verificateur._MARQUES_V05`, cherchées dans la portée de
# la phrase qui nomme le métier, affirmatives seulement.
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
    # Vague métiers (ordre 2026-11-16-2350) : la table couvre tous les noeuds métier (une fiche Onisep chacun) ;
    # `relies` garde ceux qu'un lien relu rend (`metier_lu`). Le lexique de C5 reste borné à `relies` (B450).
    relies: set[str] | None = None

    def est_relie(self, noeud: str) -> bool:
        """Un lien relu rend ce métier. Table construite sans `relies` (tests, tables d'avant la vague) : tous ses
        métiers le sont, comme avant."""
        return self.relies is None or noeud in self.relies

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
    phrase_relies(con)


def phrase_relies(con: sqlite3.Connection) -> str:
    """Ce que la base relie, par type de formation (suite du rebanc B.3). Mesure du rebanc du 08/10 : le texte figé ne
    nommait ni les BUT, ni les BTS, ni les CS, et P3 M1.1 l'a recopié (fausse absence). Levier `relies_fige`.
    B270 (29/10) : une étape sans type de formation (le concours du CRPE, B201, relié au métier) n'est pas un type de
    formation et n'entre pas dans la phrase ; une formation sans type reste refusée."""
    if _sabotage() == "relies_fige":
        return RELIES
    types = [r[0] for r in con.execute(
        "SELECT DISTINCT n.type_formation FROM metier_lu m JOIN noeud n ON n.noeud_id = m.de "
        "WHERE NOT (n.type_noeud = 'etape' AND n.type_formation IS NULL)")]
    sans = sorted(t for t in types if t not in LIBELLES_RELIES)
    if sans:
        raise ValueError(f"types reliés sans libellé ({sans}) : ajouter leur libellé à LIBELLES_RELIES")
    noms = list(dict.fromkeys(v for k, v in LIBELLES_RELIES.items() if k in types))
    return noms[0] if len(noms) == 1 else f"{', '.join(noms[:-1])} et {noms[-1]}"


def pas_relie(con: sqlite3.Connection) -> str:
    """Train P2 (B225) : le texte interne, sans la liste de ce que la base relie (« sont reliés, après relecture : »,
    jargon de base) ; le libellé de chaque type relié reste vérifié par `phrase_relies`."""
    phrase_relies(con)
    return PAS_DE_METIERS if _sabotage() == "metiers_r8_avant" else PAS_DE_METIERS_SOURCE


def table_noms(con: sqlite3.Connection) -> TableNoms:
    """Table des noms des métiers relus. Sabotage `noms_libelles_seuls` : la table d'avant le 05/10 (libellés de la
    fiche seulement, sans synonyme, parenthèse ni marque de féminin retirées) ; C5 redevient aveugle à « data
    scientist »."""
    t = TableNoms()
    t.relies = {m for (m,) in con.execute("SELECT DISTINCT metier FROM metier_lu")}
    if _sabotage() == "noms_relies_seuls":       # la table d'avant la vague métiers : les seuls métiers reliés
        rangs = con.execute("SELECT DISTINCT n.noeud_id, n.libelle, n.attributs_json FROM metier_lu lu JOIN noeud n "
                            "ON n.noeud_id = lu.metier ORDER BY n.noeud_id").fetchall()
    else:
        rangs = con.execute("SELECT noeud_id, libelle, attributs_json FROM noeud WHERE type_noeud = 'metier' "
                            "ORDER BY noeud_id").fetchall()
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
    exclues = set() if _sabotage() == "pluriels_et_formes" else set(formes_exclues())    # v0.5, M5
    for f in t.porteurs:
        if f in exclues:
            continue
        quoi, noeuds = _resoudre_forme(t, f)
        if quoi == "un" and t.est_relie(noeuds[0]):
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


def _metiers_de(con, mention: str, ajouts: bool = False) -> list[tuple[str, str]]:
    """Métiers lus depuis un noeud ; `ajouts` : les seuls liens ajoutés sur un programme national (lot 4), sinon tous
    les autres (formation minimale Onisep, étape)."""
    return [tuple(r) for r in con.execute(
        "SELECT metier, libelle_metier FROM metier_lu WHERE de = ? AND (regle_id = ?) = ? ORDER BY libelle_metier",
        (mention, REGLE_AJOUT, ajouts))]


def disciplines(nom: str | None) -> set[str]:
    """v0.5 (M1, décision de Matteo 11579) : disciplines qu'un nom porte (« enseignante en physique-chimie » :
    physique-chimie ; le libellé Onisep de MET.85 : les deux)."""
    mots = norme_libelle(nom).split()
    return {d for d, prefixes in DISCIPLINES.items() if any(m.startswith(p) for m in mots for p in prefixes)}


def _libelles(discs: set[str]) -> str:
    return " et ".join(DISCIPLINES_LIBELLE[d] for d in sorted(discs))


def _discipline_etape(noeud: str) -> str | None:
    """Discipline d'une étape générique, lue dans son identifiant (`etape:capes_externe:mathematiques`)."""
    return noeud.rsplit(":", 1)[-1] if noeud.startswith("etape:") and noeud.rsplit(":", 1)[-1] in DISCIPLINES else None


def mention_normee(libelle: str | None) -> str:
    """Mention normée d'un diplôme pour C5 (lexique et couples rendus, même fonction des deux côtés). Lot 4 : le libellé
    d'un BUT (« BUT science des données parcours ... ») ou d'un BTS à option (« BTS services ... option A ... ») porte
    le mot du niveau ; il est retiré, avec l'option, pour que « un BUT Science des données » se lise comme un BUT de
    mention SCIENCE DES DONNEES. Mesure du 08/10 (tests/test_metiers_v05.py, G3 cas 2) : sans ça, la forme « BUT
    SCIENCE DES DONNEES » masquait la mention et C5 ne voyait plus le couple. Les BTS de santé, sans option, ne changent
    pas (non-régression du lot 2)."""
    n = norme_libelle(libelle)
    if n.startswith("BUT "):
        return n[4:]
    if n.startswith("BTS ") and " OPTION " in n:
        return n[4:].split(" OPTION ")[0]
    return n


def _couple(niveau: str, libelle: str, source: str, via: str | None = None, minimale: bool = False) -> dict:
    return {"niveau": niveau, "mention": mention_normee(libelle), "libelle": libelle, "source": source, "via": via,
            "minimale": minimale}


def _guillemets(libelles: list[str]) -> str:
    """G1 : des libellés qui portent eux-mêmes une virgule (« Economie, mathématiques ») ne se séparent pas par « , »."""
    return " ; ".join(f"« {x} »" for x in libelles)


def _mise_en_garde(mention_libelle: str, etape: str = "etape:capes_externe:mathematiques") -> str:
    """M2 (contrat 5.2) : le concours demande une licence ; la section évalue sa discipline (B15 : celle de l'étape)."""
    if _sabotage() == "sans_mise_en_garde":
        return ""
    disc = _discipline_etape(etape) or "mathematiques"
    ligne = MISE_EN_GARDE_SECTION.get(disc, MISE_EN_GARDE_CONCOURS)
    if disc not in disciplines(mention_libelle):
        ligne += " " + MISE_EN_GARDE_AUTRE.format(mention=mention_libelle)
    return ligne


def _ordre_etapes(etapes: list, libelle_depart: str) -> list:
    """B15 : l'étape de la discipline du diplôme d'abord (licence Informatique : CAPES NSI, puis CAPES de mathématiques),
    sinon l'ordre des identifiants. Chaque élément est une ligne dont le premier champ est l'étape."""
    discs = disciplines(libelle_depart)
    return sorted(etapes, key=lambda r: ((d := _discipline_etape(r[0])) is not None and d not in discs, r[0]))


def _etapes(con, depart: str, deja: set[str], niveau_depart: str, libelle_depart: str) -> tuple[
        list[str], list[tuple[str, str]], dict[str, set[str]], dict[str, list[dict]], dict[str, dict[str, list[str]]]]:
    """Chaîne des étapes génériques depuis un noeud (licence -> concours -> M2E -> métier ; master -> doctorat ->
    métier), par leurs noms, chaque ligne avec sa source (v0.5, M4). Les extraits officiels de chaque étape sont rendus
    par le sens métier vers parcours (v0.4). Rend (lignes, métiers atteints, sources de chaque métier atteint, couples
    rendus par métier, textes de chaque source par métier)."""
    lignes, metiers, sources, couples, textes = [], [], {}, {}, {}
    for vers, lib in _ordre_etapes(con.execute("SELECT vers, libelle_vers FROM etape_lue WHERE de = ? ORDER BY vers",
                                               (depart,)).fetchall(), libelle_depart):
        if vers in deja:
            continue
        chaine, cur, noeuds = [lib], vers, [vers]
        deja.add(vers)
        vues = {r[0] for r in con.execute("SELECT source_id FROM etape_lue WHERE vers = ?", (vers,))}
        atteints = []
        while True:
            for m, lm in _metiers_de(con, cur):
                metiers.append((m, lm))
                atteints.append(m)
                discs = {_discipline_etape(n) for n in noeuds} - {None}
                reste = disciplines(lm) - discs
                suffixe = (f" (voie reliée : celle {_libelles(discs)} seulement)"
                           if discs and reste and _sabotage() != "voie_toutes_disciplines" else "")
                chaine.append(f"métier : {lm}{suffixe}")
                sources.setdefault(m, set()).update(vues | {sources_lien(con, cur, m)})
            suite = con.execute("SELECT vers, libelle_vers FROM etape_lue WHERE de = ? ORDER BY vers LIMIT 1",
                                (cur,)).fetchone()
            if not suite or suite[0] in deja:
                break
            deja.add(suite[0])
            chaine.append(suite[1])
            noeuds.append(suite[0])
            vues |= {r[0] for r in con.execute("SELECT source_id FROM etape_lue WHERE de = ? AND vers = ?",
                                               (cur, suite[0]))}
            cur = suite[0]
        libs = [_court(con, s) for s in sorted(vues)]      # le libellé complet est sur la ligne « Source : »
        lignes.append(f"Étape possible (selon {' ; '.join(libs)}) : " + " ; puis ".join(chaine) + ".")
        if vers.startswith("etape:capes_externe:"):
            garde = _mise_en_garde(libelle_depart, vers)
            if garde:
                lignes.append(garde)
        for m in atteints:
            # Les étapes sont ce que disent les sources des étapes ; la source du dernier lien (la fiche Onisep pour
            # le doctorat vers MET.880) ne dit ici rien d'autre que le nom du métier (contrat 14.1, M4).
            for src in vues:
                textes.setdefault(m, {}).setdefault(src, []).append(" ; ".join(chaine))
            couples.setdefault(m, []).append(_couple(niveau_depart, libelle_depart, sorted(vues)[0], via=chaine[0]))
    if lignes:
        lignes.append("Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.")
    return lignes, metiers, sources, couples, textes


def _sources(con, ids: set[str]) -> list[str]:
    return [f"Source : {lib}, licence {lic}." for lib, lic in con.execute(
        f"SELECT libelle, licence FROM source WHERE source_id IN ({','.join('?' * len(ids))}) ORDER BY source_id",
        sorted(ids))] if ids else []


def attribution(con) -> str:
    lib, lic = con.execute("SELECT libelle, licence FROM source WHERE source_id = ?", (SOURCE_FICHES,)).fetchone()
    return ATTRIBUTION.format(source=lib, licence=lic)


def _meta(con, metiers: list[tuple[str, str]], sens: bool, sources: dict[str, set[str]] | None = None,
          minimale: set[str] | None = None, couples: dict[str, list[dict]] | None = None,
          textes: dict[str, dict[str, list[str]]] | None = None, mentions_master: list[str] | None = None,
          **autres) -> dict:
    """v0.4 ter (Matteo 11567) : l'attribution suit la source réelle du lien rendu.
    - `sources_metiers` : métier -> sources de son lien (Onisep pour une formation minimale requise ; ministère, arrêté
      ou fiche Onisep pour un métier atteint par une étape relue) ;
    - `minimale` : les métiers rendus par un lien de l'Onisep (formation minimale requise), seuls à porter ce sens ;
    - `attributions` : ligne à reprendre par source (et par métier pour une étape), telle quelle, si la réponse l'omet ;
    - `sens` : la phrase de sens, seulement si un lien de l'Onisep a été rendu.
    v0.5 (contrat 14, G1, G2, M4) :
    - `couples` : métier -> diplômes rendus pour lui (niveau, mention normée, libellé, source, intermédiaire, minimale) ;
    - `niveaux` : métier -> niveau d'accès rendu (fiche Onisep) ;
    - `textes_source` : métier -> source -> textes rendus sous cette source (ce que chaque source dit, M4) ;
    - `mentions_master` : masters rendus, que C4 tient pour adossés (G2)."""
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
    niveaux = {m: n for m in ids if (n := _niveau(con, m))}
    return {"nb": len(ids), "metiers": list(dict.fromkeys(l for _, l in metiers)), "metiers_ids": ids,
            "sources_metiers": sources, "minimale": [m for m in ids if m in (minimale or set())],
            "attributions": lignes, "sens": [PRECISION_SENS] if ids and sens else [],
            "couples": {m: v for m, v in (couples or {}).items() if m in ids}, "niveaux": niveaux,
            "textes_source": {m: {s: " ".join(t) for s, t in v.items()} for m, v in (textes or {}).items() if m in ids},
            "mentions_master": sorted(set(mentions_master or [])), **autres}


# Couverture, lot 2 (ordre 2026-10-07-1611) : diplômes de santé, dont le libellé (celui de la formation Onisep) porte
# déjà le type (« diplôme d'État d'infirmier », « BTS diététique et nutrition »).
NIVEAUX_SANTE = ("diplome_etat", "certificat_capacite", "dts", "bts")
# Lot 4 : niveaux dont le libellé du noeud porte déjà le diplôme (« BTS ... », « BUT ... parcours ... »).
# Contrôle ciblé de la PR A (18/11) : types dont le libellé de nœud est la mention seule (« Droit », « Actuariat »).
# Mesure du 18/11 sur la base du train 1 (0cf2d76283bc), nœuds qui ont des métiers ou des étapes : licence 54 et master
# 198 libellés sans leur type ; tous les autres types en portent un (« BTS ... », « DN MADE ... », « Doctorat en ... »)
# ou n'en ont pas de lisible (titre_pro : « assistant de direction (Pigier) »).
TYPE_DEVANT_LA_MENTION = {"licence": "Licence", "master": "Master"}
NIVEAUX_DIPLOMES = (*NIVEAUX_SANTE, "but", "cs", "dcg", "licence_pro")  # B16 : le libellé d'un CS dit déjà son type (« CS cybersécurité ») ;
# lot 1 éco-gestion : celui du DCG aussi (« diplôme de comptabilité et de gestion »)


def niveau_lisible(niveau: str | None, libelle: str) -> str:
    """« licence « X » » ou « master « X » » ; pour un diplôme de santé, son libellé seul (il dit déjà son type)."""
    return f"« {libelle} »" if niveau in NIVEAUX_DIPLOMES else f"{niveau} « {libelle} »"


def _sante_demandee(con, mention: str) -> tuple[str, str] | None:
    """Un diplôme de santé demandé par son libellé exact (normé), ou None."""
    demande = norme_libelle(mention)
    trouves = [(k, lib) for k, lib, niv in con.execute(
        f"SELECT noeud_id, libelle, type_formation FROM noeud WHERE type_noeud = 'diplome_national' AND type_formation "
        f"IN ({', '.join('?' * len(NIVEAUX_SANTE))})", NIVEAUX_SANTE) if norme_libelle(lib) == demande]
    return trouves[0] if len(trouves) == 1 else None


# T3, lot ménage (go de Matteo 11956) : mots de niveau retirés avant de comparer une demande aux diplômes reliés.
_NIVEAUX_DEMANDE = {"BTS", "BUT", "LICENCE", "MASTER", "DOCTORAT", "CS", "DIPLOME", "CPGE"}
_PREFIXE_NIVEAU = {"licence": "licence", "master": "master", "doctorat": "doctorat"}
PROCHES_MAX = 5


def diplomes_proches(con, mention: str) -> list[str]:
    """Diplômes reliés (`metier_lu`) qui partagent un mot plein avec une demande refusée, au plus 5, rangés par nombre de
    mots partagés puis par libellé, chacun avec son niveau. Mesure du 09/10 (docs/couverture/menage/
    MESURE-t3-b33-b34-m3.md) : le refus générique ne nommait rien ; « BTS cybersécurité » et « BTS services numériques
    aux organisations » le recevaient sans que le BTS CIEL ni le CS soient nommés (test d'accès de B26)."""
    mots = set(_mots_lot4(mention)) - _NIVEAUX_DEMANDE
    if not mots:
        return []
    scores = []
    for typ, lib in con.execute("SELECT DISTINCT n.type_formation, n.libelle FROM noeud n WHERE n.type_noeud = "
                                "'diplome_national' AND n.noeud_id IN (SELECT de FROM metier_lu)"):
        commun = len(mots & (set(_mots_lot4(lib)) - _NIVEAUX_DEMANDE))
        if commun:
            pre = _PREFIXE_NIVEAU.get(typ)
            nom = f"{pre} {lib}" if pre and not lib.lower().startswith(pre) else lib
            if typ == "cs" and _sabotage() != "cs_sans_acces":
                # B36 (lot prépas, D9) : un CS proposé comme proche dit ce qu'il est et son niveau de sortie. Mesure du
                # 09/10 (prepas/mesures/mesure_b36.json) : en E2 p2, la liste des proches faisait entrer « CS
                # cybersécurité » sans son niveau, et le modèle l'a placé après un BTS.
                noeud = con.execute("SELECT noeud_id FROM noeud WHERE type_noeud = 'diplome_national' AND libelle = ? "
                                    "AND type_formation = 'cs'", (lib,)).fetchone()
                nom += _ce_qu_est(con, noeud[0]) if noeud else ""
            scores.append((-commun, nom))
    return [nom for _, nom in sorted(set(scores))][:PROCHES_MAX]


def _mention_demandee(con, mention: str | None) -> tuple[str, str]:
    """Clé `dn:` et libellé d'une mention demandée avec son niveau. v0.5 (mineur, audit C m5) : « d' » accepté, et un
    sigle calculé (initiales des mots pleins : MIASHS) désigne sa mention s'il n'en désigne qu'une. Couverture, lot 2 :
    un diplôme de santé se demande par son libellé (« BTS diététique et nutrition »)."""
    lp = re.match(r"\s*licences?\s+pro(?:fessionnelles?)?\s+(?:mention\s+|en\s+|de\s+|d['’]\s*)?(.+)$", mention or "",
                  re.I)
    if lp and _sabotage() != "lp_mention_ignoree":
        # Vague métiers (B451) : une licence pro de la vague 2 se demande par « licence pro (mention) X ».
        cle = f"dn:lp:{norme_libelle(lp.group(1))}"
        trouve = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ? AND type_noeud = 'diplome_national'",
                             (cle,)).fetchone()
        if trouve:
            return cle, trouve[0]
        connues = {r[0]: r[1] for r in con.execute(
            "SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national' AND noeud_id LIKE 'dn:lp:%'")}
        # Contre-passe de la relecture du 17/11 : « licence pro aménagement paysager » désigne la SEULE licence pro dont la
        # mention normée commence par ces mots entiers (« AMENAGEMENT PAYSAGER CONCEPTION GESTION ENTRETIEN »). Clé
        # fermée : début exact sur des mots entiers, un seul diplôme ; plusieurs, ou aucun, et la demande est refusée.
        if _sabotage() != "lp_prefixe_ignore":
            debut = cle + " "
            par_debut = [k for k in connues if k.startswith(debut)]
            if len(par_debut) == 1:
                return par_debut[0], connues[par_debut[0]]
            if len(par_debut) > 1:
                raise bc.FiltreInvalide(f"mention {mention!r} : plusieurs licences pro commencent ainsi, précise : "
                                        f"{sorted(connues[k] for k in par_debut)}")
        proches = difflib.get_close_matches(cle, list(connues), n=5, cutoff=0.6)
        raise bc.FiltreInvalide(f"mention {mention!r} inconnue de ma base ; licences pro proches : "
                                f"{[connues[p] for p in proches]}")
    m = re.match(r"\s*(licence|master)s?\s+(?:mention\s+|en\s+|de\s+|d['’]\s*)?(.+)$", mention or "", re.I)
    if not m:
        sante = _sante_demandee(con, mention or "")
        if sante:
            return sante
        exact = _libelle_exact(con, mention or "")
        if exact:
            return exact
        refus = ("précise le niveau et la mention, ex. « master Actuariat » ou « licence Mathématiques », ou le diplôme "
                 "de santé, ex. « BTS diététique et nutrition »")
        if _sabotage() == "refus_generique":
            raise bc.FiltreInvalide(refus)
        proches = diplomes_proches(con, mention or "")
        raise bc.FiltreInvalide(f"{refus} ; diplômes proches dans ma base : {proches}" if proches
                                else f"{refus} ; {pas_relie(con)}")
    niveau, cle = m.group(1).lower(), f"dn:{m.group(1).lower()}:{norme_libelle(m.group(2))}"
    connues = {r[0]: r[1] for r in con.execute(
        "SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national' AND noeud_id LIKE ?",
        (f"dn:{niveau}:%",))}
    if cle not in connues:
        demande = norme_libelle(m.group(2)).replace(" ", "")
        par_sigle = [k for k, lib in connues.items() if sigle(lib) == demande and len(demande) >= 3]
        if len(par_sigle) == 1:
            return par_sigle[0], f"{niveau} {connues[par_sigle[0]]}"
        if len(par_sigle) > 1:
            raise bc.FiltreInvalide(f"sigle {m.group(2)!r} porté par plusieurs mentions : "
                                    f"{sorted(connues[k] for k in par_sigle)}")
        proches = difflib.get_close_matches(cle, list(connues), n=5, cutoff=0.6)
        raise bc.FiltreInvalide(f"mention {mention!r} inconnue de ma base ; mentions proches : "
                                f"{[connues[p] for p in proches]}")
    return cle, f"{niveau} {connues[cle]}"


TYPES_LIBELLE_EXACT = ("dejeps", "deust", "dn_made", "dna", "efts", "titre_pro", "iep")


def _libelle_exact(con, mention: str) -> tuple[str, str] | None:
    """Relecture du 17/11 : un diplôme demandé par son libellé exact (« DEUST métiers des bibliothèques et de la
    documentation », « DN MADE mention animation ») est trouvé, par égalité du libellé normé d'un seul noeud
    `diplome_national`. Mesure du 17/11 (docs/metiers/vm/mesures/test_acces_diplomes.py) : 6 types sur 16 (DEJEPS,
    DEUST, DN MADE, DNA, EFTS, titres pro) refusés par leur propre libellé avant. Clé fermée : égalité, jamais
    ressemblance ; un libellé porté par deux noeuds n'est pas tranché. Levier `libelle_exact_ignore`.
    Bornée aux types sans lecteur dédié (`TYPES_LIBELLE_EXACT`) : le CS, le BTS, le BUT et les diplômes de santé ont leurs
    règles (B16, B1 : « cs cybersécurité » en minuscules n'est pas un CS, test_b1_sigle_en_minuscules ; la comparaison
    normée ignore la casse et l'aurait rendu)."""
    if _sabotage() == "libelle_exact_ignore":
        return None
    cle = norme_libelle(mention)
    trouves = [(n, lib) for n, lib, typ in con.execute(
        "SELECT noeud_id, libelle, type_formation FROM noeud WHERE type_noeud = 'diplome_national'")
        if typ in TYPES_LIBELLE_EXACT and norme_libelle(lib) == cle]
    return trouves[0] if len(trouves) == 1 else None


def _norme_lot4(texte: str) -> str:
    """Pas `norme_libelle` : elle coupe tout ce qui suit « parcours » (mesure du 08/10 : « BUT SD parcours ... » perdait
    son parcours)."""
    from src.collect.correspondance_lot4 import norme
    return norme(texte)


def _mots_lot4(texte: str) -> tuple[str, ...]:
    return tuple(w for w in _norme_lot4(texte).split() if w not in _VIDES)


def _lot4_demande(con, mention: str) -> tuple[list[str], str] | None:
    """Couverture, lot 4 (correctif 2 du rebanc, Matteo 11831) : une option ou un parcours de BTS ou de BUT du lot 4
    nommé dans la demande (règle : docs/couverture/lot4/CRITERE-correctif-mentions.md). Le diplôme, en tête : niveau, puis
    le nom de la spécialité en entier, ou son sigle (initiales des mots pleins, ou majuscules de la filière Parcoursup :
    « ELectronique » donne le EL de CIEL). Le reste, facultatif, après « option » ou « parcours » ou directement : la
    lettre, ou les mots en entier, de l'option ou du parcours. Sans reste : toutes. Reste inconnu ou partiel : refus avec
    la liste. None si la demande ne commence pas par une spécialité du lot 4."""
    m = re.match(r"\s*(BTS|BUT)\s+(.+)$", mention or "", re.I)
    if not m:
        return None
    niveau = m.group(1).lower()
    noeuds = []
    for noeud, lib, attributs in con.execute(
            "SELECT noeud_id, libelle, attributs_json FROM noeud WHERE type_noeud = 'diplome_national' AND noeud_id "
            "LIKE ? AND json_extract(attributs_json, '$.parcours') IS NOT NULL ORDER BY noeud_id", (f"dn:{niveau}:%",)):
        parcours = json.loads(attributs)["parcours"]
        spe = re.split(r"\s+(?:option|parcours)\s+", re.sub(r"^\s*(?:BTS|BUT)\s+", "", lib, flags=re.I), maxsplit=1)[0]
        lettre = re.match(r"([A-Z])\s+(.*)$", parcours)
        preuve = (con.execute("SELECT preuve FROM lien_lu WHERE vers = ? AND nature = 'releve_de' LIMIT 1", (noeud,))
                  .fetchone() or [""])[0]
        filiere = re.search(r"filière Parcoursup « ([^»]*?)(?: - Option[^»]*)? »", preuve or "")
        sigles = {sigle(spe)} | ({"".join(re.findall(r"[A-Z]+", filiere.group(1)))} if filiere else set())
        noeuds.append({"noeud": noeud, "libelle": lib, "spe": spe, "lettre": lettre.group(1) if lettre else None,
                       "mots": _mots_lot4(lettre.group(2) if lettre else parcours),
                       "sigles": {x for x in sigles if len(x) >= 2}})
    jetons = _norme_lot4(m.group(2)).split()
    du, reste = [], []
    for k in range(len(jetons), 0, -1):          # la plus longue tête de la demande qui nomme une spécialité
        tete = jetons[:k]
        du = [x for x in noeuds if tuple(w for w in tete if w not in _VIDES) == _mots_lot4(x["spe"])
              or "".join(tete) in x["sigles"]]
        if du:
            reste = jetons[k:]
            break
    if not du:
        return None
    nom = f"{m.group(1).upper()} {du[0]['spe']}"
    if reste[:1] in (["OPTION"], ["PARCOURS"]):
        reste = reste[1:]
    if not reste or _sabotage() == "lot4_option_ignoree":
        return [x["noeud"] for x in du], nom
    lettre = reste[0] if len(reste[0]) == 1 else None
    mots = tuple(w for w in (reste[1:] if lettre else reste) if w not in _VIDES)
    choisis = [x for x in du if (lettre is None or x["lettre"] == lettre) and (not mots or mots == x["mots"])]
    if len(choisis) != 1:
        raise bc.FiltreInvalide(f"« {mention.strip()} » ne nomme aucune option ni aucun parcours de {nom} dans ma base ; "
                                f"ses options et parcours : {[x['libelle'] for x in du]}")
    return [choisis[0]["noeud"]], choisis[0]["libelle"]


_CS_TETE = re.compile(r"\s*(?:(?i:certificats?\s+de\s+sp[ée]cialisation)|CS)\b(.*)$")


def cs_demande(con, mention: str) -> tuple[list[str], str] | None:
    """Suite du rebanc B16 (Matteo 11894, CRITERE-suite-rebanc.md, B.1) : un certificat de spécialisation nommé
    (« certificat de spécialisation X » ou le sigle « CS X », en capitales). Le reste nomme le noeud `dn:cs:` en entier,
    mêmes mots, mots vides retirés, sans correspondance approchée. Sans reste : tous. Reste inconnu : refus qui les
    liste. None si la demande ne commence pas ainsi. Mesure du rebanc du 08/10 : la mention était refusée (T54) et les
    métiers des CS n'étaient atteints que par l'identifiant de la fiche."""
    m = _CS_TETE.match(mention or "")
    if not m or _sabotage() == "cs_mention_ignoree":
        return None
    noeuds = [(k, lib) for k, lib in con.execute(
        "SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national' AND type_formation = 'cs' "
        "ORDER BY noeud_id")]
    reste = tuple(w for w in _mots_lot4(m.group(1)) if w != "CS")
    if not reste:
        return [k for k, _ in noeuds], "certificats de spécialisation"
    choisis = [(k, lib) for k, lib in noeuds if _mots_lot4(re.sub(r"^\s*CS\s+", "", lib)) == reste]
    if len(choisis) != 1:
        raise bc.FiltreInvalide(f"« {mention.strip()} » ne nomme aucun certificat de spécialisation de ma base ; "
                                f"ceux de ma base : {[lib for _, lib in noeuds]}")
    return [choisis[0][0]], choisis[0][1]


_DCG_TETE = re.compile(r"\s*(?:DCG|(?i:dipl[ôo]me\s+de\s+comptabilit[ée]\s+et\s+de\s+gestion))\s*$")


def dcg_demande(con, mention: str) -> tuple[list[str], str] | None:
    """Lot 1 éco-gestion (ordre 2026-10-22-1450) : le DCG nommé par son sigle ou son nom (noeud `dn:dcg:`, table du
    lot 4). Mesure du test d'accès du 22/10 : « DCG » recevait le refus « précise le niveau et la mention »."""
    if not _DCG_TETE.match(mention or "") or _sabotage() == "dcg_mention_ignoree":
        return None
    noeuds = [(k, lib) for k, lib in con.execute(
        "SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national' AND type_formation = 'dcg'")]
    return ([k for k, _ in noeuds], noeuds[0][1]) if len(noeuds) == 1 else None


_SIGLE_TETE = re.compile(r"\s*(BTSA?|BUT)\s+([A-Za-z0-9]{2,9})\s*$")


def sigle_deplie(mention: str | None) -> str | None:
    """B194 (train P1, ordre 2026-10-27-1915) : « BTS MCO » devient « BTS management commercial operationnel » par la
    table relue `sigles.json`, si le sigle n'y a qu'une lecture autre que lui-même ; None sinon. Mesure du 27/10 (tests
    d'accès L1 et L3 sur la base L3) : `metiers` refusait « BTS MCO » (« précise le niveau et la mention ») et rendait
    les métiers de « BTS management commercial opérationnel »."""
    m = _SIGLE_TETE.match(mention or "")
    if not m or _sabotage() == "sigle_metiers_ignore":
        return None
    from src.v2.outils import SIGLES, normaliser
    cle = normaliser(m.group(2))
    lectures = [x for x in SIGLES.get(cle, []) if x != cle]
    niveau = "BUT" if m.group(1).upper() == "BUT" else "BTS"
    return f"{niveau} {lectures[0]}" if len(lectures) == 1 else None


def _mentions_demandees(con, mention: str | None) -> tuple[list[str], str]:
    """Noeuds demandés par une mention : un certificat de spécialisation, le DCG, une option, un parcours ou tout un
    diplôme du lot 4, sinon `_mention_demandee`."""
    mention = sigle_deplie(mention) or mention
    cs = cs_demande(con, mention or "")
    if cs:
        return cs
    dcg = dcg_demande(con, mention or "")
    if dcg:
        return dcg
    lot4 = _lot4_demande(con, mention or "")
    if lot4:
        return lot4
    cle, quoi = _mention_demandee(con, mention)
    return [cle], quoi


def sigle(libelle: str) -> str:
    """Initiales des mots pleins d'un libellé de mention (« Mathématiques et informatique appliquées aux sciences
    humaines et sociales » : MIASHS)."""
    s = re.sub(r"\s+-\s+.*$", "", libelle or "")        # « ... sociales - MIASHS » : la partie après le tiret est le sigle
    return "".join(w[0] for w in norme_libelle(s).split() if w not in _VIDES and not w.isdigit())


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
        mentions, quoi = _mentions_demandees(con, mention)
    lignes, metiers, sources, deja, sens = [], [], set(), set(), False
    par_metier: dict[str, set[str]] = {}       # v0.4 ter : sources du lien qui rend chaque métier
    minimale: set[str] = set()
    couples: dict[str, list[dict]] = {}
    textes: dict[str, dict[str, list[str]]] = {}
    masters: list[str] = []
    for men in mentions:
        lib = con.execute("SELECT libelle, type_formation FROM noeud WHERE noeud_id = ?", (men,)).fetchone()
        directs = _metiers_de(con, men)
        ajouts = _metiers_de(con, men, ajouts=True)
        suites = []
        if men.startswith("dn:licence:"):
            suites = [r[0] for r in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = "
                                                "'compatible_reglementaire' ORDER BY vers", (men,))]
        etapes, metiers_etapes, sources_etapes, couples_etapes, textes_etapes = _etapes(con, men, deja, lib[1], lib[0])
        if not directs and not ajouts and not etapes and not any(_metiers_de(con, s) for s in suites):
            continue
        lignes.append(f"{lib[1].capitalize()} {lib[0]} :")
        if lib[1] == "master":
            masters.append(lib[0])
        if directs:
            lignes += [f"{LIBELLE_METIERS} :", *[_ligne_metier(con, *d) for d in directs], PRECISION_SENS]
            metiers += directs
            sources.add(SOURCE_FICHES)
            sens = True
            for d in directs:
                par_metier.setdefault(d[0], set()).add(SOURCE_FICHES)
                minimale.add(d[0])
                couples.setdefault(d[0], []).append(_couple(lib[1], lib[0], SOURCE_FICHES, minimale=True))
                textes.setdefault(d[0], {}).setdefault(SOURCE_FICHES, []).append(f"{lib[1]} {lib[0]}")
        else:
            lignes.append(f"{SANS_METIER_DIRECT}.")
        if ajouts:
            lignes += [f"{LIBELLE_AJOUTS} :", *[_ligne_metier(con, *d) for d in ajouts]]
            metiers += ajouts
            for d in ajouts:
                src = sources_lien(con, men, d[0])
                sources.add(src)
                par_metier.setdefault(d[0], set()).add(src)
                couples.setdefault(d[0], []).append(_couple(lib[1], lib[0], src))
                textes.setdefault(d[0], {}).setdefault(src, []).append(f"{lib[0]}")
        avec_metiers = [(s, ms) for s in suites if (ms := _metiers_de(con, s))]
        if avec_metiers:
            lignes.append(SUITES_PAR_SOURCE)
        for s, ms in avec_metiers:
            ls = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (s,)).fetchone()[0]
            lignes.append(f"{LIBELLE_APRES_MASTER.format(mention=ls)} : " + ", ".join(x[1] for x in ms) + ".")
            metiers += ms
            masters.append(ls)
            sources |= {SOURCE_FICHES, "annexe_compat_licence_master_2026"}
            sens = True
            for x in ms:
                par_metier.setdefault(x[0], set()).add(SOURCE_FICHES)
                minimale.add(x[0])
                couples.setdefault(x[0], []).extend([
                    _couple("master", ls, SOURCE_FICHES, minimale=True),
                    _couple(lib[1], lib[0], "annexe_compat_licence_master_2026", via=f"master {ls}")])
                textes.setdefault(x[0], {}).setdefault(SOURCE_FICHES, []).append(f"master {ls}")
                textes[x[0]].setdefault("annexe_compat_licence_master_2026", []).append(
                    f"master {ls}, licence compatible : {lib[0]}")
        if etapes:
            lignes += etapes
            metiers += metiers_etapes
            for m, v in sources_etapes.items():
                par_metier.setdefault(m, set()).update(v)
                sources |= v          # v0.5 (mineur, audit A m3) : les sources des liens rendus, rien d'autre
            for m, v in couples_etapes.items():
                couples.setdefault(m, []).extend(v)
            for m, v in textes_etapes.items():
                for s, t in v.items():
                    textes.setdefault(m, {}).setdefault(s, []).extend(t)
    if not lignes:
        return f"{quoi} : {pas_relie(con)}", _meta(con, [], False)
    texte = "\n".join([f"Métiers de {quoi}.", *lignes, SANS_SALAIRE, *_sources(con, sources)])
    return texte, _meta(con, metiers, sens, par_metier, minimale, couples, textes, masters)


def _mots(f: str) -> list[str]:
    return [m.rstrip("S") for m in f.split() if m not in _VIDES]


def _contient(cles: list[list[str]], f: str) -> bool:
    mf = _mots(f)
    return any(c and all(any(len(min(q, m, key=len)) >= 4 and abs(len(q) - len(m)) <= 2
                             and (q.startswith(m) or m.startswith(q)) for m in mf)
                         for q in c)
               for c in cles)


def _proches(t: TableNoms, nom: str) -> list[str]:
    """Métiers relus dont un nom contient tous les mots du nom demandé, au genre près (un mot vaut l'autre s'il en est le
    début à deux lettres près : « professeur » et « professeure », « statisticien » et « statisticienne » ; pas « math »
    et « mathématicien »). Propositions, jamais une réponse."""
    cles = [_mots(c) for c in formes_nom(nom)]
    out = set()
    for f, noeuds in t.porteurs.items():
        if _contient(cles, f):
            out |= noeuds
    # Vague métiers : la phrase dit « Métiers reliés » ; un métier sans lien n'y entre pas (comme avant la vague).
    return sorted((n for n in out if t.est_relie(n)), key=lambda n: t.libelle[n])


def _par_libelle(t: TableNoms, noeud: str, nom: str) -> bool:
    """Le libellé Onisep du métier contient-il lui-même les mots (même règle que `_proches`) ?"""
    cles = [_mots(c) for c in formes_nom(nom)]
    return any(_contient(cles, f) for f in formes_nom(t.libelle[noeud]))


def _public_transition(niveau_eleve: str | None) -> list[str]:
    """M7 (a) : le public de la disposition transitoire, tiré du fait (sessions 2026 et 2027, « étudiants en cours de
    master ») ; et, si le profil porte le niveau de l'élève, s'il est concerné."""
    if _sabotage() == "temps_eleve_ignore":
        return []
    out = [f"  {TRANSITION_PUBLIC}"]
    if niveau_eleve:
        modele = TRANSITION_CONCERNE if niveau_eleve in NIVEAUX_EN_MASTER else TRANSITION_PAS_CONCERNE
        out.append(f"  {modele.format(niveau=niveau_eleve)}")
    return out


def vers_parcours(con, table: TableNoms, metier: str, niveau_eleve: str | None = None) -> tuple[str, dict]:
    quoi, noeuds = table.resoudre(metier)
    if quoi == "plusieurs":
        lignes = [PLUSIEURS_FICHES.format(metier=metier)]
        for x in noeuds:
            if x in table.libelle and table.est_relie(x):
                # Train P2 (B269, textes validés par Jarvis le 28/10, logique de 13739) : ni « relié » ni « base ».
                lignes.append(f"- {table.libelle[x]} : des formations y mènent dans les sources de Clairière (appelle "
                              "metiers avec ce nom exact).")
            else:
                # Vague métiers : une fiche devenue noeud sans lien reçoit le texte d'une fiche hors base (B269).
                nom = table.libelle.get(x) or next(v[0] for d in table.autres.values() for k, v in d.items() if k == x)
                lignes.append(f"- {nom} : aucune formation dans les sources de Clairière pour ce métier (information "
                              "interne ; pour l'élève, la fiche Onisep du métier ou un conseiller).")
        return "\n".join([*lignes, RAPPELER]), _meta(con, [], False, candidats=[table.libelle.get(x, x) for x in noeuds])
    if quoi == "aucun":
        proches = _proches(table, metier)
        if proches:
            reste = len(proches) - MAX_CANDIDATS
            lignes = [NOM_NON_EXACT.format(metier=metier),
                      *[f"- {table.libelle[x]}" + ("" if _par_libelle(table, x, metier) else PAR_AUTRE_NOM)
                        for x in proches[:MAX_CANDIDATS]],
                      *([f"(et {reste} autres)"] if reste > 0 else []), RAPPELER]
            return "\n".join(lignes), _meta(con, [], False, candidats=[table.libelle[x] for x in proches])
        relies = [f for f, ns in table.porteurs.items() if any(table.est_relie(n) for n in ns)]
        flous = difflib.get_close_matches(norme_libelle(metier), relies, n=5, cutoff=0.6)
        noms = list(dict.fromkeys(table.libelle[n] for f in flous for n in sorted(table.porteurs[f])
                                  if table.est_relie(n)))
        suite = f" Métiers proches que je connais : {noms}." if noms else ""
        phrase_relies(con)
        return METIER_SANS_FORMATION.format(metier=metier) + suite, _meta(con, [], False,
                                                                                               candidats=noms)
    noeud = noeuds[0]
    libelle = table.libelle[noeud]
    if not table.est_relie(noeud) and _sabotage() != "sans_lien_comme_relie":
        # Vague métiers : une fiche connue sans aucun lien lu garde la réponse d'avant (P2, B225) ; meta à zéro métier
        # rendu, comme avant, pour que C5 ne change pas de périmètre (B450).
        return METIER_SANS_FORMATION.format(metier=metier), _meta(con, [], False, candidats=[])
    url = _fiche_onisep(con, noeud)[0]
    niveau = _niveau(con, noeud)
    tete = [f"Métier : {libelle}" + (f" (niveau d'accès selon l'Onisep : {niveau})" if niveau else "") + "."]
    if url:
        tete.append(f"Fiche Onisep : {url}")
    sources, onisep, compat, etapes, ajoutes = {SOURCE_FICHES}, [], [], [], []
    couples: list[dict] = []
    textes: dict[str, list[str]] = {SOURCE_FICHES: [f"niveau d'accès : {niveau}"] if niveau else []}
    du_lien: set[str] = set()                  # v0.4 ter : sources du lien qui rend ce métier
    masters: list[str] = []
    demande = disciplines(metier)
    for de, lib_de, niveau_de, regle, preuve in con.execute(
            "SELECT DISTINCT de, libelle_de, niveau, regle_id, preuve FROM metier_lu WHERE metier = ? "
            "ORDER BY niveau DESC, libelle_de", (noeud,)).fetchall():
        precedentes = con.execute("SELECT de, libelle_de, type_de, source_id FROM etape_lue WHERE vers = ?",
                                  (de,)).fetchall()
        if precedentes:
            etapes += _bloc_etapes(con, noeud, libelle, de, lib_de, niveau_de, preuve, precedentes, demande,
                                   niveau_eleve, sources, couples, textes, du_lien)
            continue
        if regle == REGLE_AJOUT:                 # lot 4 : cité par le programme national, pas une formation minimale
            src = sources_lien(con, de, noeud)
            sources.add(src)
            du_lien.add(src)
            ajoutes.append(f"- {niveau_lisible(niveau_de, lib_de)} [{_court(con, src)}]")
            couples.append(_couple(niveau_de, lib_de, src))
            textes.setdefault(src, []).append(lib_de)
            continue
        if regle == "onisep_formation_min_requise":
            du_lien.add(SOURCE_FICHES)
        nb = con.execute("SELECT count(*) FROM lien_lu WHERE vers = ? AND nature = 'releve_de'", (de,)).fetchone()[0]
        onisep.append(f"- {niveau_de} « {lib_de} » : {nb} formation{'s' if nb > 1 else ''} de cette mention dans ma base")
        couples.append(_couple(niveau_de, lib_de, SOURCE_FICHES, minimale=True))
        textes[SOURCE_FICHES].append(f"{niveau_de} {lib_de}")
        if niveau_de == "master":
            masters.append(lib_de)
            licences = [r[0] for r in con.execute("SELECT libelle_de FROM lien_lu WHERE vers = ? AND nature = "
                                                  "'compatible_reglementaire' ORDER BY libelle_de", (de,))]
            if licences and _sabotage() == "sortie_melangee":      # G1 : le format d'avant, une seule ligne
                onisep[-1] += f" ; licences compatibles (liste officielle 2026) : {', '.join(licences)}"
            if licences:
                if _sabotage() != "sortie_melangee":
                    compat.append(f"- master « {lib_de} » : {_guillemets(licences)}")
                sources.add("annexe_compat_licence_master_2026")
                couples += [_couple("licence", x, "annexe_compat_licence_master_2026", via=f"master {lib_de}")
                            for x in licences]
                # Le mot du niveau précède chaque liste : les licences ne se lisent pas comme des masters (C5, G3).
                textes.setdefault("annexe_compat_licence_master_2026", []).append(
                    f"master {lib_de}, licences compatibles : " + " ; ".join(licences))
    voie = [v for v, _, _ in _faits(con, noeud).get("voie_acces_metier", [])]
    lignes = list(tete)
    if onisep:
        lignes += [BLOC_ONISEP, *onisep, PRECISION_SENS]
        if _sabotage() != "liste_complete":
            lignes.append(LISTE_LIMITEE if voie else LISTE_LIMITEE_SANS_VOIE)
    if ajoutes:
        lignes += [BLOC_AJOUTS, *ajoutes]
    if compat:
        lignes += [BLOC_COMPAT, *compat]
    lignes += etapes
    if not du_lien:          # M1 : aucune voie rendue ; le métier ne vient que de sa fiche Onisep (nom, niveau, voie)
        du_lien.add(SOURCE_FICHES)
    if _sabotage() == "source_generale":                 # M4 : la phrase générale d'avant, sans la voie de la fiche
        voie = []
        if etapes:
            lignes.append(SOURCE_ETAPES_V04)
    if voie:
        lignes += [BLOC_VOIE, *[f"« {v} » [{_court(con, SOURCE_FICHES)}]" for v in voie]]
        textes[SOURCE_FICHES] += voie
    texte = "\n".join([*lignes, SANS_SALAIRE, *_sources(con, sources)])
    return texte, _meta(con, [(noeud, libelle)], bool(onisep), {noeud: du_lien}, {noeud} if onisep else set(),
                        {noeud: couples}, {noeud: textes}, masters, liste_limitee=bool(onisep))


def _bloc_etapes(con, noeud, libelle, de, lib_de, niveau_de, preuve, precedentes, demande, niveau_eleve, sources,
                 couples, textes, du_lien) -> list[str]:
    """Étape générique (M2E, doctorat) : la chaîne se lit à rebours jusqu'aux diplômes nationaux, puis s'écrit dans
    l'ordre, chaque étape sous sa source (v0.5, M4). M1 (11579) : une chaîne dont une étape porte une discipline que le
    nom demandé ne porte pas n'est pas rendue ; l'outil dit que cette voie n'est pas encore reliée."""
    chaine, cur, srcs, depart = [(de, lib_de)], precedentes, set(), None
    while cur:
        d, ld, td, src = cur[0]
        srcs.add(src)
        if td == "diplome_national":
            niv = {con.execute("SELECT type_formation FROM noeud WHERE noeud_id = ?", (x[0],)).fetchone()[0] for x in cur}
            niv = niv.pop() if len(niv) == 1 else "diplôme"
            depart = (niv, [x[1] for x in cur])
            chaine.insert(0, (None, f"{'un' if niv != 'licence' else 'une'} {niv} ({len(cur)} mentions de {niv} de ma "
                                    f"base y sont reliées)"))
            break
        chaine.insert(0, (d, ld))
        cur = con.execute("SELECT de, libelle_de, type_de, source_id FROM etape_lue WHERE vers = ?", (d,)).fetchall()
    discs = {_discipline_etape(x) for x, _ in chaine if x} - {None}
    if demande and discs and not (demande & discs) and _sabotage() != "voie_toutes_disciplines":
        return [VOIE_NON_RELIEE.format(metier=libelle, reliee=_libelles(discs), autre=_libelles(demande - discs))]
    libs = [_court(con, s) for s in sorted(srcs)]
    sources |= srcs
    lignes = [f"Accès par étapes, selon {' ; '.join(libs)} : " + " ; puis ".join(x[1] for x in chaine) + "."]
    reste = disciplines(libelle) - discs
    if discs and reste and _sabotage() != "voie_toutes_disciplines":
        lignes.append(VOIE_PARTIELLE.format(reliee=_libelles(discs), autre=_libelles(reste)))
    for et, lib_et in chaine:
        if et is None:
            continue
        faits = [(ind, v, src, fin) for ind, fs in sorted(_faits(con, et).items()) for v, src, fin in fs]
        if faits:
            lignes.append(f"{lib_et} :")
            for ind, v, src, fin in faits:
                lignes.append(f"  « {v} »" + (f" (disposition transitoire, jusqu'en {fin})" if fin else "")
                              + f" [{_court(con, src)}]")
                textes.setdefault(src, []).append(v)
                if ind == "etape_transition":
                    lignes += _public_transition(niveau_eleve)
        for s in srcs:
            textes.setdefault(s, []).append(lib_et)
    src_lien = sources_lien(con, de, noeud)
    sources.add(src_lien)
    du_lien |= srcs | {src_lien}
    # M4 : l'extrait relu du lien vers le métier (L3, L5) est rendu sous sa source ; s'il vient de la fiche Onisep et
    # que la voie d'accès de la fiche est rendue (vers_parcours), il en fait partie : pas de doublon.
    m = re.match(r"\S+ : « (.*) »$", preuve or "", re.S)
    voie = " ".join(v for v, _, _ in _faits(con, noeud).get("voie_acces_metier", []))
    if m and not (src_lien == SOURCE_FICHES and " ".join(m.group(1).split()) in " ".join(voie.split())
                  and _sabotage() != "source_generale"):
        lignes.append(f"Accès au métier : « {m.group(1)} » [{_court(con, src_lien)}]")
        textes.setdefault(src_lien, []).append(m.group(1))
    if depart:
        couples += [_couple(depart[0], x, sorted(srcs)[0], via=chaine[1][1]) for x in depart[1]]
    couples.append(_couple(niveau_de, lib_de, src_lien))
    return lignes


def sources_lien(con, de: str, vers: str) -> str:
    return con.execute("SELECT source_id FROM metier_lu WHERE de = ? AND metier = ?", (de, vers)).fetchone()[0]


# ── v0.5 (contrat 14, G3) : lexique des diplômes nommés dans une réponse ─────────────────────────────────────────
def lexique_diplomes(con) -> dict[str, dict[str, set[str]]]:
    """Forme normée -> niveau -> mentions normées, pour les noeuds `diplome_national` de la base (libellé, libellé sans
    son sigle final « - MIASHS », sigle calculé d'au moins 4 lettres). Lu par C5 pour voir un diplôme nommé avec un
    métier ; jamais pour résoudre une entrée de l'outil."""
    out: dict[str, dict[str, set[str]]] = {}
    for noeud, libelle in con.execute("SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national'"):
        niveau = noeud.split(":")[1]
        cle = mention_normee(libelle)
        if cle != norme_libelle(libelle):      # lot 4 : mot du niveau retiré, pas de sigle tiré du libellé long
            formes = {cle}
        else:
            formes = {cle, norme_libelle(re.sub(r"\s+-\s+\S+$", "", libelle))}
            if len(s := sigle(libelle)) >= 4:
                formes.add(s)
        for f in formes:
            if len(f) >= 3:
                out.setdefault(f, {}).setdefault(niveau, set()).add(cle)
    return out


def formes_exclues() -> dict[str, dict]:
    """M5 (contrat 14.1) : formes du lexique de C5 qui sont des mots courants (audit C, M1 : 11 réponses historiques
    sur 1 006 relevées à tort). Liste fermée, relue : `src/v2/metiers_formes_exclues.json`."""
    from pathlib import Path
    chemin = Path(__file__).with_name("metiers_formes_exclues.json")
    return {x["forme"]: x for x in json.loads(chemin.read_text(encoding="utf-8"))["formes"]}


# ── v0.6 (contrat Métiers v0.6, sections 2 et 3) : un enregistrement par lien ou par fait, cité [[id]] ─────────────
# Le texte rendu au modèle porte l'identifiant de chaque fait en tête de ligne et la relation en mots fixes ; la source,
# la relation et le lien vers la page officielle sont rendus par le code (`verificateur.rendre_citations_v06`).
# Aucune phrase de sens imposée, aucune ligne « Source » : la v0.5 reste servie à l'identique en v2h.
import hashlib
from pathlib import Path

PAGES = json.loads(Path(__file__).with_name("metiers_pages.json").read_text(encoding="utf-8"))["pages"]
# Organisme affiché pour chaque source des vues métiers (libellés relus par Matteo, contrat v0.6 3.2, 11645). Le test
# exige que ces clés soient exactement les sources lues par les vues métiers de la base.
ORGANISMES = {"onisep_ideo_fiches_metiers": "Onisep", "devenirenseignant_2026": "Ministère de l'Éducation nationale",
              "arrete_doctorat_2016": "Légifrance", "annexe_compat_licence_master_2026": "MESR",
              "mesr_pn_but_2022": "MESR"}            # lot 4 : programmes nationaux du BUT
V06_TETE_FORMATION = "Métiers de {quoi} : conditions d'accès selon des sources officielles, pas le devenir des diplômés."
V06_DIRECTS = "Formation minimale (Onisep) pour ces métiers :"
# Lot 4 (ordre 2026-10-08-0820) : liens ajoutés sur le programme national ; contexte d'une fiche de BTS ou de BUT dont la
# base ne connaît pas l'option ou les parcours (raison écrite dans la preuve du lien, graphe_metiers.Metiers.lot4).
V06_AJOUTS = "Cités par le programme national du diplôme (ajout relu, pas une formation minimale Onisep) :"
V06_OPTION_NON_DITE = "La fiche Parcoursup ne précise pas l'option : métiers de chaque option du diplôme."
V06_PARCOURS_NON_PUBLIES = ("Parcoursup ne publie pas les parcours ouverts par cette formation (cartographie 2025) : "
                            "métiers de chaque parcours du diplôme.")
V06_PARCOURS_LUS = "Parcours ouverts par cette formation, selon la cartographie Parcoursup 2025 :"
V06_SANS_DIRECT = "L'Onisep ne cite cette mention comme formation minimale d'aucun métier relié."
V06_SUITES = ("Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026), et les métiers dont chacun est la "
              "formation minimale (Onisep) :")
# Couverture, rebanc du 07/10 soir (P2 Q1.1, « compatible avec 8 mentions de master ») : la sortie ne listait que les
# masters qui portent des métiers, sans dire le total ; la licence Mathématiques en a 25 dans ma base (= l'arrêté).
V06_SUITES_COMPTE = ("Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : {n} dans ma base ; les {k} "
                     "ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les {n} sont "
                     "dans l'outil suites :")
V06_ETAPES = "Accès par étapes (dans l'ordre) :"
V06_VOIE_RELIEE = " (voie reliée : {reliee} seulement ; {autre} n'est pas reliée)"
# B15 (arbitrage de Jarvis, 08/10) : une fiche toutes disciplines atteinte par la voie d'une seule section.
V06_VOIE_TOUTES = " (voie reliée : {reliee} seulement ; les autres sections du concours ne sont pas reliées)"
V06_CONDITIONS = "Conditions et extraits officiels de ces étapes : appelle metiers avec le métier."
V06_TETE_METIER = "Métier : {libelle}."
# Rebanc du 07/10 soir (P1 Q9.1) : « niveau d'accès : bac + 3 », juste avant la formation minimale, a été lu comme la
# condition d'entrée en formation (« le DE infirmier, accessible avec un niveau bac + 3 ») : le niveau est celui du
# MÉTIER, et la ligne le dit.
V06_NIVEAU = ("{id} niveau d'accès au métier (fiche Onisep) : {niveau} (niveau d'études pour exercer, pas pour entrer en "
              "formation).")
NIVEAU_METIER = "niveau d'accès au métier : {niveau}"
V06_MINIMALES = "Formation minimale (Onisep), parmi les mentions de ma base ; liste limitée, la fiche en cite d'autres :"
V06_MINIMALES_SANS_VOIE = ("Formation minimale (Onisep), parmi les mentions de ma base ; liste limitée, la fiche peut en "
                           "citer d'autres :")
V06_COMPAT = "Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :"
V06_VOIE_FICHE = "{id} voie d'accès (texte de la fiche Onisep) : « {texte} »"
V06_SANS_SALAIRE = "Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier."
# Vague métiers (ordre 2026-11-16-2350, choix C1 à C3 tranchés par Jarvis le 16/11). Citations exactes, attribuées,
# datées par la date du brut ; aucun chiffre calculé.
V06_SALAIRE = ("{id} salaire du débutant selon l'Onisep ({millesime}), à citer tel quel avec sa précision et en nommant "
               "l'Onisep : « {texte} »")
V06_MARCHE = ("{id} intégrer le marché du travail, selon l'Onisep ({millesime} ; texte non daté par la source, ce n'est "
              "pas une projection chiffrée) : « {texte} »")
V06_NON_RELIEES = ("{id} {autres}formations minimales citées par l'Onisep, que je n'ai pas reliées à mes fiches de "
                   "formation (cherche-les avec chercher_formations avant de dire si une formation existe) : {liste}")
# B15 : fiches Onisep qui couvrent toutes les disciplines du concours sans en nommer aucune dans leur libellé ; la voie
# reliée s'y dit toujours. MET.51 « professeur/e de collège et de lycée » : « Spécialiste d'une discipline (français,
# mathématiques, anglais, histoire-géographie, ...) » (champ format_court, brut Idéo-Fiches métiers du 15/09/2026, lu le
# 08/10) ; reliée par la seule voie NSI (etapes_relevees.csv, L8). Pas MET.880 : ses sorties maths restent identiques.
TOUTES_DISCIPLINES = {"met:MET.51"}
DISCIPLINES_NOM = {"mathematiques": "celle des mathématiques", "physique-chimie": "celle de la physique-chimie",
                   "numerique_sciences_informatiques": "celle du numérique et des sciences informatiques"}
# Comptes des sources entières (ordre 2026-10-07-1423, points 5, 5bis et C3) : la fiche Onisep d'un métier, l'annexe
# de l'arrêté pour un master. Un nombre n'est dit que s'il est dans le fichier ; sinon la formulation prudente.
# Formulation alignée sur l'exemple du prompt v6 (Matteo 11746) : « la fiche Onisep cite 7 formations minimales, dont 2
# dans ma base » ; une liste n'est dite complète que si elle l'est (« liste complète »).
V06_MINIMALES_COMPTE = ("Formation minimale (Onisep) : la fiche Onisep cite {n} formations minimales, dont {k} dans ma "
                        "base ; liste limitée :")
V06_MINIMALES_TOUTES = "Formation minimale (Onisep) : {phrase} ; liste complète :"
V06_UNE_DES = "sa fiche en cite {n}"
# M19 (relecture de la prod) : « sa fiche en cite 12 » ne disait ni quelle fiche ni quoi ; levier `jargon_moteur_avant`.
V06_UNE_DES_M19 = "la fiche Onisep du métier cite {n} formations minimales"
V06_SEULE = "seule citée par sa fiche"
V06_COMPAT_LIMITE = " (l'arrêté cite {n} licences compatibles, dont {k} dans ma base ; liste limitée)"


def comptes_sources() -> dict:
    """`src/v2/metiers_fiches.json`, extrait par `src/collect/metiers_fiches.py` des sources vérifiées de la base."""
    global _COMPTES
    if _COMPTES is None:
        _COMPTES = json.loads(Path(__file__).with_name("metiers_fiches.json").read_text(encoding="utf-8"))
    return _COMPTES


_COMPTES: dict | None = None


def nb_formations_fiche(metier: str) -> int | None:
    """Nombre de formations minimales que cite la fiche Onisep du métier (`met:MET.n`), ou None s'il n'est pas connu."""
    return comptes_sources()["formations_min_requise"].get(metier.split(":", 1)[-1])


def nb_licences_arrete(master: str) -> int | None:
    """Nombre de licences que l'arrêté du 29/06/2026 juge compatibles avec ce master (`dn:master:X`), ou None."""
    return comptes_sources()["licences_compatibles"].get(master)


def ident(prefixe: str, cle: str) -> str:
    """Identifiant stable d'un enregistrement : préfixe de relation et 8 caractères du sha256 de la clé de la donnée
    (contrat v0.6, 2.1). Levier `metiers_ids_collision` : 1 caractère, pour voir le contrôle de collision échouer."""
    n = 1 if _sabotage() == "metiers_ids_collision" else 8
    return f"{prefixe}-{hashlib.sha256(cle.encode('utf-8')).hexdigest()[:n]}"


def cles_enregistrements(con) -> dict[str, str]:
    """Toutes les clés des enregistrements que l'outil peut rendre, par identifiant. Contrôle bloquant : deux clés pour
    un identifiant, et la v2i refuse de démarrer (mesure du 06/10 sur c44cb994d85e : 972 clés, 972 identifiants)."""
    cles: list[tuple[str, str]] = []
    cles += [("m", f"{d}|{v}|accessible_avec") for d, v in con.execute("SELECT de, metier FROM metier_lu")]
    cles += [("e", f"{d}|{v}|poursuite_possible") for d, v in con.execute("SELECT de, vers FROM etape_lue")]
    cles += [("e", f"etape_groupe|{v}") for (v,) in con.execute(
        "SELECT DISTINCT vers FROM etape_lue WHERE type_de = 'diplome_national'")]
    cles += [("c", f"{d}|{v}|compatible_reglementaire") for d, v in con.execute(
        "SELECT de, vers FROM lien_lu WHERE nature = 'compatible_reglementaire'")]
    cles += [("f", f"{p}|{i}|{o}") for p, i, o in con.execute("SELECT portee, indicateur, origine FROM fait_metier_lu")]
    out: dict[str, str] = {}
    for prefixe, cle in cles:
        i = ident(prefixe, cle)
        if i in out and out[i] != cle:
            raise ValueError(f"identifiant {i} porté par deux clés ({out[i]!r}, {cle!r}) : la v2i refuse de démarrer")
        out[i] = cle
    return out


def _page(texte: str | None) -> dict | None:
    """Page relevée nommée en tête d'une preuve ou d'une origine (« devenirenseignant_...-1394.html : « ... » »)."""
    for page, info in PAGES.items():
        if texte and page in texte:
            return info
    return None


def _source(con, sid: str) -> dict:
    lib, url, lic = con.execute("SELECT libelle, url, licence FROM source WHERE source_id = ?", (sid,)).fetchone()
    return {"id": sid, "libelle": lib, "url": url, "licence": lic, "organisme": ORGANISMES.get(sid, lib)}


def _enr(con, ident_: str, relation: str, sid: str, *, url: str | None, titre: str | None, date: str | None = None,
         diplome: dict | None = None, diplomes: list[dict] | None = None, metier: dict | None = None,
         niveau: str | None = None, texte: str | None = None, **autres) -> dict:
    return {"id": ident_, "relation": relation, "source": _source(con, sid), "url": url, "titre": titre,
            "date_releve": date, "diplome": diplome, "diplomes": diplomes or [], "metier": metier, "niveau": niveau,
            "texte": texte, "liste_limitee": False, "voie_reliee": [], "valeurs": [], **autres}


def _diplome(con, noeud: str) -> dict:
    lib, typ, tf = con.execute("SELECT libelle, type_noeud, type_formation FROM noeud WHERE noeud_id = ?",
                               (noeud,)).fetchone()
    return {"noeud": noeud, "niveau": tf if typ == "diplome_national" else typ, "libelle": lib}


def _fiche_onisep(con, metier: str) -> tuple[str | None, str]:
    """URL et libellé de la fiche Onisep d'un noeud métier, relié ou non (vague métiers : lus sur le noeud)."""
    lib, attributs = con.execute("SELECT libelle, attributs_json FROM noeud WHERE noeud_id = ? AND type_noeud = "
                                 "'metier'", (metier,)).fetchone()
    return json.loads(attributs or "{}").get("url_onisep"), lib


def _lien_metier(con, de: str, metier: str, liste_limitee: bool = False, voie: set[str] | None = None) -> dict:
    """Enregistrement `m-` d'un lien vers un métier : formation minimale de l'Onisep, ou accès par une étape (lien relu,
    extrait de sa source)."""
    regle, sid, preuve, lib_m = con.execute(
        "SELECT regle_id, source_id, preuve, libelle_metier FROM metier_lu WHERE de = ? AND metier = ?",
        (de, metier)).fetchone()
    url_fiche, _ = _fiche_onisep(con, metier)
    minimale = regle == "onisep_formation_min_requise"
    page = _page(preuve)
    extrait = re.match(r"\S+ : « (.*) »$", preuve or "", re.S)
    e = _enr(con, ident("m", f"{de}|{metier}|accessible_avec"),
             "formation_minimale" if minimale else "cite_par_programme" if regle == REGLE_AJOUT else "acces_par_etape",
             sid,
             url=(page or {}).get("url") or (url_fiche if sid == SOURCE_FICHES else _source(con, sid)["url"]),
             titre=(page or {}).get("titre") or (f"fiche métier « {lib_m} »" if sid == SOURCE_FICHES else None),
             date=(page or {}).get("date_releve"), diplome=_diplome(con, de), metier={"noeud": metier, "libelle": lib_m},
             niveau=_niveau(con, metier), texte=None if minimale or not extrait else extrait.group(1))
    e["liste_limitee"] = bool(minimale and liste_limitee)
    e["voie_reliee"] = sorted(voie or [])
    e["formations_fiche"] = nb_formations_fiche(metier) if minimale else None
    return e


def _lien_etape(con, de: str, vers: str) -> dict:
    sid, preuve = con.execute("SELECT source_id, preuve FROM etape_lue WHERE de = ? AND vers = ?", (de, vers)).fetchone()
    page = _page(preuve)
    return _enr(con, ident("e", f"{de}|{vers}|poursuite_possible"), "etape", sid,
                url=(page or {}).get("url") or _source(con, sid)["url"], titre=(page or {}).get("titre"),
                date=(page or {}).get("date_releve"), diplome=_diplome(con, de), metier=None,
                texte=None, vers=_diplome(con, vers))


def _groupe_etape(con, vers: str) -> dict:
    """Les diplômes nationaux qui donnent accès à une étape (licences vers le CAPES), en un enregistrement."""
    rangs = con.execute("SELECT de, source_id, preuve FROM etape_lue WHERE vers = ? AND type_de = 'diplome_national' "
                        "ORDER BY de", (vers,)).fetchall()
    page = _page(rangs[0][2])
    return _enr(con, ident("e", f"etape_groupe|{vers}"), "etape", rangs[0][1], url=(page or {}).get("url"),
                titre=(page or {}).get("titre"), date=(page or {}).get("date_releve"),
                diplomes=[_diplome(con, d) for d, _, _ in rangs], vers=_diplome(con, vers))


def _compat(con, licence: str, master: str) -> dict:
    s = _source(con, "annexe_compat_licence_master_2026")
    return _enr(con, ident("c", f"{licence}|{master}|compatible_reglementaire"), "compatible", s["id"], url=s["url"],
                titre="arrêté du 29/06/2026, annexe des compatibilités", diplome=_diplome(con, licence),
                vers=_diplome(con, master))


def _faits_enr(con, portee: str, metier_url: str | None = None) -> list[dict]:
    """Enregistrements `f-` des faits relus d'une étape ou d'un métier ; la rémunération porte ses montants en valeurs
    structurées (lus par l'extracteur du contrôle des chiffres), pour qu'ils soient adossés par construction."""
    from src.eval.battery.numbers import extract_claims
    out = []
    for ind, val, sid, fin, origine, millesime in con.execute(
            "SELECT indicateur, valeur_texte, source_id, periode_fin, origine, millesime FROM fait_metier_lu "
            "WHERE portee = ? ORDER BY indicateur, origine", (portee,)):
        page = _page(origine)
        relation = {"niveau_acces_metier": "niveau_acces", "voie_acces_metier": "voie_acces",
                    "salaire_debutant_onisep": "salaire", "marche_travail_onisep": "marche",
                    "formations_min_non_reliees_onisep": "non_reliees",
                    "etape_condition_acces": "condition", "etape_modalite": "modalite", "etape_duree": "duree",
                    "etape_remuneration": "remuneration", "etape_transition": "transition"}[ind]
        i = ident("f", f"{portee}|{ind}|{origine}")
        e = _enr(con, i, relation, sid, url=(page or {}).get("url") or metier_url or _source(con, sid)["url"],
                 titre=(page or {}).get("titre"), date=(page or {}).get("date_releve"), texte=val, periode_fin=fin,
                 portee=portee)
        if relation == "remuneration" and _sabotage() != "metiers_sans_valeurs":
            e["valeurs"] = [{"valeur": c.value, "unite": c.unit, "id": i, "cle": "etape_remuneration",
                             "source_id": sid} for c in extract_claims(val)]
        if relation in ("salaire", "marche"):
            e["millesime"] = millesime
            if _sabotage() != "metiers_sans_valeurs":
                # Vague métiers : les montants du texte cité, adossés par construction au contrôle des chiffres.
                e["valeurs"] = [{"valeur": c.value, "unite": c.unit, "id": i, "cle": ind, "source_id": sid}
                                for c in extract_claims(val.replace("\u202f", " "))]
        out.append(e)
    return out


def _ligne(e: dict) -> str:
    return f"[[{e['id']}]]"


def _niveau_txt(con, metier: str) -> str:
    n = _niveau(con, metier)
    return f" (niveau d'accès : {n})" if n else ""


def _voie(lib_metier: str, noeuds_chaine: list[str], metier: str | None = None) -> set[str]:
    """Disciplines de la voie reliée quand le libellé du métier en porte d'autres (M1, décision de Matteo 11579), ou
    quand sa fiche les couvre toutes (B15, `TOUTES_DISCIPLINES`)."""
    discs = {_discipline_etape(n) for n in noeuds_chaine} - {None}
    autres = disciplines(lib_metier) - discs or metier in TOUTES_DISCIPLINES
    return discs if discs and autres and _sabotage() != "voie_toutes_disciplines" else set()


def _suffixe_voie(voie: set[str], lib_metier: str, metier: str | None = None) -> str:
    if not voie:
        return ""
    if metier in TOUTES_DISCIPLINES:
        return V06_VOIE_TOUTES.format(reliee=" et ".join(DISCIPLINES_NOM[d] for d in sorted(voie)))
    autre = disciplines(lib_metier) - voie
    return V06_VOIE_RELIEE.format(reliee=" et ".join(DISCIPLINES_NOM[d] for d in sorted(voie)),
                                  autre=" et ".join(DISCIPLINES_NOM[d] for d in sorted(autre)))


def _tete_minimales(noeud: str, k: int, voie: bool, minimales: list[dict]) -> str:
    """Tête de la liste des formations minimales d'un métier (sens métier vers diplômes). Avec le nombre que cite la
    fiche (5bis) : liste limitée seulement s'il en reste ; mesure du 07/10 sur les 43 métiers à formation minimale de
    c44cb994d85e : 42 dont la fiche en cite plus que la base n'en relie, 1 (MET.487) dont la base relie les 2. Sans le
    nombre : la formulation prudente de la v0.6, la liste reste dite limitée (C3)."""
    n = nb_formations_fiche(noeud)
    if n is None or _sabotage() == "liste_complete":
        return V06_MINIMALES if voie else V06_MINIMALES_SANS_VOIE
    for e in minimales:
        e["liste_limitee"] = n > k
    if n > k:
        return V06_MINIMALES_COMPTE.format(n=n, k=k, s="s" if k > 1 else "")
    return V06_MINIMALES_TOUTES.format(phrase="la fiche Onisep cite 1 formation minimale, dans ma base" if n == 1
                                       else f"la fiche Onisep cite {n} formations minimales, toutes dans ma base")


def _parenthese(*morceaux: str | None) -> str:
    vus = [m for m in morceaux if m]
    return f" ({' ; '.join(vus)})" if vus else ""


def _suffixe_fiche(con, e: dict) -> str:
    """Sens formation vers métier (ordre 2026-10-07-1423, point 5) : un lien de formation minimale dit si la fiche du
    métier en cite d'autres. Au banc du 07/10 (P3 Q1.1), « la licence Mathématiques est la formation minimale » pour
    statisticien/ne, dont la base relie 4 formations minimales et la fiche plus encore. Le nombre n'est dit que s'il est
    connu (`metiers_fiches.json`) ; sinon la limite se lit dans la base, sans nombre."""
    if e["relation"] != "formation_minimale" or _sabotage() == "liste_complete":
        return ""
    n = e.get("formations_fiche")
    if n is None:
        k = con.execute("SELECT count(DISTINCT de) FROM metier_lu WHERE metier = ? AND regle_id = "
                        "'onisep_formation_min_requise'", (e["metier"]["noeud"],)).fetchone()[0]
        e["liste_limitee"] = k > 1
        return ""
    e["liste_limitee"] = n > 1
    une_des = V06_UNE_DES if _sabotage_outils() == "jargon_moteur_avant" else V06_UNE_DES_M19
    return une_des.format(n=n) if n > 1 else V06_SEULE


def _ce_qu_est(con, noeud: str) -> str:
    """B16 (ordre 2026-10-08-1350) : ce qu'est un diplôme dont le noeud porte les attributs Idéo-Actions (certificats de
    spécialisation), dit par la donnée et non par une phrase : « (certificat de spécialisation ; diplôme national ou
    diplôme d'État ; niveau de sortie : bac + 1 ; durée : 1 an ; Onisep, Idéo-Actions) ». Vide pour les autres."""
    a = json.loads((con.execute("SELECT attributs_json FROM noeud WHERE noeud_id = ?", (noeud,)).fetchone() or ["{}"])[0]
                   or "{}").get("diplome")
    if not a or _sabotage() == "cs_sans_nature":
        return ""

    def dire(v) -> str:
        return v if isinstance(v, str) else ", ".join(f"{x['valeur']} ({x['actions']} formation{'s' * (x['actions'] > 1)})"
                                                      for x in v)
    if _sabotage_outils() == "duree_repartition":
        morceaux = [dire(a["type"]), dire(a["nature"]), f"niveau de sortie : {dire(a['niveau_sortie'])}",
                    f"durée : {dire(a['duree'])}", "Onisep, Idéo-Actions"]
        return f" ({' ; '.join(morceaux)})"
    # M12b et M12c (relecture de la prod) : la répartition nationale « 3 ans (75 formations), 2 ans (2 formations) » était
    # posée sur 4 896 fiches comme leur durée ; la durée la plus fréquente est rendue, et l'existence d'autres durées dite
    # sans compte. Les CS lisaient « niveau de sortie : bac + 1 » comme un diplôme au-dessus du bac (619 fiches) : pour
    # eux, ce champ Onisep se dit en années d'études après le bac (mesure du 17/11, relecture-prod/M12.md). Levier
    # `duree_repartition`.
    duree = a["duree"]
    if isinstance(duree, list):
        habituelle = max(duree, key=lambda x: (x["actions"], x["valeur"]))["valeur"]
        duree = (f"durée habituelle : {habituelle} (la plus fréquente ; quelques formations de ce diplôme ont une autre "
                 "durée)" if len(duree) > 1 else f"durée : {habituelle}")
    else:
        duree = f"durée : {duree}"
    niveau = dire(a["niveau_sortie"])
    ans = re.fullmatch(r"bac \+ (\d+)", niveau or "")
    if noeud.startswith("dn:cs:") and ans:
        niveau = f"années d'études après le bac : {ans.group(1)} an{'s' if int(ans.group(1)) > 1 else ''}"
    else:
        niveau = f"niveau de sortie : {niveau}"
    morceaux = [dire(a["type"]), dire(a["nature"]), niveau, duree, "Onisep, Idéo-Actions"]
    return f" ({' ; '.join(morceaux)})"


def _acces_cs(noeud: str) -> str | None:
    """B36 (lot prépas, D9 ; Matteo 11993) : la condition d'accès d'un CS, recopiée de son arrêté de création
    (src/v2/cs_acces.json). Mesure du 09/10 : 6 tours sur les 35 qui nomment un CS le plaçaient après un BTS ou un
    BUT, sans qu'aucune sortie d'outil le dise ; les deux arrêtés ouvrent l'accès aux titulaires d'un baccalauréat."""
    from src.v2 import prepas
    return prepas.acces_cs(noeud)


# Train P2 (B232, décision de Jarvis du 28/10) : les métiers atteints par les masters compatibles d'une licence, regroupés
# par grand domaine du ROME 4.0 (France Travail, src/v2/rome_familles.json, tiré du brut). Mesure du 28/10 sur la base P2 :
# ce bloc faisait 86 à 93 % de la sortie (licence Mathématiques 5 784 caractères sur 6 750, Informatique 10 217 sur
# 11 750, Droit 9 016 sur 9 722), les mêmes métiers revenant d'un master à l'autre (69, 105 et 92 métiers distincts).
FAMILLES = json.loads(Path(__file__).with_name("rome_familles.json").read_text(encoding="utf-8"))["grands_domaines"]
AUTRES = "autres"
LIBELLE_AUTRES = "métiers sans code ROME"
REPRESENTANTS = 3
V06_FAMILLES = ("Métiers dont un master compatible avec cette licence (MESR, arrêté du 29/06/2026) est la formation "
                "minimale (Onisep) : {n} métiers par {k} masters des sources de Clairière, en {g} familles (grands domaines du ROME, "
                "France Travail) ; pour chaque famille, quelques métiers, chacun avec un master qui y mène :")
# B272 (29/10) : le regroupement de B232 avait perdu le total des masters compatibles, que le rebanc avait ajouté contre
# « compatible avec 8 mentions de master » (le modèle lisait un sous-ensemble comme le total). Rendu avant les familles
# quand seule une partie des masters mène à des métiers ; levier `liste_complete`, comme la liste non regroupée.
V06_FAMILLES_TOTAL = ("Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : {n} dans les sources de Clairière, tous dans "
                      "l'outil suites ; {k} d'entre eux sont la formation minimale (Onisep) des métiers ci-dessous.")
V06_FAMILLE_TETE = ("Métiers de la famille « {libelle} » dont un master compatible avec cette licence (MESR, arrêté du "
                    "29/06/2026) est la formation minimale (Onisep), chacun avec les masters qui y mènent :")
V06_FAMILLES_FIN = "Pour la liste complète d'une famille : metiers avec la même mention et `famille` (code : {codes})."
# M14 (relecture de la prod, arbitrage de Jarvis du 17/11 : formulation seule) : le champ Onisep « formations minimales
# requises » liste toutes les formations d'accès d'un métier, de bac + 2 à bac + 5. Sur 907 liens master vers métier,
# 228 mènent à un métier d'accès sous bac + 5 (86 bac + 2, 135 bac + 3, 7 bac + 4), exposés sur 2 960 licences (mesure
# du 17/11, relecture-prod/M14.md) : « le master est la formation minimale de chef de rayon » contredit la source, qui
# dit bac + 2. Les phrases du bloc ne disent plus « est la formation minimale », et chaque métier porte son niveau
# d'accès. Levier : `master_formation_minimale` (les phrases d'avant, sans niveau).
V06_FAMILLES_M14 = ("Métiers pour lesquels l'Onisep cite un master compatible avec cette licence (MESR, arrêté du "
                    "29/06/2026) parmi les formations d'accès : {n} métiers par {k} masters des sources de Clairière, en "
                    "{g} familles (grands domaines du ROME, France Travail) ; chaque métier avec son niveau d'accès selon "
                    "l'Onisep et un master qui y mène :")
V06_FAMILLES_TOTAL_M14 = ("Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : {n} dans les sources de "
                          "Clairière, tous dans l'outil suites ; l'Onisep cite {k} d'entre eux parmi les formations d'accès "
                          "des métiers ci-dessous.")
V06_FAMILLE_TETE_M14 = ("Métiers de la famille « {libelle} » pour lesquels l'Onisep cite un master compatible avec cette "
                        "licence (MESR, arrêté du 29/06/2026) parmi les formations d'accès, chacun avec son niveau d'accès "
                        "selon l'Onisep et les masters qui y mènent :")


def _m14() -> bool:
    return _sabotage_outils() != "master_formation_minimale"


def _sabotage_outils() -> str | None:
    from src.v2.outils import sabotage     # levier B232 déclaré dans le registre des outils (train P2)
    return sabotage()


def famille_de(con, metier: str) -> str:
    """Grand domaine ROME d'un métier (1re lettre de son code ROME 4.0, identifiant de la base), sinon « autres »."""
    r = con.execute("SELECT valeur FROM identifiant WHERE noeud_id = ? AND systeme = 'rome_4' ORDER BY valeur LIMIT 1",
                    (metier,)).fetchone()
    return r[0][0] if r and r[0][:1] in FAMILLES else AUTRES


def _bloc_familles(con, men: str, avec_metiers: list, directs: set[str], enrs: dict, famille: str | None) -> list[str]:
    """B232 : les métiers des masters compatibles, par famille ; représentants triés par une donnée (nombre de masters
    qui y mènent, décroissant ; métier direct de la licence d'abord ; libellé), jamais au hasard."""
    par_metier: dict[str, list[str]] = {}
    noms: dict[str, str] = {}
    for s, ms in avec_metiers:
        for m, lm in ms:
            par_metier.setdefault(m, []).append(s)
            noms[m] = lm
    groupes: dict[str, list[str]] = {}
    for m in par_metier:
        groupes.setdefault(famille_de(con, m), []).append(m)
    for g in groupes.values():
        g.sort(key=lambda m: (-len(par_metier[m]), m not in directs, noms[m]))
    libelle = {**FAMILLES, AUTRES: LIBELLE_AUTRES}
    lib_master = {s: con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (s,)).fetchone()[0]
                  for s, _ in avec_metiers}

    def couple(m: str, s: str) -> str:
        c, e = _compat(con, men, s), _lien_metier(con, s, m)
        enrs[c["id"]], enrs[e["id"]] = c, e
        niveau = _niveau(con, m) if _m14() else None
        niveau = f" (niveau d'accès : {niveau})" if niveau else ""
        return (f"{_ligne(e)} {noms[m]}{niveau} par le master "
                f"« {lib_master[s]} » {_ligne(c)}")

    if famille:
        if famille not in groupes:
            return [f"Aucun métier de la famille {famille!r} par les masters compatibles ; familles présentes : "
                    + ", ".join(f"{k} ({libelle[k]})" for k in sorted(groupes))]
        lignes = [(V06_FAMILLE_TETE_M14 if _m14() else V06_FAMILLE_TETE).format(libelle=libelle[famille])]
        for m in groupes[famille]:
            lignes.append("- " + " ; ".join(couple(m, s) for s in sorted(par_metier[m], key=lambda s: lib_master[s])))
        return lignes
    ordre = sorted(groupes, key=lambda k: (-len(groupes[k]), libelle[k]))
    lignes = [(V06_FAMILLES_M14 if _m14() else V06_FAMILLES).format(n=len(par_metier), k=len(avec_metiers), g=len(groupes))]
    for k in ordre:
        reps = groupes[k][:REPRESENTANTS]
        reste = len(groupes[k]) - len(reps)
        lignes.append(f"- {libelle[k]} ({len(groupes[k])} métier{'s' if len(groupes[k]) > 1 else ''}, code {k}) : "
                      + " ; ".join(couple(m, sorted(par_metier[m], key=lambda s: lib_master[s])[0]) for m in reps)
                      + (f" ; et {reste} autre{'s' if reste > 1 else ''}" if reste > 0 else ""))
    lignes.append(V06_FAMILLES_FIN.format(codes=", ".join(ordre)))
    return lignes


def depuis_formation_v06(con, par_id: dict, fid: str | None, mention: str | None, regroupe: bool = False,
                         famille: str | None = None) -> tuple[str, dict, list[dict]]:
    """Diplôme vers métiers, en enregistrements. Le meta de la v0.5 est gardé (contrôles F2 à F7 : couples, niveaux,
    textes) ; `meta.enregistrements` porte les faits citables. `regroupe` (v2s, B232) : les métiers des masters
    compatibles par famille ROME ; `famille` : la liste complète d'une famille."""
    texte5, meta = depuis_formation(con, par_id, fid, mention)
    if not meta["nb"]:
        return texte5, {**meta, "enregistrements": {}}, []
    if fid:
        fid = fid.strip("[] ")
        mentions = [r[0] for r in con.execute(
            "SELECT vers FROM lien_lu WHERE de = ? AND nature = 'releve_de' AND type_vers = 'diplome_national' "
            "ORDER BY regle_id, vers", (fid,))]
        quoi = f"[{fid}] {par_id[fid]['intitule']}"
    else:
        mentions, quoi = _mentions_demandees(con, mention)
    enrs: dict[str, dict] = {}
    lignes, deja = [], set()
    if fid:
        # Module sans lecture de fichier (ordre 2026-11-30-1855) : `graphe_metiers` ouvrait à l'import des tables absentes
        # de l'image (inclusion.csv), et chaque appel sur une fiche plantait en prod.
        from src.collect.marques_lot4 import OPTION_NON_DITE, PARCOURS_LU, PARCOURS_NON_PUBLIES, REGLE_LOT4
        preuves = " | ".join(p or "" for (p,) in con.execute(
            "SELECT preuve FROM lien_lu WHERE de = ? AND nature = 'releve_de' AND regle_id = ?", (fid, REGLE_LOT4)))
        for marque, ligne in ((OPTION_NON_DITE, V06_OPTION_NON_DITE), (PARCOURS_NON_PUBLIES, V06_PARCOURS_NON_PUBLIES),
                              (PARCOURS_LU, V06_PARCOURS_LUS)):
            if marque in preuves:
                lignes.append(ligne)
                break
    for men in mentions:
        lib, typ = con.execute("SELECT libelle, type_formation FROM noeud WHERE noeud_id = ?", (men,)).fetchone()
        directs = _metiers_de(con, men)
        ajouts = _metiers_de(con, men, ajouts=True)
        suites = ([r[0] for r in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = "
                                              "'compatible_reglementaire' ORDER BY libelle_vers", (men,))]
                  if men.startswith("dn:licence:") else [])
        avec_metiers = [(s, ms) for s in suites if (ms := _metiers_de(con, s))]
        etapes = _ordre_etapes(con.execute("SELECT vers FROM etape_lue WHERE de = ? ORDER BY vers", (men,)).fetchall(),
                               lib)
        if not directs and not ajouts and not avec_metiers and not etapes:
            continue
        # R8 (contre-relecture de la PR A, 18/11) : le code de type sortait tel quel, « Titre_pro assistant de direction
        # (Pigier) » pour une formation d'école spécialisée (G7 N2, psup_app:48690), « Dejeps DEJEPS spécialité ... ».
        # Le libellé du nœud suffit, sauf pour les licences et les masters dont le nœud porte la mention nue (contrôle
        # ciblé du 18/11 : « Licence Droit : » devenu « Droit : »). Leviers `metiers_r8_avant` et
        # `metiers_entete_sans_type` (la régression du contrôle ciblé).
        lignes.append(f"{lib[:1].upper()}{lib[1:]}{_ce_qu_est(con, men)} :" if typ in NIVEAUX_DIPLOMES
                      else f"{typ.capitalize()} {lib} :" if _sabotage() == "metiers_r8_avant"
                      else f"{TYPE_DEVANT_LA_MENTION[typ]} {lib} :"
                      if typ in TYPE_DEVANT_LA_MENTION and _sabotage() != "metiers_entete_sans_type"
                      else f"{lib[:1].upper()}{lib[1:]} :")
        acces = _acces_cs(men)
        if acces:
            lignes.append(acces)
        if directs:
            lignes.append(V06_DIRECTS)
            for m, lm in directs:
                e = _lien_metier(con, men, m)
                enrs[e["id"]] = e
                niveau = _niveau(con, m)
                lignes.append(f"- {_ligne(e)} {lm}" + _parenthese(niveau and NIVEAU_METIER.format(niveau=niveau),
                                                                   _suffixe_fiche(con, e)))
        else:
            lignes.append(V06_SANS_DIRECT)
        if ajouts:
            lignes.append(V06_AJOUTS)
            for m, lm in ajouts:
                e = _lien_metier(con, men, m)
                enrs[e["id"]] = e
                niveau = _niveau(con, m)
                lignes.append(f"- {_ligne(e)} {lm}" + _parenthese(niveau and NIVEAU_METIER.format(niveau=niveau)))
        if avec_metiers and (regroupe or famille) and _sabotage_outils() != "metiers_non_regroupes":
            if not famille and len(avec_metiers) < len(suites) and _sabotage() != "liste_complete":
                lignes.append((V06_FAMILLES_TOTAL_M14 if _m14() else V06_FAMILLES_TOTAL).format(n=len(suites),
                                                                                              k=len(avec_metiers)))
            lignes += _bloc_familles(con, men, avec_metiers, {m for m, _ in directs}, enrs, famille)
        elif avec_metiers:
            lignes.append(V06_SUITES_COMPTE.format(n=len(suites), k=len(avec_metiers))
                          if len(avec_metiers) < len(suites) and _sabotage() != "liste_complete" else V06_SUITES)
            for s, ms in avec_metiers:
                c = _compat(con, men, s)
                enrs[c["id"]] = c
                morceaux = []
                for m, lm in ms:
                    e = _lien_metier(con, s, m)
                    enrs[e["id"]] = e
                    # Le champ `liste_limitee` est posé (le rendu écrit la limite si la phrase cite) ; le texte ne
                    # porte pas le nombre ici : +70 % sur la sortie de la licence Mathématiques (mesure du 07/10).
                    _suffixe_fiche(con, e)
                    morceaux.append(f"{_ligne(e)} {lm}")
                ls = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (s,)).fetchone()[0]
                lignes.append(f"- {_ligne(c)} master « {ls} » : " + " ; ".join(morceaux))
        for (vers,) in etapes:
            if vers in deja:
                continue
            chaine, noeuds, cur, prec = [], [vers], vers, men
            while True:
                e = _lien_etape(con, prec, cur)
                enrs[e["id"]] = e
                chaine.append(f"{_ligne(e)} {e['vers']['libelle']}")
                deja.add(cur)
                for m, lm in _metiers_de(con, cur):
                    v = _voie(lm, noeuds, m)
                    em = _lien_metier(con, cur, m, voie=v)
                    enrs[em["id"]] = em
                    chaine.append(f"{_ligne(em)} métier : {lm}{_suffixe_voie(v, lm, m)}")
                suite = con.execute("SELECT vers FROM etape_lue WHERE de = ? ORDER BY vers LIMIT 1", (cur,)).fetchone()
                if not suite or suite[0] in deja:
                    break
                prec, cur = cur, suite[0]
                noeuds.append(cur)
            lignes += [V06_ETAPES, " ; puis ".join(chaine) + "."]
            if vers.startswith("etape:capes_externe:"):
                garde = _mise_en_garde(f"{typ} {lib}".split(" ", 1)[1], vers)
                if garde:
                    lignes.append(garde)
        if etapes:
            lignes.append(V06_CONDITIONS)
    texte = "\n".join([V06_TETE_FORMATION.format(quoi=quoi), *lignes, _phrase_salaire_liste(con, meta)])
    return texte, {**meta, "enregistrements": enrs}, []


V06_SALAIRE_LISTE = ("Salaire de début : l'Onisep en donne un pour {k} de ces {n} métiers ; pour le citer, appelle metiers "
                     "avec le nom exact du métier.")


def _phrase_salaire_liste(con, meta: dict) -> str:
    """Relecture du 17/11 (C6) : la liste d'un diplôme disait « pas de chiffre officiel de salaire pour ces métiers »
    alors que la base porte le salaire Onisep de la plupart. La phrase dit ce que la base porte, sans montant ici (un
    montant ne se cite qu'avec son métier et sa précision, sortie par métier)."""
    ids = list(dict.fromkeys(meta.get("metiers_ids") or []))
    if not ids or _sabotage() == "vm_sans_textes":
        return SANS_SALAIRE
    k = con.execute(f"SELECT count(DISTINCT portee) FROM fait_metier_lu WHERE indicateur = 'salaire_debutant_onisep' "
                    f"AND portee IN ({', '.join('?' * len(ids))})", ids).fetchone()[0]
    if k and len(ids) == 1 and _sabotage() != "metiers_r8_avant":     # R8 (G7 N2) : « pour 1 de ces 1 métiers »
        return ("Salaire de début : l'Onisep en donne un pour ce métier ; pour le citer, appelle metiers avec le nom "
                "exact du métier.")
    return V06_SALAIRE_LISTE.format(k=k, n=len(ids)) if k else SANS_SALAIRE


def vers_parcours_v06(con, table: TableNoms, metier: str, niveau_eleve: str | None = None) -> tuple[str, dict,
                                                                                                    list[dict]]:
    """Métier vers diplômes et étapes, en enregistrements (troisième élément : valeurs structurées rendues)."""
    texte5, meta = vers_parcours(con, table, metier, niveau_eleve)
    quoi, noeuds = table.resoudre(metier)
    if quoi != "un":
        return texte5, {**meta, "enregistrements": {}}, []
    noeud = noeuds[0]
    libelle = table.libelle[noeud]
    url_fiche, _ = _fiche_onisep(con, noeud)
    faits = {e["relation"]: e for e in _faits_enr(con, noeud, url_fiche)}
    enrs: dict[str, dict] = {}
    valeurs: list[dict] = []
    lignes = [V06_TETE_METIER.format(libelle=libelle)]
    if not table.est_relie(noeud) and _sabotage() != "sans_lien_comme_relie":
        lignes.append(METIER_SANS_FORMATION.format(metier=libelle))
    if "niveau_acces" in faits:
        f = faits["niveau_acces"]
        f["titre"] = f"fiche métier « {libelle} »"
        enrs[f["id"]] = f
        lignes.append(V06_NIVEAU.format(id=_ligne(f), niveau=f["texte"]))
    voie_fiche = faits.get("voie_acces")
    directs, compat, etapes, minimales, ajoutes = [], [], [], [], []
    demande = disciplines(metier)
    for de, lib_de, niveau_de, regle in con.execute(
            "SELECT DISTINCT de, libelle_de, niveau, regle_id FROM metier_lu WHERE metier = ? "
            "ORDER BY niveau DESC, libelle_de", (noeud,)).fetchall():
        if con.execute("SELECT 1 FROM etape_lue WHERE vers = ?", (de,)).fetchone():
            etapes.append(de)
            continue
        if regle == REGLE_AJOUT:                 # lot 4 : cité par le programme national, pas une formation minimale
            e = _lien_metier(con, de, noeud)
            enrs[e["id"]] = e
            ajoutes.append(f"- {_ligne(e)} {niveau_lisible(niveau_de, lib_de)}")
            continue
        e = _lien_metier(con, de, noeud, liste_limitee=_sabotage() != "liste_complete")
        enrs[e["id"]] = e
        minimales.append(e)
        nb = con.execute("SELECT count(*) FROM lien_lu WHERE vers = ? AND nature = 'releve_de'", (de,)).fetchone()[0]
        directs.append(f"- {_ligne(e)} {niveau_lisible(niveau_de, lib_de)} ({nb} formation{'s' if nb > 1 else ''} de "
                       f"{'ce diplôme' if niveau_de in NIVEAUX_DIPLOMES else 'cette mention'} dans ma base)")
        if niveau_de == "master":
            licences = con.execute("SELECT de, libelle_de FROM lien_lu WHERE vers = ? AND nature = "
                                   "'compatible_reglementaire' ORDER BY libelle_de", (de,)).fetchall()
            if licences:
                morceaux = []
                for lic, lib_lic in licences:
                    c = _compat(con, lic, de)
                    enrs[c["id"]] = c
                    morceaux.append(f"{_ligne(c)} « {lib_lic} »")
                n = nb_licences_arrete(de)
                limite = V06_COMPAT_LIMITE.format(n=n, k=len(licences)) if n and n > len(licences) and _sabotage() != "liste_complete" \
                    else ""
                compat.append(f"- master « {lib_de} »{limite} : " + " ; ".join(morceaux))
    if directs:
        lignes += [_tete_minimales(noeud, len(directs), bool(voie_fiche), minimales), *directs]
    if ajoutes:
        lignes += [V06_AJOUTS, *ajoutes]
    if compat:
        lignes += [V06_COMPAT, *compat]
    for de in etapes:
        lignes += _etapes_v06(con, noeud, libelle, de, demande, niveau_eleve, enrs, valeurs)
    if voie_fiche and _sabotage() != "source_generale":
        voie_fiche["titre"] = f"fiche métier « {libelle} »"
        enrs[voie_fiche["id"]] = voie_fiche
        lignes.append(V06_VOIE_FICHE.format(id=_ligne(voie_fiche), texte=voie_fiche["texte"]))
    for rel, gabarit in (("non_reliees", V06_NON_RELIEES), ("salaire", V06_SALAIRE), ("marche", V06_MARCHE)):
        f = faits.get(rel)
        if f is None or _sabotage() == "vm_sans_textes":
            continue
        f["titre"] = f"fiche métier « {libelle} »"
        enrs[f["id"]] = f
        valeurs += f["valeurs"]
        if rel == "non_reliees":
            liste = " ; ".join(f"« {x['libelle']} »" for x in json.loads(f["texte"]))
            lignes.append(gabarit.format(id=_ligne(f), liste=liste, autres="autres " if minimales or etapes else ""))
        else:
            lignes.append(gabarit.format(id=_ligne(f), millesime=f["millesime"], texte=f["texte"]))
    if "salaire" not in faits or _sabotage() == "vm_sans_textes":
        lignes.append(V06_SANS_SALAIRE)
    texte = "\n".join(lignes)
    return texte, {**meta, "enregistrements": enrs}, valeurs


def _etapes_v06(con, noeud, libelle, de, demande, niveau_eleve, enrs, valeurs) -> list[str]:
    """Chaîne d'étapes vers un métier (licence, concours, M2E ; master, doctorat), lue à rebours puis écrite dans
    l'ordre, chaque étape et chaque fait avec son identifiant. M1 (11579) : une voie dont une étape porte une discipline
    que le nom demandé ne porte pas n'est pas rendue."""
    chaine, cur = [de], de
    while True:
        prec = con.execute("SELECT de, type_de FROM etape_lue WHERE vers = ? ORDER BY de", (cur,)).fetchall()
        if not prec:
            break
        if prec[0][1] == "diplome_national":
            chaine.insert(0, ("groupe", cur) if len(prec) > 1 else prec[0][0])
            break
        chaine.insert(0, prec[0][0])
        cur = prec[0][0]
    etapes_noeuds = [x for x in chaine if isinstance(x, str) and x.startswith("etape:")]
    discs = {_discipline_etape(n) for n in etapes_noeuds} - {None}
    if demande and discs and not (demande & discs) and _sabotage() != "voie_toutes_disciplines":
        return [VOIE_NON_RELIEE.format(metier=libelle, reliee=_libelles(discs), autre=_libelles(demande - discs))]
    morceaux, faits_lignes = [], []
    for k, x in enumerate(chaine):
        if isinstance(x, tuple):
            g = _groupe_etape(con, x[1])
            enrs[g["id"]] = g
            niv = {d["niveau"] for d in g["diplomes"]}
            niv = niv.pop() if len(niv) == 1 else "diplôme"
            morceaux.append(f"{_ligne(g)} {'une' if niv == 'licence' else 'un'} {niv} ({len(g['diplomes'])} mentions "
                            f"de {niv} de ma base y sont reliées) ; puis {g['vers']['libelle']}")
            continue
        if k == 0 or isinstance(chaine[k - 1], tuple):
            continue          # diplôme de départ, ou étape déjà nommée par le groupe de diplômes qui y mène
        e = _lien_etape(con, chaine[k - 1], x)
        enrs[e["id"]] = e
        morceaux.append(f"{_ligne(e)} {e['vers']['libelle']}")
    v = _voie(libelle, etapes_noeuds, noeud)
    em = _lien_metier(con, de, noeud, voie=v)
    enrs[em["id"]] = em
    morceaux.append(f"{_ligne(em)} le métier{_suffixe_voie(v, libelle, noeud)}")
    if isinstance(chaine[0], str) and chaine[0].startswith("dn:"):
        morceaux[0] = f"{_diplome(con, chaine[0])['niveau']} « {_diplome(con, chaine[0])['libelle']} » ; puis " + morceaux[0]
    lignes = [V06_ETAPES, " ; puis ".join(morceaux) + "."]
    for et in etapes_noeuds:
        fs = _faits_enr(con, et)
        if not fs:
            continue
        lignes.append(f"{_diplome(con, et)['libelle']} :")
        for f in fs:
            enrs[f["id"]] = f
            valeurs += f["valeurs"]
            fin = f" (disposition transitoire, jusqu'en {f['periode_fin']})" if f.get("periode_fin") else ""
            lignes.append(f"  {_ligne(f)} « {f['texte']} »{fin}")
            if f["relation"] == "transition":
                lignes += _public_transition(niveau_eleve)
    if em["texte"]:
        lignes.append(f"{_ligne(em)} accès au métier : « {em['texte']} »")
    return lignes
