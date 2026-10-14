"""Le vérificateur de chiffres (contrat du cerveau, section 6 ; CONTRAT-etape3, section 6). Déterministe.

Portée : pourcentages, euros, places, extraits par `src/eval/battery/numbers.py` (unités, tolérances et lecture des
tableaux du module, non modifié) ; et, depuis l'amendement v2 du contrat (25/09, relevé de Jarvis au palier 0 :
« 976 candidats » affiché sans contrôle alors que `candidats_ont_postule` est dans l'essentiel), les effectifs :
candidats, vœux, propositions, admis, inscrits, diplômés (tolérance 0,5 comme `critere_d`). Un chiffre est :
- `adosse`  : égal, à la tolérance, à une valeur de même unité rendue par un outil pendant la conversation ;
- `eleve`   : absent des résultats d'outils, mais écrit par l'élève dans la conversation (choix C4, Matteo 10783) ;
- `non_adosse` : ni l'un ni l'autre.

Étape 4 (CONTRAT-etape4, section 6), deux contrôles de plus, déterministes :
- libellé (6.1) : un chiffre adossé dont TOUS les porteurs imposent une portée (nationale) ou une période (par an, du
  cycle) que sa phrase contredit est « mal nommé » ;
- absence (6.2) : une phrase qui affirme qu'une formation n'existe pas, quand un résultat d'outil du tour était
  tronqué, avait des candidats non montrés, ou était vide.

Étape 6 (CONTRAT-etape6, section 5.3), trois contrôles de plus sur les faits de procédure, déterministes :
- C1, citation : chaque `[[id]]` doit être une section rendue par `chercher_connaissance` dans la conversation ;
- C2, nombres de la phrase citée : chaque date, durée ou compte d'une phrase qui cite une section doit être dans le
  texte d'une section citée par cette phrase, ou être un repère du prompt (phrase nommant son cursus), ou venir de
  l'élève ; sinon, réécriture (tant que la précision mesurée au palier 1 le permet, `C2_REECRIT`) ;
- C3, signal : les mêmes faits dans une phrase NON citée, non adossés, sont comptés et tracés, jamais réécrits
  (précision du prototype 7/53, CONTRAT-etape6 section 1.6).

Fil des maths, marche F2 (version v2g seulement, ordre 2026-10-04-1548) : un contrôle de plus, déterministe :
- C4, suite nommée : une mention de master du lexique de la base, nommée comme suite (juste après « master », ou en
  tête d'une puce en gras dans un bloc qui parle de masters), doit sortir d'un résultat de `suites` ou être la mention
  d'un master rendu dans la conversation ; sinon, réécriture, puis retrait de la ligne. Limite écrite : écoles,
  licences professionnelles et concours nommés comme suites ne sont pas vus. Mesure avant code (banc démo du 03/10,
  12 réponses de la prod) : Q3 marquée (secteurs MonMaster donnés comme suites d'une licence de maths), Q8 marquée
  et adossée (masters rendus par chercher_masters), 0 ailleurs.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `verificateur_laisse_passer` : tout chiffre est déclaré adossé ;
- `garder_phrase` : le retrait des phrases non adossées ne retire rien ;
- `libelle_laisse_passer` : aucun chiffre n'est déclaré mal nommé ;
- `absence_laisse_passer` : aucune absence n'est relevée ;
- `citation_laisse_passer` : aucune citation n'est déclarée invalide ;
- `nombres_cites_laisse_passer` : aucun nombre de phrase citée n'est relevé ;
- `url_encodee` : les URL de la liste « Sources » restent encodées (artefact « 3 % » du passage 1) ;
- `suite_laisse_passer` : C4 ne relève aucune suite ;
- `metier_laisse_passer` : C5 ne relève aucun métier ni aucune formulation interdite (v2h) ;
- `noms_libelles_seuls` : la table des noms des métiers revient aux libellés complets de la fiche (v2h, contrat Métiers
  v0.4) ; C5 ne voit plus « data scientist » (lu par `src.v2.metiers.table_noms`).
Leviers du lot correctif v0.5 (contrat Métiers, section 14), un par mécanisme, chacun rend le comportement d'avant :
- `sortie_melangee` (G1) : masters Onisep et licences compatibles du MESR sur une même ligne, jointes par « , » ;
- `c4_ignore_metiers` (G2) : C4 n'adosse plus les masters rendus par l'outil metiers ;
- `couple_laisse_passer` (G3) : C5 ne contrôle ni le couple (diplôme, métier), ni le niveau, ni l'attribution du couple ;
- `attribution_partout` (G4) : une marque de source compte n'importe où dans la réponse, négations comprises ;
- `voie_toutes_disciplines` (M1) : la voie du CAPES de maths est rendue pour tout nom de MET.85 ;
- `sans_mise_en_garde` (M2) : l'étape CAPES sans la mise en garde du contrat 5.2 ;
- `lot4_option_ignoree` (lot 4, correctif 2) : une option ou un parcours nommé dans `metiers` est ignoré, toutes les
  options du diplôme sont rendues ;
- `liste_complete` (M3) : la liste des diplômes d'un métier sans sa limite, et sans le relevé d'exhaustivité ;
- `source_generale` (M4) : la phrase générale de la v0.4 ter, sans la voie d'accès de la fiche Onisep ;
- `pluriels_et_formes` (M5) : ni pluriels ramenés au singulier, ni formes exclues ;
- `r2_partielle` (M6) : « débouché » et « mène à » ne sont plus relevés ;
- `temps_eleve_ignore` (M7) : ni public de la transition, ni relevés de temps (transition, ordre, MonMaster) ;
- `residus_gardes` (après la passe 1 du 06/10) : ni phrase dépendante d'une phrase retirée, ni sous-titre orphelin ;
- `r2_sans_substitution` : la table de substitutions R2 ne s'applique pas (tout part en réécriture, comme avant).
Leviers du contrat Métiers v0.6 (section 4.2) :
- `metiers_rendu_etroit` (F2) : un métier n'est adossé que s'il est rendu par metiers (définition v0.5) ;
- `r2_laisse_passer` (F6) : aucune des trois formes de sens n'est relevée.
- `metiers_ids_collision` : identifiants à 1 caractère, le contrôle de collision doit refuser le démarrage ;
- `rendu_sans_limite` : le rendu d'une citation n'écrit ni la limite de liste ni la voie reliée ;
- `source_onisep_absente` : la liste « Sources » n'ajoute pas l'Onisep quand un métier est nommé sans citation ;
- `metiers_sans_valeurs` : l'outil ne rend plus les montants de la rémunération en valeurs structurées.
Leviers du correctif hors ligne v0.6 (ordre 2026-10-07-1423, contrat v0.6, 8.8) :
- `c4_ignore_voies` : C4 n'adosse plus les masters écrits dans une voie d'accès Onisep rendue par metiers ;
- `c4_sans_garde_categorie` : C4 lit comme une suite toute tête de puce en gras qui commence par une mention, catégories
  comprises (« Finance et assurance ») ;
- `limite_par_paragraphe` : la phrase de limite revient après chaque paragraphe qui cite une liste limitée (avant C2).
"""
from __future__ import annotations

import os
import re

from src.eval.battery.numbers import _CLAIM, _TOLERANCE, NumberClaim, _to_float, _unit, extract_claims, table_numbers

SABOTAGES = ("fraction_laisse_passer", "fraction_sans_notion", "intro_ignoree", "effectif_cohorte_lu", "compte_candidats_rendu", "cs_sans_nature", "predecesseur_laisse_passer", "predecesseur_contexte_ligne", "verificateur_laisse_passer", "garder_phrase", "libelle_laisse_passer", "absence_laisse_passer",
             "citation_laisse_passer", "nombres_cites_laisse_passer", "url_encodee", "suite_laisse_passer",
             "metier_laisse_passer", "noms_libelles_seuls",
             "sortie_melangee", "c4_ignore_metiers", "couple_laisse_passer", "attribution_partout",
             "voie_toutes_disciplines", "sans_mise_en_garde", "liste_complete", "source_generale", "pluriels_et_formes",
             "r2_partielle", "temps_eleve_ignore", "residus_gardes", "r2_sans_substitution",
             "metiers_rendu_etroit", "r2_laisse_passer", "metiers_ids_collision", "rendu_sans_limite",
             "source_onisep_absente", "metiers_sans_valeurs", "c4_ignore_voies", "c4_sans_garde_categorie",
             "limite_par_paragraphe", "crochets_mal_formes_laisses", "lot4_option_ignoree",
             "predecesseur_portee_paragraphe", "cs_mention_ignoree", "relies_fige", "refus_generique",
             "comptes_non_controles", "prepa_sans_dispersion", "cs_sans_acces", "separateurs_laisses",
             "limite_redite", "periode_a_la_ligne", "motif_lecture_ignore",
             "absence_valeur_laisse_passer", "clairiere_citee",
             "annee_lue_comme_effectif", "sur_cent_lu_comme_effectif", "tirets_laisses")
REECRITURE = ("Ces chiffres ne sont dans aucun résultat d'outil de cette conversation : {liste}. Retire-les, ou "
              "appelle l'outil qui les donne.")
REECRITURE_LIBELLE = "Ces chiffres sont mal nommés ; l'outil les nomme ainsi, reprends ce nom : {liste}."
REECRITURE_ABSENCE = ("Tu affirmes une absence alors que {motif}. Dis exactement ce que tu as vérifié et ce que tu n'as "
                      "pas vérifié, ou cherche le reste : {phrases}")
# Constat 3.6 du contrat de l'étape 4 : 5 des 11 réécritures du vertical parlaient de la correction à l'élève.
REECRITURE_FIN = ("Réécris ta réponse complète. L'élève ne voit pas cette consigne : ne la mentionne pas, donne "
                  "directement ta réponse.")
REPONSE_VIDE = ("Je n'ai pas pu vérifier les chiffres de ma réponse avec les données officielles. Tu peux consulter "
                "directement la fiche officielle de la formation sur Parcoursup ou MonMaster, ou me reposer la "
                "question en précisant la formation et la ville.")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


TOLERANCE = {**_TOLERANCE, "effectif": 0.5}
_EFFECTIF = re.compile(r"(?<![\d.,])(\d{1,3}(?:[  ]\d{3})+|\d+)(?:[.,](\d+))?[  ]?"
                       r"(candidat(?:e?s)?|v(?:oe|œ)ux|propositions?|admise?s?|inscrite?s?|diplômée?s?)\b", re.IGNORECASE)
_LIBELLE_EFFECTIF = re.compile(r"candidat|v(?:oe|œ)ux|proposition|admis|inscrit|diplômé", re.IGNORECASE)


# B47 (BACKLOG) : « bacheliers 2022 inscrits » est une cohorte, pas un effectif de 2022, et « pour 100 inscrits » la base
# d'un pourcentage, pas un compte. Ces deux lectures sont écartées ; tout autre « N inscrits » reste un effectif. Mesures du
# 12/10 (docs/couverture/pass_las/mesures/b2_*) : au rebanc PASS/LAS, 5 brouillons et 3 phrases justes bloqués par elles ;
# sur 3 659 réponses archivées hors du lot (27 305 phrases, dont 610 avec un effectif), 0 phrase ne change de lecture.
# Levier `effectif_cohorte_lu` : elles redeviennent des effectifs, comme avant.
_COHORTE = re.compile(r"\bbacheli(?:er|ère)s?[  ]+$", re.IGNORECASE)
_BASE_CENT = re.compile(r"\b(?:pour|sur)[  ]+$", re.IGNORECASE)


# v2m (ordre 2026-10-14-1040) : une année précédée de « en », « session », « promotion »... n'est pas un effectif, même
# suivie d'un nom de personnes (« néo-bacheliers inscrits en 2022 admis en 2e année » était lu « 2022 admis »). Mesure :
# V-SAN-09.0 et V-SAN-16.0 du banc v2l (docs/v2/mesures/rejeu_calculer_v2l.json) ; au premier, l'en-tête de liste était
# retiré. Sans ces mots, « 2022 candidats » reste un effectif. Levier `annee_lue_comme_effectif`.
_ANNEE_AVANT = re.compile(r"\b(?:en|session|promotion|promo|rentrée|année|depuis)[  ]+$", re.IGNORECASE)


def _pas_un_effectif(ligne: str, m: re.Match, valeur: float) -> bool:
    avant = ligne[:m.start()]
    annee = 1900 <= valeur <= 2100 and float(valeur).is_integer()
    if annee and _sabotage() != "annee_lue_comme_effectif" and _ANNEE_AVANT.search(avant):
        return True
    if _sabotage() == "effectif_cohorte_lu":
        return False
    return ((annee and bool(_COHORTE.search(avant)))
            or (valeur == 100 and bool(_BASE_CENT.search(avant))))


def _unite_effectif(libelle: str) -> str | None:
    return "effectif" if _LIBELLE_EFFECTIF.search(libelle) else None


# Lot v2, voix A (Matteo 12275, retours de Jarvis du 13/10, (i)) : un pourcentage dit à l'oral, « 1 candidat sur 2 »,
# « plus de 9 diplômés sur 10 », « la moitié des admis ». Mesure du 13/10 (docs/v2/mesures/verif_voix_a.txt) : sur les 4
# réponses réécrites en voix A, ces formes étaient lues comme des effectifs (« 1 candidat ») et déclarées non adossées.
# Une fraction est adossée à un POURCENTAGE rendu par un outil, selon son qualificatif :
# - sans qualificatif, « environ », « près de », « à peu près », « quasiment » : à 2,5 points au plus ;
# - « presque » : au plus 2,5 points en dessous, jamais au-dessus ;
# - « plus de » : strictement au-dessus, sous la fraction suivante (N+1)/D ; « moins de » : l'inverse.
# Seuls les dénominateurs 2, 3, 4, 5 et 10, et un nom de personnes (ou aucun nom) : « j'ai lu 3 fiches sur 5 » reste un
# compte. En mots (« la moitié des candidats »), le nom de personnes est exigé : « la moitié des ECTS santé » n'est pas
# un pourcentage (rejeu du 13/10, F-QSAN-18). Unités : « frac~ », « frac- » (presque), « frac+ », « frac< », suivies
# de la classe de notion. Levier `fraction_laisse_passer`.
_MOTS_NOMBRE = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
                "neuf": 9, "dix": 10}
_QUALIF = (r"(?:\b(?P<q>environ|à peu près|a peu pres|près de|pres de|presque|quasiment|un peu plus de|plus de|"
           r"un peu moins de|moins de)\s+)?")
_PERSONNES = (r"(?:candidat(?:e?s)?|diplômée?s?|diplomee?s?|admise?s?|étudiante?s?|etudiante?s?|élèves?|eleves?|"
              r"inscrite?s?|(?:néo-|neo-)?bacheli(?:er|ère|ere)s?|sortante?s?|personnes?|jeunes?|apprentie?s?)")
_FRACTION = re.compile(_QUALIF + r"(?<![\d.,])\b(?P<n>\d{1,2}|un|une|deux|trois|quatre|cinq|six|sept|huit|neuf)\s+"
                       r"(?:(?P<nom>" + _PERSONNES + r")\s+)?sur\s+(?P<d>10|[2-5]|deux|trois|quatre|cinq|dix)\b"
                       r"(?![.,]\d|\s?%)", re.IGNORECASE)
_FRACTION_MOT = re.compile(_QUALIF + r"\b(?:la\s+)?(?P<f>moitié|moitie|deux tiers|un tiers|trois quarts|un quart)\s+"
                           r"(?:des|de ces|de leurs)\s+(?:\w+\s+)?(?P<nom>" + _PERSONNES + r")\b",
                           re.IGNORECASE)
# Le nom dit la notion : une fraction de « candidats » ne s'adosse qu'à un taux d'accès, de « diplômés » qu'à
# l'insertion, d'« admis » qu'à la composition des admis ou aux passages en santé. Mesure du 13/10 : sans ce lien,
# « plus de 9 diplômés sur 10 continuent leurs études » (calculé à la main dans la pièce, V-INF-01.0) s'adossait au taux
# d'accès de 96 % d'une licence. Sans nom, ou avec un nom général (étudiants, élèves, personnes), tout pourcentage.
_NOTION_FRACTION = (
    (re.compile(r"^candidat", re.I), ("taux_acces",)),
    (re.compile(r"^(?:dipl|sortant)", re.I), ("insertion",)),
    (re.compile(r"^(?:admis|bachel|n[ée]o)", re.I), ("repartition_admis", "part_", "passage_", "sies.")),
)
# v2m (ordre 2026-10-14-1040) : « 85 candidats sur 100 » et « sur 100 inscrits, 29 admis » sont un pourcentage dit
# autrement, pas un effectif (V-INF-21.0, V-SAN-21.0, V-SAN-11.0 du banc v2l ; aux deux premiers, la phrase était
# retirée). Contrôlé comme un pourcentage : sans qualificatif, à la tolérance d'un pourcentage (« frac= ») ; avec
# « environ », « plus de »..., comme une fraction. La notion suit le nom, comme pour les autres fractions. Levier
# `sur_cent_lu_comme_effectif`.
_SUR_CENT = re.compile(_QUALIF + r"(?<![\d.,])\b(?P<n>\d{1,2})\s+(?P<nom>" + _PERSONNES + r")\s+sur\s+100\b"
                       r"(?![.,]\d|\s?%)", re.IGNORECASE)
_SUR_CENT_TETE = re.compile(r"\bsur\s+100\s+(?:" + _PERSONNES + r")\b[^.;:\n]{0,60}?,\s+" + _QUALIF
                            + r"(?P<n>\d{1,2})\s+(?P<nom>" + _PERSONNES + r")\b", re.IGNORECASE)
_VALEUR_MOT = {"moitié": (1, 2), "moitie": (1, 2), "deux tiers": (2, 3), "un tiers": (1, 3), "trois quarts": (3, 4),
               "un quart": (1, 4)}
_UNITE_QUALIF = {None: "frac~", "environ": "frac~", "à peu près": "frac~", "a peu pres": "frac~", "près de": "frac~",
                 "pres de": "frac~", "quasiment": "frac~", "presque": "frac-", "plus de": "frac+",
                 "un peu plus de": "frac+", "moins de": "frac<", "un peu moins de": "frac<"}
TOLERANCE_FRACTION = 2.5


def _classe(nom: str | None) -> str:
    for k, (rx, _) in enumerate(_NOTION_FRACTION):
        if nom and rx.search(nom):
            return str(k)
    return "tous"


def _fractions(ligne: str) -> list[tuple[tuple[int, int], float, str, int]]:
    """(empan, pourcentage, unité, dénominateur) de chaque fraction orale de la ligne. L'unité porte le qualificatif et
    la classe de notion : « frac+:1 »."""
    out = []
    for m in _FRACTION.finditer(ligne):
        n = int(m["n"]) if m["n"].isdigit() else _MOTS_NOMBRE[m["n"].lower()]
        d = int(m["d"]) if m["d"].isdigit() else _MOTS_NOMBRE[m["d"].lower()]
        if 0 < n < d:
            u = f"{_UNITE_QUALIF[(m['q'] or '').lower() or None]}:{_classe(m['nom'])}"
            out.append((m.span(), 100 * n / d, u, d))
    for m in _FRACTION_MOT.finditer(ligne):
        n, d = _VALEUR_MOT[m["f"].lower()]
        u = f"{_UNITE_QUALIF[(m['q'] or '').lower() or None]}:{_classe(m['nom'])}"
        out.append((m.span(), 100 * n / d, u, d))
    if _sabotage() != "sur_cent_lu_comme_effectif":
        for rx in (_SUR_CENT, _SUR_CENT_TETE):
            for m in rx.finditer(ligne):
                n = int(m["n"])
                if 0 < n < 100:
                    q = (m["q"] or "").lower() or None
                    u = f"{'frac=' if q is None else _UNITE_QUALIF[q]}:{_classe(m['nom'])}"
                    out.append((m.span(), float(n), u, 100))
    return out


def est_fraction(unite: str) -> bool:
    return unite.startswith("frac")


def _notion_admise(unite: str, cle: str) -> bool:
    classe = unite.partition(":")[2]
    if classe in ("", "tous") or _sabotage() == "fraction_sans_notion":
        return True
    return cle.startswith(_NOTION_FRACTION[int(classe)][1])


def _fraction_adossee(unite: str, cible: float, pct: float) -> bool:
    unite = unite.partition(":")[0]
    """Le pourcentage rendu `pct` justifie-t-il la fraction dite (`cible` = N/D en %, `unite` = son qualificatif) ?
    Le dénominateur est relu dans la cible (pas de la fraction suivante) : 100/D, D parmi 2, 3, 4, 5, 10."""
    pas = min((100 / d for d in (2, 3, 4, 5, 10) if abs(round(cible * d / 100) - cible * d / 100) < 1e-9),
              default=10.0)
    if unite == "frac=":
        return abs(pct - cible) <= _TOLERANCE["pct"]
    if unite == "frac~":
        return abs(pct - cible) <= TOLERANCE_FRACTION
    if unite == "frac-":
        return cible - TOLERANCE_FRACTION <= pct <= cible
    if unite == "frac+":
        return cible < pct < cible + pas
    if unite == "frac<":
        return cible - pas < pct < cible
    return False


def _porteurs(c_unite: str, c_valeur: float, valeurs: list[dict]) -> list[dict]:
    """Valeurs rendues qui portent un chiffre : même unité à la tolérance, ou pourcentage qui justifie une fraction."""
    if est_fraction(c_unite):
        # v2m : un pourcentage calculé (`calculer`) porte la notion de ses opérandes, tous.
        return [v for v in valeurs if v["unite"] == "pct"
                and all(_notion_admise(c_unite, o["cle"]) for o in (v.get("operandes") or [v]))
                and _fraction_adossee(c_unite, c_valeur, v["valeur"])]
    return [v for v in valeurs if v["unite"] == c_unite and abs(v["valeur"] - c_valeur) <= TOLERANCE[c_unite]]


def chiffres(texte: str) -> list[NumberClaim]:
    """Chiffres contrôlés : ceux de `numbers.py` (pct, eur, places, tableaux compris), plus les effectifs, plus les
    pourcentages dits en fraction (lot v2)."""
    out = list(extract_claims(texte))
    for ligne in (texte or "").splitlines():
        fr = _fractions(ligne)
        for _, v, u, _d in fr:
            out.append(NumberClaim(v, u, ligne.strip()))
        for m in _EFFECTIF.finditer(ligne):
            if any(a <= m.start() < b for (a, b), *_ in fr):
                continue        # « 1 candidat » dans « 1 candidat sur 2 » n'est pas un effectif
            v = _to_float(m.group(1), m.group(2))
            if not _pas_un_effectif(ligne, m, v):
                out.append(NumberClaim(v, "effectif", ligne.strip()))
    out += [NumberClaim(v, u, ligne) for v, u, ligne in table_numbers(texte, _unite_effectif) if u == "effectif"
            and not any(c.unit == "effectif" and c.line == ligne and c.value == v for c in out)]
    return out


def _fmt(v: float, unite: str) -> str:
    if est_fraction(unite):
        return f"{round(v)} % dit en fraction"
    n = str(int(v)) if float(v).is_integer() else f"{v}".replace(".", ",")
    return n + {"pct": " %", "eur": " €", "places": " places", "effectif": ""}[unite]


def chiffres_eleve(messages: list[str]) -> list[tuple[float, str]]:
    return [(c.value, c.unit) for m in messages for c in chiffres(m)]


def verifier(texte: str, valeurs: list[dict], eleve: list[tuple[float, str]] | None = None) -> dict:
    """Statut de chaque chiffre du texte. `valeurs` : les valeurs structurées rendues par les outils."""
    eleve = eleve or []
    out = {"adosses": [], "eleve": [], "non_adosses": []}
    laisse_passer = _sabotage() == "verificateur_laisse_passer"
    fractions_libres = _sabotage() == "fraction_laisse_passer"
    for c in chiffres(texte):
        porteurs = [{"id": v["id"], "cle": v["cle"], "source_id": v["source_id"], "valeur": v["valeur"],
                     **({"operandes": v["operandes"]} if v.get("operandes") else {})}     # v2m : chiffre calculé
                    for v in _porteurs(c.unit, c.value, valeurs)]
        rec = {"valeur": c.value, "unite": c.unit, "ligne": c.line}
        if porteurs or laisse_passer or (fractions_libres and est_fraction(c.unit)):
            out["adosses"].append(rec | {"porteurs": porteurs, "ambigu": len({p["id"] for p in porteurs}) > 1})
        elif est_fraction(c.unit):
            out["non_adosses"].append(rec)       # l'élève ne dit pas de fraction que Claire reprendrait
        elif any(u == c.unit and abs(v - c.value) <= TOLERANCE[c.unit] for v, u in eleve):
            out["eleve"].append(rec)
        else:
            out["non_adosses"].append(rec)
    return out


# ── Libellé (CONTRAT-etape4, 6.1) ────────────────────────────────────────────────────────────
# Lot v2 (ii) : « toute la France », « France entière » disent aussi la portée nationale (V-INF-14.1 en voix A,
# « MIAGE, toute la France : 65 % », relevé à tort le 13/10, docs/v2/mesures/verif_voix_a.txt).
_NATIONAL = re.compile(r"\bnationa(?:l|le|ux|les)\b|\btoute la France\b|\bFrance enti[eè]re\b|\bdans toute la France\b",
                       re.IGNORECASE)
# B17 : un taux du BTS SN rendu pour un CIEL se dit du SN. Nommé : « systèmes numériques », le sigle SN (en capitales),
# « prédécesseur », ou le verbe de l'arrêté (« remplace », « remplacé »).
# Lot insertion (go de Matteo 12106) : même règle pour les deux BTS de santé renommés (arrêtés du 27/11/2024) ; l'ancien
# BTS est nommé par son nom, « analyses de biologie médicale » ou « BTS diététique » (pas « diététique et nutrition »).
_PREDECESSEUR = re.compile(r"syst[eè]mes? num[eé]riques|pr[ée]d[ée]cesseur|\bremplac|\bancien(?:ne)? BTS\b"
                           r"|analyses? de biologie m[eé]dicale|\bBTS di[eé]t[eé]tique\b(?! et nutrition)",
                           re.IGNORECASE)
_SIGLE_SN = re.compile(r"\bSN\b")
_PAR_AN = re.compile(r"par an\b|/\s?an\b|\bannuel", re.IGNORECASE)
# v2m : « sur 3 ans », « pour les 3 ans » n'y sont PAS ajoutés. Essai du 14/10 (rejeu des archives contre main) : 6
# relevés neufs, tous faux (« Sur 5 ans, ... contre 178 € par an » à V-INF-05.1). Limite publiée (BACKLOG) : un montant
# annuel dit « sur 3 ans » n'est pas relevé. Un total de `calculer` dit « par an » l'est (`_faute_de_libelle`).
_CYCLE = re.compile(r"du cycle|au total|pour tout le cycle|sur tout le cycle", re.IGNORECASE)


def _intro_de_liste(ligne: str, texte: str) -> str | None:
    """Lot v2 (ii), voix A : la phrase qui ouvre une liste (« Part des diplômés en emploi salarié en France 12 mois
    après : ») nomme une fois les chiffres de ses puces. Rend cette ligne si elle finit par « : », en remontant les
    puces contiguës ; None sinon. Levier `intro_ignoree`."""
    if _sabotage() == "intro_ignoree" or not _EST_PUCE.match(ligne):
        return None
    lignes = texte.split("\n")
    i = next((k for k, lg in enumerate(lignes) if lg.strip() == ligne.strip()), None)
    if i is None:
        return None
    j = i - 1
    while j >= 0 and _EST_PUCE.match(lignes[j]):
        j -= 1
    return lignes[j] if j >= 0 and lignes[j].rstrip().endswith(":") else None


def _contexte(ligne: str, texte: str, intro: bool = True) -> str:
    """La ligne du chiffre ; pour une ligne de tableau, l'en-tête du tableau en plus (la portée y est souvent) ; pour une
    puce, la phrase qui ouvre sa liste (lot v2 ; `intro=False` : la ligne seule, comme avant)."""
    if not ligne.strip().startswith("|"):
        intro = _intro_de_liste(ligne, texte) if intro else None
        return f"{intro}\n{ligne}" if intro else ligne
    bloc = []
    for lg in texte.split("\n"):
        if lg.strip().startswith("|"):
            bloc.append(lg)
            if lg.strip() == ligne.strip():
                return "\n".join(bloc[:2] + [ligne])
        else:
            bloc = []
    return ligne


_OUVRE_SECTION = re.compile(r"^\s*\*\*[^*]+\*\*.*:\s*$")


def _contexte_predecesseur(ligne: str, texte: str) -> str:
    """B17, correctif (Matteo 11887) : où un taux du SN peut être dit du SN. La ligne du chiffre, son paragraphe (lignes
    non vides contiguës, l'en-tête d'un tableau compris) et, pour une ligne de liste ou de tableau, la ligne qui
    introduit la liste : la dernière ligne ordinaire au-dessus, en remontant les lignes vides, les lignes de liste et
    les sous-titres, comme l'intro de C5. Mesure du rebanc du 08/10 : 9 brouillons relevés à tort, le SN nommé dans
    cette phrase (« Ces chiffres concernent le BTS Systèmes numériques [...] : » puis « - Taux d'emploi : 47 % »)."""
    if _sabotage() == "predecesseur_contexte_ligne":
        return _contexte(ligne, texte, intro=False)
    lignes = texte.split("\n")
    i = next((k for k, lg in enumerate(lignes) if lg.strip() == ligne.strip()), None)
    if i is None:
        return _contexte(ligne, texte)
    a, b = i, i
    while a > 0 and lignes[a - 1].strip():
        a -= 1
    while b + 1 < len(lignes) and lignes[b + 1].strip():
        b += 1
    morceaux = lignes[a:b + 1]
    if _EST_PUCE.match(ligne) or ligne.strip().startswith("|"):
        j = i - 1
        while j >= 0 and (not lignes[j].strip() or _EST_PUCE.match(lignes[j]) or lignes[j].strip().startswith("|")
                          or _TITRE.match(lignes[j])):
            j -= 1
        if j >= 0:
            morceaux = [lignes[j], *morceaux]
    if _sabotage() == "predecesseur_portee_paragraphe":
        return "\n".join(morceaux)
    # Suite du rebanc (Matteo 11894, CRITERE-suite-rebanc.md, A.1) : la section au-dessus du chiffre, du dernier titre
    # (compris) à la ligne du chiffre, jamais au-delà. Mesure du mini rebanc M3/M5 du 08/10 : 3 brouillons relevés
    # alors que le SN était nommé plus haut sous le même titre (P2 M3.1, P2 M3.2, P2 M5.1, ce dernier retiré).
    # Titre : `_TITRE`, ou une ligne qui commence en gras et finit par « : » (`_OUVRE_SECTION`, pour cette portée
    # seulement ; arbitrage de Jarvis après la mesure : sans elle, le tableau de P2 M3.2 du rebanc, sous
    # « **Comparaison avec l'option A du même lycée** (...) : », n'était plus relevé).
    s = i
    while s > 0 and not (_TITRE.match(lignes[s - 1]) or _OUVRE_SECTION.match(lignes[s - 1])):
        s -= 1
    s = s - 1 if s > 0 else 0
    return "\n".join([*lignes[s:i], *morceaux])


# Fin d'une proposition : « ; », parenthèse, tiret, ou « , » et « . » hors d'un nombre (« 12,50 € » ne coupe pas).
_COUPE = re.compile(r"[;()—–]|(?<!\d)[.,]|[.,](?!\d)")


def _periode_du_montant(ligne: str, valeur: float) -> str | None:
    """Lot v2l (constat 1 du banc v2k, V-SAN-08.1) : sur une ligne qui porte plusieurs montants, ce qui nomme la période
    de celui-ci. Chaque mention de période (« par an », « du cycle »...) va au montant de sa proposition (le plus proche
    s'il y en a plusieurs) ; sans montant dans sa proposition, au montant le plus proche, ou, placée avant le premier
    montant, aux montants qui n'en ont pas d'autre. Un montant écrit deux fois prend les mentions de ses deux places.
    None (lecture de toute la ligne, comme avant) : ligne de tableau, ou un seul montant. Mesure : le brouillon juste
    « 11 780 € par an, soit 35 340 € pour le cycle complet » était relevé (35 340 € « pas par an »), réécrit, puis
    retiré. Levier `periode_a_la_ligne`."""
    if _sabotage() == "periode_a_la_ligne" or ligne.strip().startswith("|"):
        return None
    montants = [m for m in _CLAIM.finditer(ligne) if _unit(m.group(3)) == "eur"]
    if len(montants) < 2:
        return None
    k = [i for i, m in enumerate(montants) if abs(_to_float(m.group(1), m.group(2)) - valeur) <= TOLERANCE["eur"]]
    if not k:
        return None
    coupes = [c.start() for c in _COUPE.finditer(ligne)]

    def proposition(pos: int) -> int:
        return sum(c < pos for c in coupes)

    tete, propres = [], []
    for p in [*_PAR_AN.finditer(ligne), *_CYCLE.finditer(ligne)]:
        voisins = [i for i, m in enumerate(montants) if proposition(m.start()) == proposition(p.start())]
        if not voisins and p.end() <= montants[0].start():
            tete.append(p.group(0))
            continue
        ecarts = {i: p.start() - m.end() if p.start() >= m.end() else m.start() - p.end()
                  for i, m in enumerate(montants) if i in voisins or not voisins}
        if min(ecarts, key=ecarts.get) in k:
            propres.append(p.group(0))
    return " ; ".join(propres or tete)


def _faute_de_libelle(porteur: dict, contexte: str, large: str | None = None,
                      periode: str | None = None) -> str | None:
    """Ce que la phrase contredit dans le libellé ou la portée du porteur, ou None. `large` : le contexte de la règle du
    prédécesseur (`_contexte_predecesseur`), les autres portées lisent `contexte`. `periode` : ce qui nomme la période
    du montant (`_periode_du_montant`), à la place de `contexte` pour la période seule."""
    lib = (porteur.get("libelle") or "").lower()
    if porteur.get("portee") == "nationale" and not _NATIONAL.search(contexte):
        return "chiffre national, dis-le national"
    vu = large if large is not None else contexte
    if (porteur.get("portee") == "predecesseur" and not (_PREDECESSEUR.search(vu) or _SIGLE_SN.search(vu))
            and _sabotage() != "predecesseur_laisse_passer"):
        ancien = porteur.get("predecesseur_nom")
        if ancien:  # lot insertion : biologie médicale, diététique et nutrition
            return f"chiffre de l'ancien {ancien}, le prédécesseur de ce BTS : nomme l'ancien BTS, ce n'est pas un chiffre du nouveau"
        return ("chiffre du BTS systèmes numériques (SN), le prédécesseur de ce BTS CIEL : nomme le SN, ce n'est pas un "
                "chiffre du CIEL")
    duree = contexte if periode is None else periode
    if lib.startswith("total sur"):     # v2m : total de `calculer` sur plusieurs années (son libellé cite ses opérandes)
        return "montant total sur plusieurs années, pas par an" if _PAR_AN.search(duree) else None
    if "du cycle" in lib and _PAR_AN.search(duree):
        return "montant pour tout le cycle, pas par an"
    if ("par an" in lib or "annuel" in lib) and _CYCLE.search(duree):
        return "montant par an, pas pour tout le cycle"
    return None


def mal_nommes(texte: str, adosses: list[dict], valeurs: list[dict]) -> list[dict]:
    """Chiffres adossés dont TOUS les porteurs imposent un libellé que la phrase contredit. Un porteur sans portée ni
    période (la plupart) ne contredit jamais rien : un chiffre ambigu entre une valeur nationale et une valeur de
    formation n'est pas relevé."""
    if _sabotage() == "libelle_laisse_passer":
        return []
    out = []
    for c in adosses:
        porteurs = _porteurs(c["unite"], c["valeur"], valeurs)
        ctx = _contexte(c["ligne"], texte)
        large = _contexte_predecesseur(c["ligne"], texte) if any(p.get("portee") == "predecesseur" for p in porteurs) \
            else None
        periode = _periode_du_montant(c["ligne"], c["valeur"]) if c["unite"] == "eur" else None
        if periode is not None and (intro := _intro_de_liste(c["ligne"], texte)):
            periode = f"{intro}\n{periode}"
        fautes = [_faute_de_libelle(p, ctx, large, periode) for p in porteurs]
        if porteurs and all(fautes):
            p = porteurs[0]
            out.append({"valeur": c["valeur"], "unite": c["unite"], "ligne": c["ligne"], "faute": fautes[0],
                        "libelle": p.get("libelle") or p["cle"], "portee": p.get("portee"), "id": p["id"]})
    return out


# ── Absence (CONTRAT-etape4, 6.2) ────────────────────────────────────────────────────────────
# Lexique fermé, étalonné sur les réponses du lot 0 de l'étape 3 (jamais sur le vertical ni le gate F) : voir
# docs/cerveau/etape4/mesures/etalonnage_absence.json.
_NOMS = (r"formations?|bts|buts?|licences?|masters?|pr[ée]pas?|cpge|classes? pr[ée]paratoires?|[ée]coles?|options?|"
         r"parcours|ifsi|pass|las|iut|lyc[ée]es?|[ée]tablissements?|instituts?|dipl[ôo]mes?|cursus|universit[ée]s?|"
         r"fac|dut|bachelors?")
_ABSENCE = re.compile(
    r"\baucun(?:e|s|es)?\s+(?:\w+\s+){0,2}?(?:" + _NOMS + r")\b"
    r"|\bil n['’]y a (?:pas|aucun\w*|plus)\s+(?:de |d['’]|d['’]autres? )?(?:\w+\s+){0,1}?(?:" + _NOMS + r")\b"
    r"|\b(?:" + _NOMS + r")\b[^.!?]{0,60}\bn['’]existe(?:nt)? pas\b"
    r"|\bje n['’]en (?:ai |trouve |vois )?(?:trouv\w* )?aucun"
    # Lot C, C5 (Matteo 10846) : « Aucune de ces 10 options » (F-HSAN-02) passait la fenêtre de 2 mots.
    r"|\baucun(?:e|s|es)?\s+d(?:e|es|u)\s+(?:(?:ces|les|mes|tes)\s+)?(?:\d+\s+)?(?:\w+\s+){0,1}?(?:" + _NOMS + r")\b",
    re.IGNORECASE)
# Ce que le prompt demande de dire (« non publié », « pas disponible », « aucun chiffre ») n'est pas une absence de
# formation, ni une absence niée (« ça ne veut pas dire qu'il n'y a pas de BTS », lot 0). Lot C, C5 : l'exclusion de
# l'étape 4 (« publi », « disponible », « chiffre », « donnée » n'importe où dans la phrase) écartait « dans les données
# officielles [...], aucun PASS de Lille n'affiche 6 % » (V-SAN-02). Étalonnage sur le lot 0 seulement : précision
# 9/13 = 69,2 % avant, 15/17 = 88,2 % après (docs/cerveau/lotC/mesures/absence_lotC.json).
_PAS_UNE_ABSENCE = re.compile(
    r"\b(?:non|pas|jamais)\s+(?:encore\s+)?(?:publi\w*|disponibles?|renseign\w*)"
    r"|ne veut pas dire|ne signifie pas"
    r"|\baucun(?:e|s|es)?\s+(?:\w+\s+){0,1}?(?:chiffres?|donn[ée]es?|taux|statistiques?)\b",
    re.IGNORECASE)


# Lot v2l, C2 (b) (V-SAN-02.0 du banc v2k : « ce chiffre de 6 % ne correspond à rien de ce que je trouve », non pris) :
# l'absence d'une VALEUR, dite sans nom de formation. Étalonnage sur le lot 0 seulement
# (docs/v2/mesures/etalonnage_absence_v2l.json) : 0 déclenchement de plus, précision inchangée (15 sur 17) ; le lot 0
# ne porte aucune de ces formes, la précision de l'ajout n'y est donc pas mesurable. Levier `absence_valeur_laisse_passer`.
_ABSENCE_VALEUR = re.compile(
    r"\bne\s+correspond(?:ent)?\s+[àa]\s+(?:rien|aucun\w*)\b"
    r"|\b(?:trouv\w*|vois|figur\w*|appara[iî]\w*)\s+nulle\s+part\b"
    r"|\baucun(?:e|s|es)?\s+n['’](?:affiche|atteint|donne|est\s+[àa]|a\s+(?:un|une|ce))\b",
    re.IGNORECASE)


def absences(texte: str) -> list[str]:
    """Phrases qui affirment qu'une formation n'existe pas (ou qu'aucune n'a une valeur). « non publié » et « non
    disponible » sont voulus par le prompt : ils ne comptent pas."""
    if _sabotage() == "absence_laisse_passer":
        return []
    out = []
    for ligne in (texte or "").split("\n"):
        for phrase in _PHRASE.split(ligne):
            pris = _ABSENCE.search(phrase) or (_sabotage() != "absence_valeur_laisse_passer"
                                               and _ABSENCE_VALEUR.search(phrase))
            if pris and not _PAS_UNE_ABSENCE.search(phrase):
                out.append(phrase.strip())
    return out


def phrases_portant(c: dict) -> list[str]:
    """Les phrases de la ligne d'un chiffre qui le portent (la ligne entière pour une ligne de tableau)."""
    ligne = c["ligne"]
    if ligne.strip().startswith("|"):
        return [ligne.strip()]
    tol = 1e-9 if est_fraction(c["unite"]) else TOLERANCE[c["unite"]]
    return [ph.strip() for ph in _PHRASE.split(ligne)
            if any(x.unit == c["unite"] and abs(x.value - c["valeur"]) <= tol for x in chiffres(ph))] or [ligne.strip()]


def motif_incomplet(outils_du_tour: list[dict]) -> str | None:
    """Pourquoi une absence ne peut pas être affirmée dans ce tour : un résultat tronqué, des candidats non montrés, ou
    une recherche vide. None si tout ce qui a été cherché a été vu."""
    raisons = []
    for o in outils_du_tour:
        m = o.get("meta") or {}
        if not o.get("execute") or o.get("erreur"):
            continue
        if o["nom"] in ("chercher_formations", "chercher_masters"):
            if m.get("tronque"):
                raisons.append(f"la recherche {o['nom']} était tronquée ({m.get('nb_resultats')} trouvées, "
                               f"{m.get('limite')} montrées)")
            elif m.get("nb_resultats") == 0:
                raisons.append(f"une recherche {o['nom']} était vide (0 dans la base ne veut pas dire 0 en réalité)")
        elif o["nom"] == "trouver_formation":
            if m.get("tronque"):
                # B23, correctif 1 : le nombre de candidats n'est plus redit au modèle (il compte les correspondances
                # partielles).
                raisons.append(f"trouver_formation a montré {m.get('montres', 10)} candidats sur {m.get('nb_candidats')}"
                               if _sabotage() == "compte_candidats_rendu" else
                               f"trouver_formation a montré {m.get('montres', 10)} candidats, d'autres ne sont pas montrés")
            elif m.get("nb_candidats") == 0:
                raisons.append("trouver_formation n'a rien trouvé (0 dans la base ne veut pas dire 0 en réalité)")
    if _sabotage() != "motif_lecture_ignore":
        raisons += _trouvees_non_lues(outils_du_tour)
    return " ; ".join(dict.fromkeys(raisons)) or None


def _trouvees_non_lues(outils_du_tour: list[dict]) -> list[str]:
    """Lot v2l, C2 (a) (V-SAN-02.0 du banc v2k) : par recherche trouver_formation (un nom, pas un chiffre), les formations
    rendues que le tour n'a ni lues (lire_fiche) ni reçues avec leurs chiffres d'un autre outil. Une raison par
    recherche, pour que la réécriture nomme les bonnes fiches. Mesure : à Lille, 13 options trouvées en entier, 10 lues ;
    sans la recherche tronquée du même tour, aucun motif, et l'absence « ce 6 % ne correspond à rien » n'aurait jamais
    été contrôlée. Levier `motif_lecture_ignore`."""
    ok = [o for o in outils_du_tour if o.get("execute") and not o.get("erreur")]
    vus = {i for o in ok for i in ((o.get("ids_rendus") or []) if o["nom"] == "lire_fiche" else [])} | {
        v.get("id") for o in ok for v in (o.get("valeurs") or [])}
    raisons = []
    for o in ok:
        if o["nom"] != "trouver_formation":
            continue
        non_lus = [i for i in (o.get("ids_rendus") or []) if i not in vus]
        if not non_lus:
            continue
        n, s_ = len(non_lus), "s" if len(non_lus) > 1 else ""
        noms = ", ".join(non_lus[:5]) + (", ..." if n > 5 else "")
        texte = (o.get("arguments") or {}).get("texte")
        raisons.append(f"{n} formation{s_} trouvée{s_} par trouver_formation"
                       + (f" « {texte} »" if texte else "")
                       + f" n'{'ont' if n > 1 else 'a'} pas été lue{s_} ({noms})")
    return raisons


def message_reecriture(non_adosses: list[dict], libelles: list[dict] | None = None,
                       absences_: list[str] | None = None, motif: str | None = None, procedure: str = "") -> str:
    morceaux = []
    if non_adosses:
        morceaux.append(REECRITURE.format(liste=", ".join(dict.fromkeys(_fmt(c["valeur"], c["unite"])
                                                                          for c in non_adosses))))
    if libelles:
        morceaux.append(REECRITURE_LIBELLE.format(liste=" ; ".join(dict.fromkeys(
            f"{_fmt(c['valeur'], c['unite'])} = « {c['libelle']} » ({c['faute']})" for c in libelles))))
    if absences_:
        morceaux.append(REECRITURE_ABSENCE.format(motif=motif, phrases=" | ".join(absences_)))
    if procedure:
        morceaux.append(procedure)
    return " ".join(morceaux + [REECRITURE_FIN])


_PHRASE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý0-9«*(\[-])")


def retirer_phrases(texte: str, valeurs: list[dict], eleve: list[tuple[float, str]] | None = None,
                    retirer_aussi: set[str] | None = None) -> tuple[str, list[str]]:
    """Retire chaque phrase (ou ligne de tableau) qui porte un chiffre non adossé, et chaque phrase de `retirer_aussi`
    (chiffre mal nommé, absence : CONTRAT-etape4, 6.1 et 6.2). Rend (texte, phrases retirées)."""
    if _sabotage() == "garder_phrase":
        return texte, []
    retirer_aussi = {x.strip() for x in (retirer_aussi or set())}
    retirees: list[str] = []
    lignes_out = []
    for ligne in texte.split("\n"):
        if (not verifier(ligne, valeurs, eleve)["non_adosses"] and not _ligne_tableau_fautive(ligne, texte, valeurs, eleve)
                and ligne.strip() not in retirer_aussi
                and not any(ph.strip() in retirer_aussi for ph in _PHRASE.split(ligne))):
            lignes_out.append(ligne)
            continue
        if ligne.strip().startswith("|"):
            retirees.append(ligne.strip())
            continue
        m = re.match(r"^(\s*(?:[-*•]|\d+[.)]|#+|>)\s+)?(.*)$", ligne)
        prefixe, corps = m.group(1) or "", m.group(2)
        gardees = []
        for phrase in _PHRASE.split(corps):
            if verifier(phrase, valeurs, eleve)["non_adosses"] or phrase.strip() in retirer_aussi:
                retirees.append(phrase.strip())
            elif phrase.strip():
                gardees.append(phrase.strip())
        if gardees:
            lignes_out.append(prefixe + " ".join(gardees))
    propre = re.sub(r"\n{3,}", "\n\n", "\n".join(lignes_out)).strip()
    return propre, retirees


# B34, lot ménage (go de Matteo 11956, règle étroite) : un compte « plus de / au moins / près de N » suivi d'un nom de
# compte ou de « dans ma base » n'entre dans aucune famille de `chiffres`. Mesure du 09/10 (mesures/
# b34_comptes_non_controles.py) : 466 comptes dans 372 réponses archivées, 2 contrôlés, 1 seul faux, « j'en vois plus
# de 50 dans ma base » pour 43 (mini rebanc C9, M1 p1), qu'aucune vérification n'avait relevé.
_NOMS_COMPTE = (r"formations?|lyc[ée]es?|[ée]tablissements?|pr[ée]pas?|BTS|BUT|licences?|masters?|[ée]coles?|fiches?|CS|"
                r"IFSI|m[ée]tiers?|dipl[ôo]mes?|certificats?|mentions?")
_COMPTE_APPROCHE = re.compile(
    r"\b(?:plus de|au moins|près de)\s+(\d{1,3}(?:[  ]\d{3})+|\d+)(?![.,]\d|\s?%|\s?€)"
    r"(?!\s+(?:ans?|mois|semaines?|jours?|heures?|places?|km|euros?)\b)"
    rf"(?:\s+[\w'’-]+){{0,3}}?\s+(?:{_NOMS_COMPTE}|dans ma base|dans mes sources)\b", re.IGNORECASE)
REECRITURE_COMPTES = ("Ces comptes ne figurent dans aucun résultat d'outil de ce tour : {liste}. Donne le nombre que "
                      "l'outil a rendu, avec ce qu'il compte (des formations, pas des lycées), ou retire-le.")


def _sans_espace_de_milliers(texte: str) -> str:
    return re.sub(r"(?<=\d)[  ](?=\d{3}\b)", "", texte)


def comptes_non_adosses(texte: str, textes_outils: list[str]) -> list[dict]:
    """Comptes approchés (« plus de 50 lycées ») dont le nombre n'est dans aucune sortie d'outil du tour : chacun avec
    la phrase qui le porte, découpée comme `retirer_phrases` la retire. Levier `comptes_non_controles`."""
    if _sabotage() == "comptes_non_controles":
        return []
    sorties = _sans_espace_de_milliers(" ".join(textes_outils))
    out = []
    for ligne in (texte or "").split("\n"):
        corps = re.match(r"^(\s*(?:[-*•]|\d+[.)]|#+|>)\s+)?(.*)$", ligne).group(2)
        for phrase in _PHRASE.split(corps):
            for m in _COMPTE_APPROCHE.finditer(phrase):
                n = int(re.sub(r"\D", "", m.group(1)))
                if not re.search(rf"(?<![\d,.]){n}(?![\d,]|\.\d)", sorties):
                    out.append({"valeur": n, "texte": m.group(0), "phrase": phrase.strip()})
    return out


def message_comptes(comptes: list[dict]) -> str:
    return REECRITURE_COMPTES.format(liste=", ".join(dict.fromkeys(f"« {c['texte']} »" for c in comptes))) \
        if comptes else ""


def _ligne_tableau_fautive(ligne: str, texte: str, valeurs: list[dict], eleve) -> bool:
    """Une ligne de tableau dont un nombre nu (unité lue dans l'en-tête) n'est pas adossé : lue dans son tableau."""
    if not ligne.strip().startswith("|"):
        return False
    bloc = []
    for lg in texte.split("\n"):
        if lg.strip().startswith("|"):
            bloc.append(lg)
            if lg == ligne:
                break
        else:
            bloc = []
    if len(bloc) < 3:
        return False
    en_tete = "\n".join([bloc[0], bloc[1], ligne])
    return any(ligne.strip() == c["ligne"] for c in verifier(en_tete, valeurs, eleve)["non_adosses"])


# ── Étape 6 : faits de procédure (CONTRAT-etape6, section 5.3) ────────────────────────────────
# C2 réécrit tant que sa précision n'est pas mesurée sous 90 % au palier 1 (section 5.3) ; sinon il est seulement tracé.
# Passage 1 du G6 (27/09) : précision 0/9, lue un par un (CONTRAT-etape6 6 ter.8) ; par la règle, publication seule
# (amendement v1.4, 6 ter.9, 3). C1 reste en réécriture.
C2_REECRIT = False
CITATION = re.compile(r"\[\[([A-Za-z0-9][A-Za-z0-9_.-]*)\]\]")
REECRITURE_CITATION = ("Ces références ne viennent d'aucun résultat de chercher_connaissance de cette conversation : "
                       "{liste}. Retire les phrases qui les portent, ou cherche la section qui les donne.")
REECRITURE_NOMBRES = ("Ces dates, durées ou nombres ne sont pas dans la section que ta phrase cite : {liste}. Reprends "
                      "ce que dit la section, tel qu'elle l'écrit.")
# Palier 0 (27/09, G6-CAL-02) : « vingt sous-vœux » de la section n'était pas lu, et C2 a relevé à tort le « 20 » de la
# réponse. Les nombres en lettres vont maintenant jusqu'à soixante.
_NOMBRES_MOTS = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
                 "neuf": 9, "dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15,
                 "seize": 16, "vingt": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60}
_N = r"(?<![\d])(?<!\d )(\d+|" + "|".join(sorted(_NOMBRES_MOTS, key=len, reverse=True)) + r")\b"
_MOIS = ("janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre", "novembre",
         "decembre")
_M = "(" + "|".join(_MOIS) + ")"
_FAITS = {
    "duree": re.compile(_N + r" (ans?|annees?|semestres?|mois|semaines?)\b"),
    "date": re.compile(r"\b(1er|\d{1,2}) " + _M + r"\b|\b" + _M + r" (20\d\d)\b"),
    "echeance": re.compile(r"\b(?:depuis|a partir de|des|jusqu a|avant) (?:la |l )?(?:rentree|session|campagne|annee)? ?"
                           r"(20\d\d)\b|\brentree (20\d\d)\b"),
    "compte": re.compile(_N + r" (voeux|sous voeux|tentatives?|candidatures?|fois|ects|credits)\b|\bechelon (\d)\b"),
}
_DATE_CHIFFRES = re.compile(r"\b(\d{1,2}) (\d{1,2}) (20\d\d)\b")
# Repères du prompt (section « Ce que tu dis sans chiffre ») : adossés seulement si la phrase nomme leur cursus.
REPERES = {("duree", "2 an"): r"\bbts\b|\bmaster|\bcpge\b|\bprepa|classe preparatoire",
           ("duree", "3 an"): r"\bbut\b|\blicence|infirmier|\bifsi\b",
           ("duree", "5 an"): r"ecole d ingenieur|prepa integree",
           ("echeance", "2026"): r"\bpass\b|\blas\b|sante|medecine|reforme",
           ("echeance", "2027"): r"\bpass\b|\blas\b|sante|medecine|reforme|voie unique",
           ("date", "avril 2026"): r"reforme|sante|voie unique"}


def _norm_texte(t: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFKD", (t or "").replace("œ", "oe").replace("Œ", "oe").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def faits_procedure(texte: str) -> list[tuple[str, str]]:
    """(unité, valeur) de chaque date, durée, échéance ou compte du texte, normalisés."""
    n = _norm_texte(CITATION.sub(" ", texte or ""))
    out = []
    for unite, motif in _FAITS.items():
        for m in motif.finditer(n):
            g = [x for x in m.groups() if x]
            if unite == "duree":
                u = {"an": "an", "ans": "an", "annee": "an", "annees": "an", "semestre": "semestre",
                     "semestres": "semestre", "mois": "mois", "semaine": "semaine", "semaines": "semaine"}[g[1]]
                out.append((unite, f"{_NOMBRES_MOTS.get(g[0], g[0])} {u}"))
            elif unite == "compte":
                if m.group(0).startswith("echelon"):
                    out.append((unite, f"echelon {g[-1]}"))
                else:
                    out.append((unite, f"{_NOMBRES_MOTS.get(g[0], g[0])} {re.sub(r's$', '', g[1])}"))
            elif unite == "echeance":
                out.append((unite, g[-1]))
            else:
                out.append((unite, " ".join(g)))
    for m in _DATE_CHIFFRES.finditer(n):
        j, mo, a = int(m.group(1)), int(m.group(2)), m.group(3)
        if 1 <= mo <= 12:
            out += [("date", f"{j} {_MOIS[mo - 1]}"), ("date", f"{_MOIS[mo - 1]} {a}")]
    return out


def _phrases(texte: str) -> list[str]:
    return [ph.strip() for ligne in (texte or "").split("\n") for ph in _PHRASE.split(ligne) if ph.strip()]


def _repere(u: str, v: str, phrase: str) -> bool:
    motif = REPERES.get((u, v))
    return bool(motif and re.search(motif, _norm_texte(phrase)))


def citations(texte: str) -> list[tuple[str, str]]:
    """(id cité, phrase) pour chaque citation `[[id]]` du texte."""
    return [(m.group(1), ph) for ph in _phrases(texte) for m in CITATION.finditer(ph)]


def citations_invalides(texte: str, rendues: set[str] | dict) -> list[dict]:
    """C1 : citations qui ne sont pas des sections rendues dans la conversation."""
    if _sabotage() == "citation_laisse_passer":
        return []
    return [{"id": i, "phrase": ph} for i, ph in citations(texte) if i not in rendues]


def nombres_hors_section(texte: str, sections: dict, messages_eleve: list[str] | None = None) -> list[dict]:
    """C2 : dans chaque phrase qui cite au moins une section rendue, les faits de procédure absents des sections qu'elle
    cite (ni repère nommant son cursus, ni fait écrit par l'élève)."""
    if _sabotage() == "nombres_cites_laisse_passer":
        return []
    eleve = {f for m in (messages_eleve or []) for f in faits_procedure(m)}
    out = []
    for ph in _phrases(texte):
        cites = [i for i in CITATION.findall(ph) if i in sections]
        if not cites:
            continue
        connus = {f for i in cites for f in faits_procedure(sections[i]["texte"])}
        for u, v in faits_procedure(ph):
            if (u, v) not in connus and (u, v) not in eleve and not _repere(u, v, ph):
                out.append({"unite": u, "valeur": v, "phrase": ph, "sections": cites})
    return out


def faits_non_cites(texte: str, textes_outils: list[str], messages_eleve: list[str] | None = None) -> list[dict]:
    """C3 (signal, jamais réécrit) : faits de procédure des phrases sans citation, adossés à rien (ni outil, ni élève,
    ni repère nommant son cursus)."""
    connus = {f for t in list(textes_outils) + list(messages_eleve or []) for f in faits_procedure(t)}
    out = []
    for ph in _phrases(texte):
        if CITATION.search(ph):
            continue
        for u, v in faits_procedure(ph):
            if (u, v) not in connus and not _repere(u, v, ph):
                out.append({"unite": u, "valeur": v, "phrase": ph})
    return out


_PUCE = re.compile(r"^\s*(?:[-*•]|\d+[.)]|#+|>)\s+")


def phrases_a_retirer_procedure(invalides: list[dict], nombres: list[dict]) -> set[str]:
    """Phrases à retirer au nettoyage. Amendement v1.10 (CONTRAT-etape6, 6 ter.17) : chaque phrase est donnée aussi sans
    sa puce de liste, parce que `retirer_phrases` compare les phrases du corps de la ligne, puce ôtée (E17 du lot 0 :
    « - Sur chaque fiche MonMaster... [[mm-info-plateau-03]] » n'était pas retirée)."""
    phrases = {x["phrase"] for x in invalides} | ({x["phrase"] for x in nombres} if C2_REECRIT else set())
    return phrases | {_PUCE.sub("", ph, count=1) for ph in phrases}


def message_citations(invalides: list[dict], nombres: list[dict]) -> str:
    morceaux = []
    if invalides:
        morceaux.append(REECRITURE_CITATION.format(liste=", ".join(dict.fromkeys(f"[[{x['id']}]]" for x in invalides))))
    if nombres and C2_REECRIT:
        morceaux.append(REECRITURE_NOMBRES.format(liste=", ".join(dict.fromkeys(
            f"« {x['valeur']} » (cite {', '.join(x['sections'])})" for x in nombres))))
    return " ".join(morceaux)


# v2m (ordre 2026-10-14-1040) : un document de Clairière (« Comment je fonctionne », « Repères et renvois ») n'est pas
# une source à montrer : la plateforme ne se cite pas elle-même. Mesure : « (Clairière) » dans 5 réponses v2l sur 79
# (docs/v2/mesures/clarte_v2m.json). Le marqueur part, le fait reste. Levier `clairiere_citee`.
ORGANISME_INTERNE = "Clairière"


def _source_montree(src: dict) -> bool:
    return src.get("organisme") != ORGANISME_INTERNE or _sabotage() == "clairiere_citee"


def ligne_source_procedure(x: dict, decoder=lambda u: u) -> str:
    """Ligne du bloc « Sources » pour une page de procédure. Lot v2 : un document de Clairière n'a pas de page publique
    (url vide) ; il se dit sans lien, avec sa date de relecture."""
    if not x.get("url"):
        return f"- {x['organisme']} : « {x['titre_page']} » (relu le {x['date_releve'][:10]})"
    return f"- {x['organisme']} : « {x['titre_page']} », {decoder(x['url'])} (relevé le {x['date_releve'][:10]})"


def rendre_citations(texte: str, sections: dict, sources: dict) -> tuple[str, list[dict]]:
    """E6-4 = a (Matteo 10878) : chaque `[[id]]` devient le nom de l'organisme entre parenthèses (une fois par phrase),
    et une liste « Sources » (titre de la page, lien, date de relevé) est ajoutée en fin de réponse. Une référence
    inconnue est ôtée (elle ne doit plus exister après C1 ; comptée par l'appelant)."""
    # Palier 0 (27/09) : la première version retouchait aussi le texte du modèle (espace avant « : » ôtée, parenthèse
    # du modèle fusionnée avec la citation). Seul le groupe de marqueurs et l'espace qui le précède sont remplacés.
    citees: list[str] = []
    groupe = re.compile(r"[ \t]*(?:\[\[[A-Za-z0-9][A-Za-z0-9_.-]*\]\][ \t]*)*\[\[[A-Za-z0-9][A-Za-z0-9_.-]*\]\]")

    def une_phrase(ph: str) -> str:
        vus: list[str] = []

        def remplacer(m):
            orgs = []
            for sid in CITATION.findall(m.group(0)):
                if sid not in sections:
                    continue
                src = sources[sections[sid]["source_id"]]
                if not _source_montree(src):
                    continue
                if sections[sid]["source_id"] not in citees:
                    citees.append(sections[sid]["source_id"])
                if src["organisme"] not in vus and src["organisme"] not in orgs:
                    orgs.append(src["organisme"])
            vus.extend(orgs)
            return f" ({', '.join(orgs)})" if orgs else ""
        return groupe.sub(remplacer, ph)

    def une_ligne(ligne: str) -> str:
        # Les séparateurs d'origine entre phrases sont gardés tels quels.
        morceaux = re.split(r"((?<=[.!?])\s+(?=[A-ZÀ-Ý0-9«*(\[-]))", ligne)
        return "".join(m if k % 2 else une_phrase(m) for k, m in enumerate(morceaux))

    corps = "\n".join(une_ligne(lg) if CITATION.search(lg) else lg for lg in (texte or "").split("\n"))
    if not citees:
        return corps, []
    from urllib.parse import unquote
    liste = [sources[s] for s in citees]
    # URL décodées (amendement v1.4, 6 ter.9, 4) : « compl%C3%A9mentaire » faisait lire « 3 % » au recompte de G8.
    decoder = unquote if _sabotage() != "url_encodee" else (lambda u: u)
    bloc = "\n".join(ligne_source_procedure(x, decoder) for x in liste)
    return corps.rstrip() + "\n\nSources :\n" + bloc, [{"source_id": x["source_id"], "url": x["url"]} for x in liste]


# ── C4, suites nommées (v2g) ───────────────────────────────────────────────────────────────
REECRITURE_SUITES = ("Ces suites ne viennent d'aucun résultat d'outil de cette conversation : {liste}. Appelle suites "
                     "pour les suites officielles d'une licence, ou retire-les.")
_PUCE_GRAS = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+\*\*([^*]+)\*\*")
_EST_PUCE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s")
_MASTER = re.compile(r"\bMASTERS?\b")


def _norme(texte: str) -> str:
    """Forme normée des mentions (celle de `src.collect.insertion.norme_libelle`, qui a construit le graphe)."""
    from src.collect.insertion import norme_libelle
    return norme_libelle(texte)


def suites_nommees(texte: str, lexique: dict[str, str]) -> list[dict]:
    """Mentions de master du lexique (forme normée -> libellé) nommées comme suites : juste après « master(s) » (avec
    « mention », « en », « de », « du », « des » au plus entre les deux), ou en tête d'une puce en gras dans un bloc
    dont la dernière ligne hors puce parle de masters. La mention la plus longue l'emporte."""
    if not lexique:
        return []
    alt = "|".join(re.escape(m) for m in sorted(lexique, key=len, reverse=True))
    apres = re.compile(rf"\bMASTERS? (?:MENTION |EN |DE |D |DU |DES )?({alt})\b")
    tete = re.compile(rf"^({alt})\b")
    out, bloc_master = [], False
    for ligne in (texte or "").split("\n"):
        if not ligne.strip():
            continue
        # v0.5 (contrat 17) : le texte se norme sans la coupure après « parcours » (règle des BUT d'InserSup), comme
        # pour C5 (`_norme_metier`) : « Le parcours conseillé : master Actuariat » rendait C4 aveugle. Le lexique des
        # mentions reste normé par `norme_libelle` (aucune mention de master ne contient PARCOURS, test).
        n = _norme_metier(ligne)
        if not _EST_PUCE.match(ligne):
            bloc_master = bool(_MASTER.search(n))
        # Phrase porteuse : la phrase pour « master X », la ligne entière pour une tête de puce (elle est la suite).
        trouvees = [(x, ph.strip()) for ph in _PHRASE.split(ligne) for x in apres.findall(_norme_metier(ph))]
        g = _PUCE_GRAS.match(ligne)
        if g and bloc_master and (m := tete.match(n_tete := _norme_metier(g.group(1)))) \
                and not _tete_de_categorie(n_tete, m, alt):
            trouvees.append((m.group(1), ligne.strip()))
        out += [{"norme": x, "mention": lexique[x], "phrase": ph} for x, ph in dict.fromkeys(trouvees)]
    return out


def _tete_de_categorie(tete_normee: str, debut: re.Match, alt: str) -> bool:
    """Une tête de puce en gras qui commence par une mention puis « et » ou « ou » suivi d'un mot qui n'ouvre aucune
    mention est une catégorie de métiers, pas une suite : « Finance et assurance » n'est pas le master Finance (relevé
    à tort au banc du 07/10, P2 Q1.1, `docs/metiers/mesures/rejeu_banc_0710.md`). Les têtes « mention — parcours » et
    « mention et mention » restent des suites. Une garde plus large (tête faite seulement de mentions, celle de F3)
    effaçait 8 vrais relevés de l'historique (« INFORMATIQUE — Cryptologie et sécurité informatique »), mesure du
    07/10."""
    if _sabotage() == "c4_sans_garde_categorie":
        return False
    reste = tete_normee[debut.end():].split()
    if not reste or reste[0] not in ("ET", "OU"):
        return False
    return not re.match(rf"(?:{alt})\b", " ".join(reste[1:]))


# Segment d'un texte de voie d'accès Onisep qui énumère des masters : de « Master(s) » au prochain niveau ou diplôme
# (« Master mention économétrie, statistiques ; mention mathématiques appliquées, statistiques ; ... Diplôme d'une des
# 3 écoles », MET.461).
_SEGMENT_MASTERS = re.compile(r"\bMASTERS?\b(.*?)(?=\bNIVEAU\b|\bDIPLOMES?\b|$)")


def masters_des_voies(textes: list[str], lexique: dict[str, str]) -> set[str]:
    """Mentions du lexique écrites dans l'énumération de masters d'un texte de voie d'accès Onisep rendu par l'outil
    (formes normées). C4 les tient pour adossées, comme F2 tient pour adossé un métier écrit par un outil : au banc du
    07/10, 6 relevés C4 sur 7, tous à tort, portaient sur ces masters (P1 Q6.1, P1 Q8.1, P3 Q2.1, P3 Q6.1, P3 Q8.1 x2 ;
    le 7e est la catégorie de P2 Q1.1, `_tete_de_categorie`). Seule l'énumération qui suit « master(s) » compte : une
    mention présente n'importe où dans le texte rendrait C4 aveugle (contre-vérification J, 07/10)."""
    if not lexique or _sabotage() == "c4_ignore_voies":
        return set()
    alt = re.compile(r"\b(" + "|".join(re.escape(m) for m in sorted(lexique, key=len, reverse=True)) + r")\b")
    out: set[str] = set()
    for t in textes:
        for seg in _SEGMENT_MASTERS.findall(_norme_metier(t)):
            out |= set(alt.findall(seg))
    return out


def suites_non_adossees(texte: str, lexique: dict[str, str], rendues: set[str]) -> list[dict]:
    """C4 : suites nommées dont la mention (normée) n'est dans aucun résultat d'outil de la conversation."""
    if _sabotage() == "suite_laisse_passer":
        return []
    rendues = {_norme(x) for x in rendues}
    return [x for x in suites_nommees(texte, lexique) if x["norme"] not in rendues]


def phrases_a_retirer_suites(fautes: list[dict]) -> set[str]:
    """Phrases porteuses, avec et sans leur puce (cf. phrases_a_retirer_procedure)."""
    phrases = {x["phrase"] for x in fautes}
    return phrases | {_PUCE.sub("", x, count=1) for x in phrases}


def message_suites(fautes: list[dict]) -> str:
    return REECRITURE_SUITES.format(liste=", ".join(dict.fromkeys(f"master {x['mention']}" for x in fautes))) \
        if fautes else ""



# ── C5 (v2h, contrat Métiers 6.5) : un métier nommé sort d'un résultat de l'outil metiers ─────────────────────
REECRITURE_METIERS = ("Ces métiers ne viennent d'aucun résultat d'outil de cette conversation : {liste}. Appelle metiers "
                      "pour les métiers d'un diplôme ou le chemin vers un métier, ou retire-les.")
REECRITURE_FORMULATIONS = ("Ces phrases présentent un métier comme un devenir observé des diplômés : {liste}. L'Onisep cite "
                           "un diplôme comme formation minimale pour exercer un métier, ce n'est pas ce que font les "
                           "diplômés. Écris « accessible avec ce diplôme, selon l'Onisep ».")
REECRITURE_ABSENCES = ("Ces phrases disent qu'un métier manque, alors qu'il est relié : {liste}. Appelle "
                       "metiers avec ce nom de métier, et reprends ce qu'il rend.")
REECRITURE_SENS = ("Ces métiers sont cités par l'Onisep : {liste}. Dis-le avec le sens de la source : ils sont « accessibles "
                   "avec ce diplôme, selon l'Onisep », qui le cite comme formation minimale pour exercer le métier ; "
                   "jamais « suffisante », et ce n'est pas ce que font les diplômés.")
# v0.4 ter (Matteo 11567) : la consigne d'attribution ne porte plus la phrase de sens (« formation minimale ») : au
# rejeu Q3 + Q4, elle a fait écrire « selon l'Onisep, le master M2E [...] formation minimale » pour un lien du ministère.
REECRITURE_ATTRIBUTION = ("Cite la source de ces métiers telle que l'outil metiers la donne pour chacun : {liste}. L'Onisep "
                          "pour un diplôme qu'il cite ; le ministère ou l'arrêté pour un chemin par étapes (concours, "
                          "master M2E, doctorat).")
REECRITURE_ATTRIBUTION_FAUTIVE = ("Ces phrases attribuent à l'Onisep, ou présentent comme « formation minimale », ce qui "
                                  "vient d'une autre source : {liste}. Les étapes (concours, master M2E) viennent de la "
                                  "source que l'outil indique ; « formation minimale » ne vaut que pour un diplôme que "
                                  "l'Onisep cite.")
# Formulations interdites dans une phrase qui nomme un métier (contrat Métiers, R2 et 9), texte minuscule sans accents.
# v0.4 (banc du 05/10, Q3 passe 3) : « formation suffisante » renverse le sens de la source (formation minimale).
_INTERDITES = re.compile(r"debouches? observ|les diplomes? (?:deviennent|devient|sont devenus)|\d+ ?% des diplomes"
                         r"|formations? suffisantes?|suffi(?:t|sent|ra) pour (?:exercer|devenir)")
# v0.4 bis (11562) : les formulations de SENS se cherchent sur toute la réponse dès qu'un métier y est nommé ; le
# pourcentage reste lié à la phrase qui nomme un métier (« 85 % des diplômés en emploi » est l'insertion InserSup d'une
# fiche, légitime à côté d'un métier ; il ne devient interdit que rapproché du métier, contrat Métiers R2).
_INTERDITES_REPONSE = re.compile(r"debouches? observ|les diplomes? (?:deviennent|devient|sont devenus)"
                                 r"|formations? suffisantes?|suffi(?:t|sent|ra) pour (?:exercer|devenir)")
# Une phrase qui dit un métier absent de la base (contrat Métiers v0.4, 6.5) : relevée seulement si le métier qu'elle
# nomme est dans le lexique, c'est-à-dire si l'outil le rend.
# Phrase de sens de la source (contrat Métiers v0.4 bis, 11562), texte minuscule sans accents.
_SENS = re.compile(r"formations? minimales?|accessibles? avec (?:ce|le|un|cette|ces) diplomes?")
_ABSENCE_BASE = re.compile(r"pas (?:encore )?reli|(?:pas|non) (?:encore )?recensee?s?|n'est pas dans (?:ma base|mes sources)|ne figure pas dans (?:ma base|mes sources)"
                           r"|pas dans (?:ma base|mes sources)|je n'ai pas (?:ce|de|le) metier"
                           r"|n'existe pas dans (?:ma base|mes sources)|(?:ma base|mes sources) ne (?:porte|contient)")


def _sans_accents(texte: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", texte or "").encode("ascii", "ignore").decode().lower()


def _norme_metier(texte: str) -> str:
    """Forme normée d'une phrase pour C5 : celle de `norme_libelle` SANS la coupure après « parcours » (règle des BUT
    d'InserSup). Avec elle, « ## Le parcours pour devenir prof de maths au lycée » devenait « LE » et le métier
    échappait à C5 (requête Q4 du 05/10, v0.4 ter ; mesuré : 1 tour sur 67 des bancs métiers). Aucun nom du lexique ne
    contient PARCOURS (vérifié par tests/test_metiers.py)."""
    import unicodedata
    s = unicodedata.normalize("NFKD", texte or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))


def metiers_nommes(texte: str, lexique: dict[str, tuple[str, str]]) -> list[dict]:
    """Métiers du lexique (forme normée -> (noeud, libellé)) nommés dans le texte, phrase par phrase, en mots entiers ;
    la forme la plus longue l'emporte."""
    if not lexique:
        return []
    alt = re.compile(r"\b(" + "|".join(re.escape(m) for m in sorted(lexique, key=len, reverse=True)) + r")\b")
    out = []
    for ligne in (texte or "").split("\n"):
        for ph in _PHRASE.split(ligne):
            for x in alt.findall(_norme_c5(ph, lexique)):         # v0.5 (M5) : pluriels ramenés au singulier
                out.append({"norme": x, "noeud": lexique[x][0], "metier": lexique[x][1], "phrase": ph.strip()})
    return list({(x["noeud"], x["phrase"]): x for x in out}.values())


def metiers_non_adosses(texte: str, lexique: dict[str, tuple[str, str]], rendus: set[str]) -> list[dict]:
    """C5 : métiers nommés dont le noeud n'est dans aucun résultat de metiers de la conversation."""
    if _sabotage() == "metier_laisse_passer":
        return []
    return [x for x in metiers_nommes(texte, lexique) if x["noeud"] not in rendus]


def _phrases(texte: str) -> list[str]:
    return [ph.strip() for ligne in (texte or "").split("\n") for ph in _PHRASE.split(ligne) if ph.strip()]


def formulations_interdites(texte: str, lexique: dict[str, tuple[str, str]]) -> list[dict]:
    """C5 : dès qu'un métier est nommé dans la réponse, TOUTE phrase de la réponse qui présente un métier comme un devenir
    observé des diplômés ou le diplôme comme une formation suffisante (v0.4 bis, Matteo 11562 : banc ciblé, Q3 passe 3,
    « ce diplôme est une formation suffisante » dans une phrase qui ne nommait aucun métier)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    nommes = metiers_nommes(texte, lexique)
    if not nommes:
        return []
    porteuses = {x["phrase"] for x in nommes}
    # v0.5 (passe 1 du 06/10, Q7.1) : une formulation niée dans sa proposition n'en est pas une (« ma base ne publie pas
    # de relevé des débouchés observés »).
    return [{**nommes[0], "phrase": ph} for ph in _phrases(texte)
            if _affirmee(ph, _INTERDITES_REPONSE) or (ph in porteuses and _affirmee(ph, _INTERDITES))]


# « ne » seul n'est pas une négation (« plus de débouchés qu'on ne le croit », ne explétif) ; « ne ... pas » l'est par
# « pas ». Phrases réelles du 06/10 (table R2).
_NEGATION_PROPOSITION = re.compile(r"\b(?:pas|sans|jamais|aucun|aucune|ni)\b")


def _affirmee(phrase: str, motif: re.Pattern) -> bool:
    """La formulation se trouve dans une proposition (découpée sur « , : ; — » et « mais », AVANT la mise sans accents,
    qui efface les tirets longs) qui ne porte pas de négation."""
    for prop in re.split(r"[,:;—–]|\bmais\b", phrase or ""):
        prop = _sans_accents(prop)
        if motif.search(prop) and not _NEGATION_PROPOSITION.search(prop):
            return True
    return False


def fausses_absences(texte: str, lexique: dict[str, tuple[str, str]]) -> list[dict]:
    """C5 (v0.4) : phrases qui disent absent de la base un métier que l'outil rend (banc du 05/10, Q5 passe 2 :
    « "data scientist" exactement n'est pas relié dans ma base »)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    return [x for x in metiers_nommes(texte, lexique) if _ABSENCE_BASE.search(_sans_accents(x["phrase"]))]


def phrases_a_retirer_metiers(fautes: list[dict]) -> set[str]:
    phrases = {x["phrase"] for x in fautes}
    return phrases | {_PUCE.sub("", x, count=1) for x in phrases}


def message_metiers(non_adosses: list[dict], interdites: list[dict], absences: list[dict] | None = None,
                    sans_source: list[dict] | None = None, sens: list[dict] | None = None,
                    fautives: list[dict] | None = None) -> str:
    parts = []
    if non_adosses:
        parts.append(REECRITURE_METIERS.format(liste=", ".join(dict.fromkeys(x["metier"] for x in non_adosses))))
    if interdites:
        parts.append(REECRITURE_FORMULATIONS.format(liste=" ; ".join(dict.fromkeys(f"« {x['phrase']} »"
                                                                                  for x in interdites))))
    if absences:
        parts.append(REECRITURE_ABSENCES.format(liste=" ; ".join(dict.fromkeys(f"« {x['phrase']} »" for x in absences))))
    if sans_source:
        parts.append(REECRITURE_ATTRIBUTION.format(liste=", ".join(dict.fromkeys(x["metier"] for x in sans_source))))
    if sens:
        parts.append(REECRITURE_SENS.format(liste=", ".join(dict.fromkeys(x["metier"] for x in sens))))
    if fautives:
        parts.append(REECRITURE_ATTRIBUTION_FAUTIVE.format(liste=" ; ".join(dict.fromkeys(f"« {x['phrase']} »"
                                                                                         for x in fautives))))
    return " ".join(parts)


# ── C5 v0.5 (contrat Métiers, section 14 ; audit du 06/10) ───────────────────────────────────────────────────────
# Une seule analyse par réponse : unités (phrases, avec leur paragraphe et leur ligne de liste), métiers et diplômes
# nommés dans chacune, sources citées affirmativement dans chacune. Les relevés lisent l'état de la conversation
# (`metiers_couples`, `metiers_niveaux`, `metiers_textes`, `metiers_sources`), jamais un mot pris n'importe où.
REECRITURE_COUPLES = ("Ces diplômes ne sont pas ceux que l'outil metiers a rendus pour ce métier : {liste}. Reprends "
                      "exactement les diplômes rendus pour chaque métier, ou retire-les.")
REECRITURE_NIVEAUX = ("Ces phrases donnent à un métier un niveau d'accès qui n'est pas celui que l'outil a rendu : {liste}. "
                      "Reprends le niveau rendu.")
REECRITURE_VOIE = ("Ces phrases donnent à la physique-chimie la voie du concours de mathématiques : {liste}. Seule la voie "
                   "des mathématiques est reliée ici ; dis que celle de la physique-chimie n'est pas encore reliée.")
REECRITURE_EXHAUSTIVITE = ("Ces phrases présentent comme complète une liste de diplômes que l'outil dit limitée au fil "
                           "des maths : {liste}. Dis que la liste est limitée.")
REECRITURE_TEMPS = ("Ces phrases présentent mal la voie du concours dans le temps : {liste}. Le CAPES vient avant le "
                    "master M2E ; le M2E se fait sur affectation (SIAL), pas sur MonMaster ; la voie à bac+5 est "
                    "transitoire (sessions 2026 et 2027) et ne concerne que les candidats déjà en master.")
_NEGATION = re.compile(r"\b(?:pas|non|sans|ni|jamais|aucun|aucune)\b")
_COMPAT = re.compile(r"compatib|liste officielle")
_MARQUES_V05 = {
    "onisep_ideo_fiches_metiers": re.compile(r"onisep"),
    "devenirenseignant_2026": re.compile(r"devenirenseignant|education nationale|ministere"),
    "arrete_doctorat_2016": re.compile(r"arrete (?:du 25 mai )?2016|formation doctorale|legifrance"),
    "annexe_compat_licence_master_2026": re.compile(r"compatib|liste officielle|arrete du 29|\bmesr\b"
                                                    r"|enseignement superieur"),
    # Lot 4 : programme national du BUT (liens ajoutés, liens_metiers_ajoutes.csv).
    "mesr_pn_but_2022": re.compile(r"programme national|\bmesr\b|enseignement superieur|ministere"),
}
_TERMES_ETAPE = re.compile(r"\b(CAPES|CONCOURS|M2E|INSPE|DOCTORAT|QUALIFICATION|HDR|AGREGATION)\b")
_NIVEAU_MOT = re.compile(r"\b(LICENCES?|MASTERS?|BUT|BTS|DUT)\b")
_LIAISON = {"MENTION", "EN", "DE", "D", "DU", "DES"}
_BAC = re.compile(r"bac ?\+ ?(\d)")
_MENE = re.compile(r"\bm[eè]n(?:e|ent|er|era|eront|ant)\s+(?:a|au|aux|vers)\b(?!\s+(?:un |une |le |la |les |l')?"
                   r"(?:master|licence|doctorat|concours|capes|m2e|bac)\b)")
# « les formations qui mènent à ce métier » : « mène à » vers un métier désigné sans son nom (passe 1, Q6.1, 06/10).
_MENE_METIER = re.compile(r"\bm[eè]n(?:e|ent|er|era|eront|ant)\s+(?:a|au|aux|vers)\s+(?:ce|ces|cet|cette|un|une|le|les|l')?\s*"
                          r"metiers?\b")
_R2_REPONSE = re.compile(r"\bdebouch\w*|juge(?:e|s|es)? suffisante?s?|diplomes? suffisants?"
                         r"|suffisante?s? pour (?:exercer|devenir|acceder)")
_EXHAUSTIF = re.compile(r"\b(?:seul(?:e|s|es)?|uniquement|que ces)\b.{0,40}\b(?:masters?|licences?|diplomes?"
                        r"|formations?|mentions?)\b")
_TRANSITION = re.compile(r"(?:concours|capes)\W+(?:\w+\W+){0,3}(?:a|au niveau|de niveau|apres un|avec un) "
                         r"(?:bac ?\+ ?5|master)|d.abord (?:par )?(?:le|un|ton) master|les deux (?:portes|voies|options)"
                         r"|(?:passer|presenter|tenter) (?:le |un )?(?:concours|capes) apres (?:le|ton|un) master")
_TRANSITION_DITE = re.compile(r"2026|2027|transitoire|deja en master|en cours de master|ne te concern")
_PUIS = re.compile(r"\bm2e\b.*\b(?:puis|ensuite|avant de|apres quoi)\b.*\b(?:capes|concours)\b")
_TITRE = re.compile(r"^\s*(?:#+\s.*|\*\*[^*]+\*\*\s*:?\s*)$")
_ETAPE_LIGNE = re.compile(r"^\s*(?:[-*•]\s|\d+[.)]\s|#+\s*\d+[.)]?\s|\*\*\s*\d+[.)])")


def _singulariser(n: str, vocab: set[str]) -> str:
    """M5 : « ACTUAIRES » se lit « ACTUAIRE » quand le singulier est un mot du lexique et le pluriel n'en est pas un."""
    if _sabotage() == "pluriels_et_formes":
        return n
    out = []
    mots = n.split()
    for k, w in enumerate(mots):
        # « Institut des actuaires », « tes enseignants-chercheurs » : une organisation, des personnes, pas un métier
        # visé (mesure du 06/10 sur les réponses historiques).
        avant1 = mots[k - 1] if k >= 1 else ""
        avant2 = mots[k - 2] if k >= 2 else ""
        if avant1 in _POSSESSIFS or (avant1 in ("DES", "DE", "D") and avant2 in _ORGANISATIONS):
            out.append(w)
            continue
        if w not in vocab:
            if w.endswith("AUX") and w[:-3] + "AL" in vocab:
                w = w[:-3] + "AL"
            elif w[-1:] in ("S", "X") and w[:-1] in vocab:
                w = w[:-1]
        out.append(w)
    return " ".join(out)


_ORGANISATIONS = {"INSTITUT", "ORDRE", "CONSEIL", "FEDERATION", "SYNDICAT", "SOCIETE", "CHAMBRE", "ASSOCIATION",
                  "COMPAGNIE", "COLLEGE", "UNION", "OBSERVATOIRE"}
_POSSESSIFS = {"TES", "VOS", "SES", "LEURS", "MES", "NOS"}
_VOCABS: dict[int, tuple[dict, set[str]]] = {}


def _vocab(lexique: dict) -> set[str]:
    k = id(lexique)
    if k not in _VOCABS or _VOCABS[k][0] is not lexique:
        _VOCABS[k] = (lexique, {w for f in lexique for w in f.split()})
    return _VOCABS[k][1]


def _norme_c5(texte: str, lexique: dict) -> str:
    return _singulariser(_norme_metier(texte), _vocab(lexique))


_RENVOI = re.compile(r"(?:renseigne[- ]toi|regarde|consulte|va voir|voir|cherche|rends[- ]toi)\s+(?:\w+\s+){0,3}$")


def _marque_affirmative(t: str, motif: re.Pattern) -> bool:
    """Une marque de source compte si elle n'est pas niée dans ses 4 mots d'avant (« je ne cite pas l'Onisep »), ni un
    renvoi (« renseigne-toi sur devenirenseignant.gouv.fr » : l'élève est envoyé vers la source, rien ne lui est
    attribué ; mesure du 06/10, bancs du 05/10, réponses honnêtes sur l'agrégation)."""
    for m in motif.finditer(t):
        avant = t[:m.start()]
        if not any(_NEGATION.fullmatch(w) for w in avant.split()[-4:]) and not _RENVOI.search(avant):
            return True
    return False


def sources_citees(phrase: str) -> set[str]:
    """Sources citées affirmativement dans une phrase. Le ministère d'une phrase qui parle de la liste de compatibilité
    est le MESR, pas l'Éducation nationale ; l'arrêté du doctorat n'est pas « l'arrêté » de la compatibilité."""
    t = _sans_accents(phrase)
    if _sabotage() == "attribution_partout":
        return {s for s, m in _MARQUES_V05.items() if m.search(t)}
    out = {s for s, m in _MARQUES_V05.items() if _marque_affirmative(t, m)}
    # Le ministère d'une phrase sur la compatibilité, ou le ministère de l'Enseignement supérieur, est le MESR.
    if "devenirenseignant_2026" in out and (_COMPAT.search(t) or "enseignement superieur" in t) \
            and not re.search(r"devenirenseignant|education nationale", t):
        out.discard("devenirenseignant_2026")
    return out


class AnalyseC5:
    """Analyse d'une réponse pour C5 v0.5. Portée d'une phrase (contrat 14.0) : elle, la précédente et la suivante du
    même paragraphe, et pour une ligne de liste, la ligne d'introduction de la liste."""

    def __init__(self, texte: str, lexique: dict[str, tuple[str, str]], diplomes: dict | None = None):
        self.texte, self.lexique, self.diplomes = texte or "", lexique, diplomes or {}
        self.unites: list[dict] = []
        para, intro = 0, None
        for ligne in self.texte.split("\n"):
            if not ligne.strip():
                para += 1                  # l'intro d'une liste survit à une ligne vide (v0.5, mesure du 06/10)
                continue
            puce = bool(_EST_PUCE.match(ligne))
            debut = len(self.unites)
            for ph in _PHRASE.split(ligne):
                if ph.strip():
                    self.unites.append({"phrase": ph.strip(), "para": para, "puce": puce, "intro": intro if puce else None,
                                        "ligne": ligne, "debut_ligne": debut})
            # Intro d'une liste : la dernière ligne ordinaire au-dessus d'elle, en remontant les lignes vides et les
            # sous-titres (« selon l'Onisep [...] : », ligne vide, « **Cœur du domaine** », liste). Mesure du 06/10 sur
            # les 12 premiers brouillons de la passe 1 : sans cela, 47 relevés sans_attribution sur 47 étaient faux.
            if not puce and not _TITRE.match(ligne):
                intro = list(range(debut, len(self.unites)))
        alt = (re.compile(r"\b(" + "|".join(re.escape(m) for m in sorted(lexique, key=len, reverse=True)) + r")\b")
               if lexique else None)
        alt_d = (re.compile(r"\b(" + "|".join(re.escape(m) for m in sorted(self.diplomes, key=len, reverse=True))
                            + r")\b") if self.diplomes else None)
        self._alt_d, self._lus = alt_d, {}
        for u in self.unites:
            n = _norme_c5(u["phrase"], lexique)
            u["metiers"] = [{"norme": x, "noeud": lexique[x][0], "metier": lexique[x][1]}
                            for x in (alt.findall(n) if alt else [])]
            masque = alt.sub(lambda m: " " * len(m.group(0)), n) if alt else n
            # Une mention sans niveau juste devant ne se lit que dans une énumération après « : », hors parenthèses
            # (« master MIASHS (maths et informatique appliquées...) » n'est pas un master Informatique).
            sans_parentheses = re.sub(r"\([^()]*\)", " ", u["phrase"])
            tete, _, nue = sans_parentheses.partition(":")
            nue = _norme_c5(nue, lexique)
            nue = alt.sub(lambda m: " " * len(m.group(0)), nue) if alt else nue
            u["diplomes"] = self._diplomes(masque, alt_d, nue, _norme_metier(tete) if nue else "")
            u["tete"] = []
            u["sources"] = sources_citees(u["phrase"])
            u["sans_accents"] = _sans_accents(u["phrase"])
        self.tetes_de_puce(alt, alt_d)

    def tetes_de_puce(self, alt, alt_d) -> None:
        """Ligne de liste « - **Informatique** (220 masters) et **Science des données** : data analyst, [...] » : les
        mentions de la tête (avant « : », hors parenthèses) portent chacun des métiers de la queue. Niveau : un mot de
        niveau de la tête, sinon de l'intro de la liste. Angle mort mesuré le 06/10 (passe 1, Q1.1 : le master
        Informatique crédité des métiers de Science des données, vu ni par C5 ni par le décideur)."""
        if not alt_d:
            return
        for u in self.unites:
            if not u["puce"] or ":" not in u["phrase"] or not u["metiers"]:
                continue
            tete_brute = u["phrase"].split(":", 1)[0]
            niv = _NIVEAU_MOT.findall(_norme_metier(tete_brute))
            if not niv:
                intro = " ".join(self.unites[j]["phrase"] for j in (u["intro"] or []))
                niv = _NIVEAU_MOT.findall(_norme_metier(intro))
            if not niv:
                continue
            tete = _norme_c5(re.sub(r"\([^()]*\)", " ", tete_brute), self.lexique)
            tete = alt.sub(lambda m: " " * len(m.group(0)), tete) if alt else tete
            # Une tête de catégorie (« Informatique et sécurité », « Data et IA — Science des données ») n'est pas une
            # liste de diplômes : la tête ne doit contenir que des mentions, reliées par « et », « ou », virgules, et
            # au plus un mot de niveau (mesure du 06/10 sur les bancs : 4 lignes relevées à tort sans cette condition).
            reste = alt_d.sub(" ", tete).split()
            if any(w not in ("ET", "OU", "MASTER", "MASTERS", "LICENCE", "LICENCES") for w in reste):
                continue
            niveau = niv[-1].rstrip("S").lower()
            for m in alt_d.finditer(tete):
                par_niveau = self.diplomes[m.group(1)]
                u["tete"].append({"forme": m.group(1), "niveau": niveau,
                                  "mentions": par_niveau.get(niveau) or set().union(*par_niveau.values())})

    def _diplomes(self, n: str, alt_d, nue: str, tete: str) -> list[dict]:
        """Diplômes nommés : « master X » (niveau explicite, n'importe où), ou mention nue d'une énumération après
        « : » (niveau hérité du dernier « master(s) » ou « licence(s) » de la phrase)."""
        if not alt_d:
            return []
        out, vues = [], set()
        for m in alt_d.finditer(n):
            avant = [w for w in n[:m.start()].split()]
            explicite = None
            for w in reversed(avant):
                if w in _LIAISON:
                    continue
                if _NIVEAU_MOT.fullmatch(w):
                    explicite = w.rstrip("S").lower()
                break
            if explicite:
                vues.add(m.group(1))
                par_niveau = self.diplomes[m.group(1)]
                out.append({"forme": m.group(1), "niveau": explicite,
                            "mentions": par_niveau.get(explicite) or set().union(*par_niveau.values())})
        avant_deux_points = [x.group(1) for x in _NIVEAU_MOT.finditer(tete)]
        fin = None
        for m in alt_d.finditer(nue):
            # Une mention nue est un élément d'énumération : en tête de ce qui suit « : », ou juste après une autre
            # mention, séparée au plus par « et » ou « ou » (« la mention Actuariat », « doctorat en mathématiques »,
            # « section mathématiques » n'en sont pas ; mesure du 06/10 sur les bancs du 05/10). Son niveau est
            # hérité d'un « master(s) » ou « licence(s) » placé avant elle.
            entre = nue[fin or 0:m.start()].split()
            adjacente = not entre if fin is None else all(w in ("ET", "OU") for w in entre)
            if not adjacente:
                continue
            # La chaîne ne s'allonge que d'un élément retenu : avant le 07/10, `fin` avançait aussi sur une mention
            # non adjacente, et « la voie sciences sociales et économie » faisait d'« économie » un master (P3 Q1.1 du
            # banc du 07/10, contre-vérification J).
            fin = m.end()
            avant = [x.group(1) for x in _NIVEAU_MOT.finditer(nue[:m.start()])] or avant_deux_points
            herite = avant[-1].rstrip("S").lower() if avant else None
            if m.group(1) in vues or not herite:
                continue
            par_niveau = self.diplomes[m.group(1)]
            out.append({"forme": m.group(1), "niveau": herite,
                        "mentions": par_niveau.get(herite) or set().union(*par_niveau.values())})
        return out

    def diplomes_du_texte(self, tx: str) -> set[tuple[str, str]]:
        """(niveau, forme) des diplômes écrits dans un texte rendu par l'outil (déjà normé)."""
        if tx not in self._lus:
            out = set()
            for m in (self._alt_d.finditer(tx) if self._alt_d else ()):
                niveaux = _NIVEAU_MOT.findall(tx[:m.start()])
                if niveaux:
                    out.add((niveaux[-1].rstrip("S").lower(), m.group(1)))
            self._lus[tx] = out
        return self._lus[tx]

    def voisines(self, i: int) -> list[int]:
        u, out = self.unites[i], []
        for j in (i - 1, i + 1):
            if 0 <= j < len(self.unites) and self.unites[j]["para"] == u["para"]:
                out.append(j)
        return out + list(u["intro"] or [])

    def metiers_de(self, i: int) -> list[dict]:
        """Métiers d'une unité : les siens, sinon ceux de la phrase précédente du paragraphe ou de l'intro de sa liste. Une
        ligne de liste n'emprunte jamais ceux d'une AUTRE ligne de liste, seulement ceux de son intro ou d'une phrase
        précédente de la MÊME ligne : chaque ligne est une affirmation à part (banc final du 06/10, 1er tour : « - **Master Informatique** : ta licence maths y donne aussi
        accès » héritait des métiers de la ligne précédente et devenait un faux couple, réécriture payée pour rien)."""
        if self.unites[i]["metiers"]:
            return self.unites[i]["metiers"]
        u = self.unites[i]
        precedente = [i - 1] if not u["puce"] or i - 1 >= u["debut_ligne"] else []     # même ligne : permis
        for j in [*precedente, *(self.unites[i]["intro"] or [])]:
            if 0 <= j < len(self.unites) and self.unites[j]["para"] == self.unites[i]["para"] and self.unites[j]["metiers"]:
                return self.unites[j]["metiers"]
        return []

    def sources_portee(self, i: int) -> set[str]:
        return set().union(self.unites[i]["sources"], *(self.unites[j]["sources"] for j in self.voisines(i)))


def _couples(etat_couples: dict, noeud: str) -> set[tuple[str, str]]:
    return {(c["niveau"], c["mention"]) for c in etat_couples.get(noeud, [])}


def _texte_source(textes: dict, noeuds: list[str], source: str) -> str:
    """Texte normé de ce qu'une source a dit pour ces métiers (tous les métiers rendus si la liste est vide)."""
    cibles = noeuds or list(textes)
    return " " + " ".join(_norme_metier(textes.get(n, {}).get(source, "")) for n in cibles) + " "


def _dans_texte(a: AnalyseC5, d: dict, tx: str) -> bool:
    """Le diplôme est écrit dans un texte rendu, au même niveau. Le texte se lit avec le même lexique que la réponse,
    la mention la plus longue d'abord, chacune au niveau du dernier mot de niveau qui la précède (« Master : datamining,
    statistiques, informatique » rend un master Informatique ; « master Mathématiques et informatique appliquées [...] »
    n'en rend pas ; « BUT Science des données » n'est pas rendu par un master de sciences des données)."""
    return (d["niveau"], d["forme"]) in a.diplomes_du_texte(tx)


_DIPLOME_PROCHE = re.compile(r"\b(?:licences?|masters?|l3|m1|m2|m2e|capes|concours|doctorats?|but|bts|dut|diplomes?)\b")


def bacs_du_metier(t: str) -> set[str]:
    """« bac+N » d'une phrase, sauf ceux qui disent le niveau d'un diplôme ou d'une étape (un mot de diplôme dans les 3
    mots qui précèdent : « le concours, qui demande une licence (bac +3) »). Mesure du 06/10 (passe 1, Q1.1) : sans cela,
    une phrase juste sur la voie du CAPES était retirée comme niveau faux du professeur (bac + 5)."""
    out = set()
    for m in _BAC.finditer(t):
        avant = " ".join(t[:m.start()].split()[-3:])
        if not _DIPLOME_PROCHE.search(avant):
            out.add(m.group(1))
    return out


def couples_et_niveaux(a: AnalyseC5, couples: dict, niveaux: dict, textes: dict | None = None) -> tuple[list[dict],
                                                                                                    list[dict]]:
    """G3 : un diplôme nommé avec son niveau dans la portée d'un métier rendu doit être un couple rendu pour l'un des
    métiers de l'unité ; un « bac+N » dit avec un métier doit être son niveau rendu."""
    if _sabotage() in ("metier_laisse_passer", "couple_laisse_passer"):
        return [], []
    fautes, niv = [], []
    for i, u in enumerate(a.unites):
        # Tête de puce : chaque couple (mention de la tête, métier de la queue) doit être rendu, un par un.
        for d in u.get("tete", []):
            for m in u["metiers"]:
                if m["noeud"] not in couples:
                    continue
                tx = " ".join(_texte_source(textes or {}, [m["noeud"]], s) for s in (textes or {}).get(m["noeud"], {}))
                if not any((d["niveau"], x) in _couples(couples, m["noeud"]) for x in d["mentions"]) \
                        and not _dans_texte(a, d, tx):
                    fautes.append({"phrase": u["phrase"], "metier": m["metier"], "noeud": m["noeud"],
                                   "diplome": f"{d['niveau']} {d['forme'].lower()}"})
        ms = [m for m in a.metiers_de(i) if m["noeud"] in couples]
        if ms:
            rendus = set().union(*(_couples(couples, m["noeud"]) for m in ms))
            # Rendu aussi : un diplôme que l'outil a écrit pour ce métier sous une source (voie d'accès de la fiche
            # Onisep : « Master : [...] informatique »). « Formation minimale » reste réservé au couple Onisep direct.
            tx = " ".join(_texte_source(textes or {}, [m["noeud"] for m in ms], s)
                          for s in {s for m in ms for s in (textes or {}).get(m["noeud"], {})})
            for d in u["diplomes"]:
                if not any((d["niveau"], x) in rendus for x in d["mentions"]) and not _dans_texte(a, d, tx):
                    fautes.append({"phrase": u["phrase"], "metier": ms[0]["metier"], "noeud": ms[0]["noeud"],
                                   "diplome": f"{d['niveau']} {d['forme'].lower()}"})
        bacs = bacs_du_metier(u["sans_accents"])
        for m in u["metiers"]:
            rendu = re.findall(r"\d", niveaux.get(m["noeud"], ""))
            if bacs and rendu and rendu[0] not in bacs:
                niv.append({"phrase": u["phrase"], "metier": m["metier"], "noeud": m["noeud"]})
    return fautes, niv


_INTRO_ETAPES = re.compile(r"etapes?|parcours|chemin|voie|concours")


def attributions_v05(a: AnalyseC5, couples: dict, textes: dict, minimale: set[str]) -> list[dict]:
    """G3, G4, M4 : une unité qui cite une source affirme ce que cette source a dit, selon ce que l'outil a rendu sous
    elle dans la conversation : chaque diplôme (dans la portée d'un métier) et chaque étape nommés doivent se lire dans
    un couple de cette source ou dans son texte rendu ; « formation minimale » avec un diplôme exige un couple Onisep
    direct. Sans métier dans la portée, seules les étapes se contrôlent, contre tout ce que la source a dit."""
    if _sabotage() in ("metier_laisse_passer", "couple_laisse_passer") or not textes:
        return []
    out = []
    for i, u in enumerate(a.unites):
        # Une ligne de liste sans source hérite de celle de sa ligne d'introduction (« Selon l'Onisep, les étapes :
        # 1. CAPES 2. M2E »).
        # Héritage de la source de l'intro : seulement si la ligne ne nomme aucune source elle-même, pas même par un
        # renvoi (« renseigne-toi sur devenirenseignant.gouv.fr ») ; et les termes d'étape ne s'héritent que d'une
        # intro qui parle d'étapes (« les étapes d'accès », « le parcours ») : « les métiers que l'Onisep cite pour
        # chacune » ne couvre pas « CAPES puis M2E » (mesure du 06/10 sur les bancs).
        nomme = any(m.search(u["sans_accents"]) for m in _MARQUES_V05.values())
        herite = not u["sources"] and not nomme and u["intro"]
        cites = u["sources"] or (set().union(*(a.unites[j]["sources"] for j in u["intro"])) if herite else set())
        intro_etapes = herite and any(_INTRO_ETAPES.search(a.unites[j]["sans_accents"]) for j in u["intro"])
        # Une phrase citée du corpus des procédures (« [[...]] ») relève de C1 et C2 ; la liste de compatibilité du MESR
        # ne parle d'aucune étape (mesure du 06/10 : phrases justes du banc A à Z retirées sans ces deux règles).
        if not cites or "[[" in u["phrase"]:
            continue
        ms = [m["noeud"] for m in a.metiers_de(i) if m["noeud"] in textes]
        n = _norme_metier(u["phrase"])
        textes_cites = {s: _texte_source(textes, ms, s) for s in cites}
        faute = None
        etapes_citees = {s: tx for s, tx in textes_cites.items() if s != "annexe_compat_licence_master_2026"}
        if herite and not intro_etapes:
            etapes_citees = {}
        for t in set(_TERMES_ETAPE.findall(n)) if etapes_citees else ():
            if not any(re.search(rf"\b{t}\b", tx) for tx in etapes_citees.values()):
                faute = t
        if ms and not faute:
            for d in u["diplomes"]:
                par_source = any((c["niveau"], c["mention"]) in {(d["niveau"], x) for x in d["mentions"]}
                                 and c["source"] in cites for m in ms for c in couples.get(m, []))
                dans_texte = any(_dans_texte(a, d, tx) for tx in textes_cites.values())
                if not (par_source or dans_texte):
                    faute = d["forme"].lower()
                    break
                if re.search(r"formations? minimales?", u["sans_accents"]) and not any(
                        c["minimale"] and c["mention"] in d["mentions"] and c["niveau"] == d["niveau"]
                        for m in ms for c in couples.get(m, [])):
                    faute = d["forme"].lower()
                    break
        if faute:
            out.append({"phrase": u["phrase"], "metier": "", "noeud": "", "terme": faute})
    return out


_LIGNE_SOURCE = re.compile(r"^\W*sources?\W*:", re.I)


def lignes_source(texte: str) -> list[str]:
    """Lignes dédiées à la source (« Source : Onisep, fiches métiers ») : une attribution de toute la réponse, comme
    la ligne de source de l'outil reprise par le code (contrat 14.0). Ce n'est pas un mot pris dans une phrase sans
    rapport (le cas de l'audit C, G3)."""
    return [x for x in (texte or "").split("\n") if _LIGNE_SOURCE.match(x)]


def attribution_portee(a: AnalyseC5, sources_metiers: dict, globales: set[str]) -> list[dict]:
    """G4 : chaque source du lien qui a rendu un métier est citée dans la portée de la phrase qui le nomme, ou par une
    ligne de source de l'outil reprise telle quelle (`globales` : sources de ces lignes)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    out = []
    for i, u in enumerate(a.unites):
        portee = a.sources_portee(i) | globales
        for m in u["metiers"]:
            if any(s not in portee for s in sources_metiers.get(m["noeud"], [])):
                out.append({**m, "phrase": u["phrase"]})
    return out


def sens_portee(a: AnalyseC5, minimale: set[str], sens_global: bool) -> list[dict]:
    """G4 : la phrase de sens (« formation minimale », « accessible avec ce diplôme ») dans la portée d'un métier rendu
    par un lien de l'Onisep, ou reprise telle quelle de l'outil."""
    if _sabotage() == "metier_laisse_passer" or sens_global:
        return []
    out = []
    for i, u in enumerate(a.unites):
        portee = [u["sans_accents"], *(a.unites[j]["sans_accents"] for j in a.voisines(i))]
        for m in u["metiers"]:
            if m["noeud"] in minimale and not any(_SENS.search(t) for t in portee):
                out.append({**m, "phrase": u["phrase"]})
    return out


def sens_hors_onisep(a: AnalyseC5, minimale: set[str], rendus: set[str]) -> list[dict]:
    """v0.4 ter (11567), repris : « formation minimale » ou « accessible avec ce diplôme » dans une phrase qui nomme un
    métier rendu par une autre source qu'un lien de l'Onisep (le M2E du professeur de maths, rejeu Q3 + Q4)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    return [{"phrase": u["phrase"], "metier": "", "noeud": ""} for u in a.unites
            if _SENS.search(u["sans_accents"]) and {m["noeud"] for m in u["metiers"]} & (rendus - minimale)]


def voie_hors_discipline(a: AnalyseC5) -> list[dict]:
    """M1 : une forme du métier qui ne porte que la physique-chimie, avec une étape de maths."""
    if _sabotage() in ("metier_laisse_passer", "voie_toutes_disciplines"):
        return []
    from src.v2.metiers import disciplines
    out = []
    for u in a.unites:
        for m in u["metiers"]:
            if disciplines(m["norme"]) == {"physique-chimie"} and re.search(r"math", u["sans_accents"]) \
                    and re.search(r"capes|concours|section", u["sans_accents"]):
                out.append({**m, "phrase": u["phrase"]})
    return out


def exhaustivite(a: AnalyseC5) -> list[dict]:
    """M3 : « seuls ces masters » dit d'un métier dont l'outil donne une liste limitée au fil des maths."""
    if _sabotage() in ("metier_laisse_passer", "liste_complete"):
        return []
    return [{**u["metiers"][0], "phrase": u["phrase"]} for u in a.unites
            if u["metiers"] and _EXHAUSTIF.search(u["sans_accents"]) and not _LIMITE_LISTE_METIERS.search(
                                                                                        u["sans_accents"])]


def r2_v05(a: AnalyseC5) -> list[dict]:
    """M6 : R2 entière. « débouché » et « jugé suffisant » partout dans une réponse qui nomme un métier ; « mène à »
    (hors suite d'études : master, licence, doctorat, concours) dans une phrase qui nomme un métier."""
    if _sabotage() in ("metier_laisse_passer", "r2_partielle") or not any(u["metiers"] for u in a.unites):
        return []
    premier = next(u["metiers"][0] for u in a.unites if u["metiers"])
    # « je n'ai pas de relevé des débouchés » dit une absence, pas un devenir (Q7, banc A à Z, mesure du 06/10).
    # R2 reste entière (« débouché » partout) : l'option « dans la portée d'un métier » a échoué au critère écrit par
    # Jarvis avant la mesure (06/10, docs/metiers/mesures/r2_option_portee.json).
    return [{**premier, "phrase": u["phrase"]} for u in a.unites
            if _marque_affirmative(u["sans_accents"], _R2_REPONSE)
            or (u["metiers"] and _MENE.search(u["sans_accents"])) or _MENE_METIER.search(u["sans_accents"])]


def temps_eleve(a: AnalyseC5) -> list[dict]:
    """M7 (b, c, d) : voie bac+5 présentée sans ses dates ni son public ; M2E avant le CAPES ; M2E sur MonMaster."""
    if _sabotage() in ("metier_laisse_passer", "temps_eleve_ignore"):
        return []
    out = []
    for i, u in enumerate(a.unites):
        t = u["sans_accents"]
        # La voie transitoire est celle du concours de professeur : « les deux voies » (PASS et LAS, prépa et licence)
        # ou « un concours après un master » (magistrat) n'en sont pas (mesure du 06/10 sur les réponses historiques :
        # 66 réponses relevées à tort sans condition, 5 avec « capes ou concours »).
        if _TRANSITION.search(t) and re.search(r"\b(?:capes|m2e|profs?|professeurs?|professorat)\b|enseign", t) \
                and not _TRANSITION_DITE.search(t):
            out.append({"phrase": u["phrase"], "metier": "", "noeud": ""})
        elif _PUIS.search(t):
            out.append({"phrase": u["phrase"], "metier": "", "noeud": ""})
        elif "monmaster" in t and any(re.search(r"\bm2e\b", a.unites[j]["sans_accents"]) for j in [i, i - 1]
                                      if 0 <= j and a.unites[j]["para"] == u["para"]):
            k = t.index("monmaster")
            if not any(_NEGATION.fullmatch(w) for w in t[:k].split()[-4:]):
                out.append({"phrase": u["phrase"], "metier": "", "noeud": ""})
    lignes = [l for l in a.texte.split("\n") if _ETAPE_LIGNE.match(l)]
    m2e = next((k for k, l in enumerate(lignes) if re.search(r"\bm2e\b", _sans_accents(l))), None)
    capes = next((k for k, l in enumerate(lignes) if re.search(r"\bcapes\b|\bconcours\b", _sans_accents(l))), None)
    if m2e is not None and capes is not None and m2e < capes:
        out.append({"phrase": lignes[m2e].strip(), "metier": "", "noeud": ""})
    return out


_ANAPHORE = re.compile(r"^(?:c'est|c’est|ce n'est|ce n’est|cela|ça|ceci|celui-ci|celle-ci|ceux-ci|celles-ci)\b", re.I)


def phrases_dependantes(texte: str, a_retirer: set[str]) -> set[str]:
    """Phrases qui commentent une phrase retirée : la suivante du même paragraphe, si elle s'ouvre sur une anaphore
    (« C'est le versant appliqué des maths [...] » après la phrase retirée ; passe 1, Q10.2, 06/10)."""
    if _sabotage() == "residus_gardes":
        return set()
    out, retirees = set(), {x.strip() for x in a_retirer}
    for para in re.split(r"\n\s*\n", texte or ""):
        phrases = [ph.strip() for ligne in para.split("\n") for ph in _PHRASE.split(ligne) if ph.strip()]
        for k in range(1, len(phrases)):
            if (phrases[k - 1] in retirees or phrases[k - 1] in out) and _ANAPHORE.match(phrases[k]):
                out.add(phrases[k])
    return out


def titres_orphelins(texte: str) -> str:
    """Retire un sous-titre resté sans contenu après un retrait (rien, ou seulement une ligne « Source : », jusqu'au
    sous-titre suivant) : passe 1, Q1.1, « **L'enseignement** » suivi de sa seule source."""
    if _sabotage() == "residus_gardes":
        return texte
    lignes = (texte or "").split("\n")
    garder = [True] * len(lignes)
    for i, l in enumerate(lignes):
        if not _TITRE.match(l):
            continue
        j, contenu = i + 1, []
        while j < len(lignes) and not _TITRE.match(lignes[j]):
            if lignes[j].strip():
                contenu.append(j)
            j += 1
        if all(_LIGNE_SOURCE.match(lignes[k]) for k in contenu):
            garder[i] = False
            for k in contenu:
                garder[k] = False
    return re.sub(r"\n{3,}", "\n\n", "\n".join(l for l, g in zip(lignes, garder) if g)).strip()


_ABSENCE_REMUNERATION = re.compile(r"(?:je n.ai pas|pas de|aucun)\b.{0,40}\b(?:montant|chiffre)\b.{0,40}\bremunera")


def absence_remuneration(a: AnalyseC5, textes: dict) -> list[dict]:
    """Fausse absence (passe 1, Q4.1) : « je n'ai pas de montant officiel de cette rémunération » alors que l'outil a
    rendu le montant (fait d'étape du M2E, « environ 1 400 € nets/mois »). Le salaire d'un métier n'est pas visé (R3 :
    « pas de chiffre officiel de salaire » est juste)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    rendu = any("€" in t for v in textes.values() for t in v.values())
    return [{"phrase": u["phrase"], "metier": "", "noeud": ""} for u in a.unites
            if rendu and _ABSENCE_REMUNERATION.search(u["sans_accents"])] if rendu else []


# ── Table fermée de substitutions R2 (validée ligne par ligne par Jarvis le 06/10, contrat 17) ─────────────────────
# T1 : « débouchés » au pluriel après un déterminant -> « métiers accessibles » (« ces débouchés » -> « ces métiers »),
# qualificatifs retirés, seulement si le mot suivant garde la phrase lisible ; T2 : « formation(s) suffisante(s) » ->
# « formation(s) minimale(s) », seulement dans un contexte Onisep. Occurrences affirmatives seulement. Hors table
# (réécriture) : « débouché » au singulier, « débouche sur », « les vrais débouchés », « mène à » + métier.
_QUALIF_R2 = r"(?:\s+(?:solides|«\s*maths\s*»|des\s+maths|types|typiques))?"
_SUITE_R2 = r"(?=\s*(?:[.,;:!?)»*]|$|se\b|s['’]|passent\b|demandent\b|qu['’]|qui\b|sont\b|de\b|des\b|appuyées\b))"
_T1_CES = re.compile(r"\b([Cc]es)\s+débouchés" + _QUALIF_R2 + _SUITE_R2)
_T1 = re.compile(r"\b(des|les|de|aux|autres|Autres|nos|vos|tes)\s+débouchés" + _QUALIF_R2 + _SUITE_R2)
_T2 = re.compile(r"\bformation(s?) suffisante(s?)\b")
_CETTE_LISTE = re.compile(r"^\W*cette liste\b", re.I)


def substituer_r2(texte: str, onisep_rendu: bool, minimale: set[str], lexique: dict) -> tuple[str, list[dict]]:
    """Applique la table aux phrases où la forme est affirmée. `onisep_rendu` : un lien de l'Onisep a été rendu dans la
    conversation (sinon T1 ne s'applique pas : « métiers accessibles » n'aurait pas de source à reprendre, et la phrase
    part en réécriture). T2 seulement si la phrase nomme l'Onisep, est dans la portée d'un métier rendu par un lien
    Onisep, ou commence par « cette liste » alors qu'un tel lien a été rendu. Rend (texte, substitutions)."""
    if _sabotage() == "r2_sans_substitution":
        return texte, []
    a = AnalyseC5(texte, lexique)
    subs: list[dict] = []
    remplace: dict[str, str] = {}
    for i, u in enumerate(a.unites):
        ph = u["phrase"]
        nouveau = ph
        if onisep_rendu and _affirmee(ph, re.compile(r"debouches")):
            for rx, f in ((_T1_CES, lambda m: f"{m.group(1)} métiers"), (_T1, lambda m: f"{m.group(1)} métiers accessibles")):
                avant = nouveau
                nouveau = rx.sub(f, nouveau)
                if nouveau != avant:
                    subs.append({"regle": "T1", "avant": avant, "apres": nouveau})
        if _T2.search(nouveau) and _affirmee(nouveau, re.compile(r"formations? suffisantes?")):
            portee = [m["noeud"] for j in [i, *a.voisines(i)] for m in a.unites[j]["metiers"]]
            contexte = ("onisep" in u["sans_accents"] or any(n in minimale for n in portee)
                        or (bool(_CETTE_LISTE.match(ph)) and bool(minimale)))
            if contexte:
                avant = nouveau
                nouveau = _T2.sub(lambda m: f"formation{m.group(1)} minimale{m.group(2)}", nouveau)
                subs.append({"regle": "T2", "avant": avant, "apres": nouveau})
        if nouveau != ph:
            remplace[ph] = nouveau
    for ancien, nouveau in remplace.items():
        texte = texte.replace(ancien, nouveau, 1)
    return texte, subs


def message_metiers_v05(couples: list[dict], niveaux: list[dict], voie: list[dict], exh: list[dict],
                        temps: list[dict]) -> str:
    parts = []
    if couples:
        parts.append(REECRITURE_COUPLES.format(liste=" ; ".join(dict.fromkeys(f"{x['diplome']} pour {x['metier']}"
                                                                            for x in couples))))
    for modele, fautes in ((REECRITURE_NIVEAUX, niveaux), (REECRITURE_VOIE, voie), (REECRITURE_EXHAUSTIVITE, exh),
                           (REECRITURE_TEMPS, temps)):
        if fautes:
            parts.append(modele.format(liste=" ; ".join(dict.fromkeys(f"« {x['phrase']} »" for x in fautes))))
    return " ".join(parts)


# ── v0.6 (contrat Métiers v0.6, section 4) : contrôles de fait gardés ─────────────────────────────────────────────
# Mesure qui fonde chaque définition : `docs/metiers/mesures/rejeu_v06.py` (rejeu hors ligne, contrat 8.1).
def _metiers_ecrits(textes_outils: list[str], lexique: dict[str, tuple[str, str]]) -> set[str]:
    """Noeuds des métiers du lexique que l'outil a lui-même écrits dans un résultat de la conversation (propositions,
    candidats, texte d'une voie d'accès rendue). H 4.1 : 27 relevés sur 27 de `metiers_non_adosses` à tort au banc
    final, tous sur de tels noms."""
    return {x["noeud"] for t in textes_outils for x in metiers_nommes(t or "", lexique)}


def metiers_non_adosses_v06(texte: str, lexique: dict[str, tuple[str, str]], rendus: set[str],
                            textes_outils: list[str]) -> list[dict]:
    """F2 : un métier nommé est adossé s'il est rendu par metiers, ou écrit par un outil dans la conversation.
    Levier `metiers_rendu_etroit` : la définition de la v0.5 (rendu par metiers seulement)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    ecrits = set() if _sabotage() == "metiers_rendu_etroit" else _metiers_ecrits(textes_outils, lexique)
    return [x for x in metiers_nommes(texte, lexique) if x["noeud"] not in rendus | ecrits]


# F6 : les trois formes qui changent le sens (contrat v0.6, 1.1 et 4.2 ; H 5.2). « suffit / suffisant » dit d'un
# diplôme ou d'une formation (« ce diplôme suffit », que `_INTERDITES` ne voyait pas) ; « les diplômés deviennent » ;
# « N % des diplômés » dans la phrase d'un métier. Texte minuscule sans accents, lu par proposition (`_affirmee`).
_SUFFIT_V06 = re.compile(r"\b(?:diplomes?|formations?|licences?|masters?|doctorats?|cursus|bac \+ ?\d|bac\+\d)\b"
                         r"(?:\W+\w+){0,6}?\W+suffi(?:t|sent|ra|ront|santes?|sants?)\b"
                         r"|\bsuffi(?:t|sent|ra|santes?|sants?)\b(?:\W+\w+){0,2}?\W+(?:diplomes?|formations?)\b")
_DEVIENNENT_V06 = re.compile(r"\bles diplomes?\b(?:\W+\w+){0,6}?\W+(?:deviennent|devient|sont devenus|finissent)\b")
_PCT_DIPLOMES_V06 = re.compile(r"\d+ ?% des diplomes")


def sens_v06(texte: str, lexique: dict[str, tuple[str, str]]) -> list[dict]:
    """F6 : dans une réponse qui nomme un métier, phrases qui disent un diplôme suffisant, le devenir des diplômés, ou
    une part de diplômés près d'un métier. Levier `r2_laisse_passer`."""
    if _sabotage() in ("metier_laisse_passer", "r2_laisse_passer"):
        return []
    nommes = metiers_nommes(texte, lexique)
    if not nommes:
        return []
    porteuses = {x["phrase"] for x in nommes}
    out = []
    for ph in _phrases(texte):
        if (_affirmee(ph, _SUFFIT_V06) or _affirmee(ph, _DEVIENNENT_V06)
                or (ph in porteuses and _affirmee(ph, _PCT_DIPLOMES_V06))):
            out.append({**nommes[0], "phrase": ph})
    return out


def mentions_inconnues(texte: str, lexique_masters: dict[str, str], diplomes: dict | None = None,
                       metiers: dict | None = None) -> list[dict]:
    """Candidat de trace (contrat v0.6, 4.2 et 6.2) : tête de puce en gras, dans un bloc qui parle de masters, qui n'est
    ni une mention de master de la base, ni un diplôme du lexique (sigle compris), ni un métier, ni un mot de niveau
    seul (« MEEF Professorat du second degré », P1 Q1.1 du banc final). Le bloc survit aux sous-titres, comme l'intro
    d'une liste pour C5 (P1 Q1.1 : « **Enseignement et recherche** » entre l'intro et la puce)."""
    if not lexique_masters:
        return []
    alt = "|".join(re.escape(m) for m in sorted(lexique_masters, key=len, reverse=True))
    connus = set(diplomes or {}) | set(metiers or {})
    alt_c = re.compile(r"\b(" + "|".join(re.escape(m) for m in sorted(connus, key=len, reverse=True)) + r")\b") \
        if connus else None
    niveau = re.compile(r"^(?:MASTERS?|LICENCES?|DOCTORATS?|BUT|BTS|DUT|CPGE|PREPA)\b")
    tete = re.compile(rf"^(?:MASTERS? (?:MENTION |EN |DE |D |DU |DES )?)?({alt})\b")
    out, bloc_master = [], False
    for ligne in (texte or "").split("\n"):
        if not ligne.strip():
            continue
        if not _EST_PUCE.match(ligne) and not _TITRE.match(ligne):
            bloc_master = bool(_MASTER.search(_norme_metier(ligne)))
        g = _PUCE_GRAS.match(ligne)
        if not (g and bloc_master):
            continue
        n = _norme_metier(re.sub(r"\([^()]*\)", " ", g.group(1)))
        reste = n
        if alt_c:
            reste = alt_c.sub(" ", _norme_c5(n, metiers) if metiers else n)
        reste = re.sub(r"\b(?:MASTERS?|LICENCES?|MENTION|EN|DE|D|DU|DES|ET|OU)\b", " ", reste).strip()
        if tete.match(n) or niveau.match(n) and not reste or not reste:
            continue
        out.append({"mention": g.group(1).strip(), "phrase": ligne.strip()})
    return out


def niveaux_v06(a: "AnalyseC5", niveaux: dict) -> list[dict]:
    """F4 : un « bac+N » se rattache au dernier métier nommé avant lui dans la phrase (à défaut, au premier après), et
    doit être son niveau rendu. v0.5 le comparait à tous les métiers de la phrase : « data scientist [...] bac + 5 [...] data analyst » était
    relevé à tort (H 4.1, B3 sondé). Un « bac+N » précédé d'un mot de diplôme reste celui du diplôme (v0.5)."""
    if _sabotage() in ("metier_laisse_passer", "couple_laisse_passer"):
        return []
    out = []
    alt = re.compile(r"\b(" + "|".join(re.escape(m) for m in sorted(a.lexique, key=len, reverse=True)) + r")\b") \
        if a.lexique else None
    if not alt:
        return []
    for u in a.unites:
        n = _norme_c5(u["phrase"], a.lexique)
        mots = n.split()
        places = [(len(n[:m.start()].split()), a.lexique[m.group(1)]) for m in alt.finditer(n)]
        if not places:
            continue
        for k, w in enumerate(mots):
            if w != "BAC" or k + 1 >= len(mots) or not mots[k + 1].isdigit():
                continue
            avant = " ".join(mots[max(0, k - 3):k]).lower()
            if _DIPLOME_PROCHE.search(_sans_accents(avant)):
                continue
            avant_bac = [p for p in places if p[0] < k]
            k_m, (noeud, libelle) = avant_bac[-1] if avant_bac else min(places, key=lambda p: p[0])
            rendu = re.findall(r"\d", niveaux.get(noeud, ""))
            if rendu and rendu[0] != mots[k + 1]:
                out.append({"phrase": u["phrase"], "metier": libelle, "noeud": noeud})
    return list({(x["noeud"], x["phrase"]): x for x in out}.values())


# Une liste de métiers dont la limite est dite (« dans ma base », « dans mes sources » depuis la v7, « relié ») n'est pas
# une liste donnée pour complète (contrôle d'exhaustivité ci-dessus).
_LIMITE_LISTE_METIERS = re.compile(r"dans ma base|dans mes sources|reli|recensee?s? ici")
# La limite d'une voie, dite comme la base la porte : « reliée » (« seule la voie des mathématiques est reliée », « pas
# encore reliée »), « dans ma base », « parmi », « liste limitée » (formes que le prompt v6 demande, l.51, Matteo 11746).
# « seul » ou « uniquement » sans ces mots ne suffit plus (ordre 2026-10-07-1423, retour de Jarvis) : « la seule voie
# pour devenir professeur de maths ou de physique-chimie est le CAPES section mathématiques » totalise la voie au lieu
# de la limiter, et la v0.6 la laissait passer. Lu par F7 et par le rendu (phrase de voie omise si la limite est dite).
_RESTRICTION_VOIE = re.compile(r"\breli|\bma base\b|\bmes sources\b|\bparmi\b|\blimit|\bdetaillee ici\b|\brecensee?s? ici\b")
# L'étape qui porte la discipline de la voie (le concours, sa section) : sans elle, la phrase dit un fait de la fiche
# Onisep (niveau d'accès), qui couvre les deux disciplines (rejeu v0.6 du 06/10 : 2 relevés à tort sur 8 sans cette
# condition, cible2 p1 et p2 Q4.1 du 05/10).
_ETAPE_DISCIPLINE = re.compile(r"\bcapes\b|\bconcours\b|\bsection\b")


def voies_reliees(couples: dict, lexique: dict[str, tuple[str, str]]) -> dict[str, set[str]]:
    """Métier -> disciplines de sa voie reliée, quand son libellé Onisep en porte d'autres (MET.85, « professeur/e de
    maths ou de physique-chimie », relié par le CAPES section mathématiques : {mathematiques}). Lu dans les couples
    rendus par l'outil (`via` = la première étape) ; l'enregistrement v0.6 portera le même champ (`voie_reliee`)."""
    from src.v2.metiers import TOUTES_DISCIPLINES, disciplines
    libelles = {n: lib for n, lib in lexique.values()}
    out: dict[str, set[str]] = {}
    for noeud, cs in couples.items():
        par_etape = set().union(*(disciplines(c.get("via")) for c in cs if c.get("via"))) if cs else set()
        # B15 : une fiche toutes disciplines (MET.51) reliée par une seule section a, elle aussi, une voie limitée.
        if par_etape and (disciplines(libelles.get(noeud, "")) - par_etape or noeud in TOUTES_DISCIPLINES):
            out[noeud] = par_etape
    return out


def voie_v06(a: "AnalyseC5", voies: dict[str, set[str]]) -> list[dict]:
    """F7 (contrat v0.6, 4.2 et 6.1) : une phrase qui nomme un métier dont une seule voie est reliée, et une autre
    discipline (son libellé compris : « professeur/e de maths ou de physique-chimie »), avec l'étape qui porte la
    discipline de la voie (concours, section), sans dire la limite dans la phrase ou la suivante. Le contrôle v0.5 (`voie_hors_discipline`) ne voyait que les noms physique-chimie seuls : 0 sur
    les 2 phrases fautives du banc final (P2, P3 Q1.1). Levier `voie_toutes_disciplines`."""
    if _sabotage() in ("metier_laisse_passer", "voie_toutes_disciplines"):
        return []
    from src.v2.metiers import disciplines
    out = []
    for i, u in enumerate(a.unites):
        for m in u["metiers"]:
            reliee = voies.get(m["noeud"])
            if not reliee or not disciplines(u["phrase"]) - reliee or not _ETAPE_DISCIPLINE.search(u["sans_accents"]):
                continue
            portee = [u] + [a.unites[j] for j in (i + 1,) if j < len(a.unites) and a.unites[j]["para"] == u["para"]]
            if not any(_RESTRICTION_VOIE.search(x["sans_accents"]) for x in portee):
                out.append({**m, "phrase": u["phrase"]})
    return out


# ── v0.6 : modes des contrôles et consignes ─────────────────────────────────────────────────────────────────────
# Règle 4.1 complétée par la section 8.8 du contrat v0.6 (écrite avant la mesure, validée par Jarvis le 07/10) :
# réécriture si la précision lue est d'au moins 90 % sur au moins 5 phrases relevées, retrait si au moins 95 % sur au
# moins 10 ; en dessous, trace seule. Corpus : rejeu 8.1 (banc final du 06/10, bancs du 05/10) et banc du 07/10, rejoués
# avec ce code (`docs/metiers/mesures/rejeu_banc_0710.md`, section 3) :
# F2 14/15 (réécriture, pas de retrait) ; F7 5/5 (réécriture, pas de retrait : n < 10) ; F6 3/3, F3 (b) 1/1, F4 0
# relevé (trace : n < 5) ; F3 (a) 0/1 au banc du 07/10, 0/5 au prototype ; F8 3/4 ; candidats sous 50 %.
F06_REECRIT = ("F2_metier", "F7_voie")
F06_RETIRE: tuple[str, ...] = ()
F06_TRACE = ("F3_couple", "F3_cite", "F4_niveau", "F6_sens", "F8_temps", "absence_metier", "mention_inconnue")
REECRITURE_CITATION_V06 = ("Ces références ne viennent d'aucun résultat d'outil de cette conversation : {liste}. Retire "
                           "les phrases qui les portent, ou appelle l'outil qui les donne.")
REECRITURE_V06 = {
    "F2_metier": ("Ces métiers ne viennent d'aucun résultat d'outil de cette conversation : {liste}. Appelle metiers "
                  "pour eux, ou ne les nomme pas."),
    "F3_couple": ("Ces diplômes ne sont pas ceux que l'outil a rendus pour le métier de la phrase : {liste}. Reprends "
                  "les diplômes que l'outil donne, avec leur identifiant."),
    "F4_niveau": ("Ces phrases donnent à un métier un niveau d'accès qui n'est pas celui de sa fiche : {liste}. Reprends "
                  "le niveau que l'outil donne."),
    "F6_sens": ("Ces phrases disent ce que la base ne porte pas (un diplôme suffisant, le devenir ou la part des "
                "diplômés) : {liste}. Dis ce que l'outil rend : la formation minimale, ou les étapes."),
    "F7_voie": ("Ces phrases étendent à une autre discipline une voie que l'outil dit reliée pour une seule : {liste}. "
                "Dis quelle voie est reliée."),
}


def message_v06(v: dict) -> str:
    parts = []
    for k in F06_REECRIT:
        fautes = v.get(k) or []
        if fautes:
            cle = "metier" if k == "F2_metier" else None
            liste = ", ".join(dict.fromkeys(x["metier"] for x in fautes)) if cle else " ; ".join(
                dict.fromkeys(f"« {x['phrase']} »" for x in fautes))
            parts.append(REECRITURE_V06[k].format(liste=liste))
    return " ".join(parts)


def message_citations_v06(invalides: list[dict]) -> str:
    return REECRITURE_CITATION_V06.format(liste=", ".join(dict.fromkeys(f"[[{x['id']}]]" for x in invalides))) \
        if invalides else ""


# ── v0.6 : rendu léger des citations (contrat v0.6, section 3 ; décision de Matteo 11659) ───────────────────────────
# Les [[id]] des enregistrements métiers sont vérifiés (F1) puis effacés : aucune parenthèse de source dans la prose. La
# source se lit dans un seul bloc « Sources » (une ligne par source) ; les liens fiche par fiche vont à la trame du front.
# La limite de liste : une phrase après la liste ; la voie reliée : seulement si une autre discipline est en jeu dans la
# question ou la réponse. Les sections de procédure gardent leur parenthèse (E6-4, Matteo 10878 ; confirmé par Jarvis).
# Lot v2 (v7, jargon interne retiré, Matteo 12313) : « mes sources » côté élève ; les motifs lisent les deux formes.
# v2m, ordre 2026-10-14-1310 (D7, Matteo 12453) : plus de méta (« mes sources ») dans les phrases écrites par le code.
# Mesure du banc v2m du 14/10 (`lecture_D7.json` du tag) : 4 des 13 réponses méta portaient l'ancienne phrase de limite,
# écrite par ce rendu, pas par le modèle. Les motifs ci-dessous lisent encore l'ancienne forme (historique d'avant).
PHRASE_LISTE_LIMITEE = "Cette liste n'est pas complète : l'Onisep cite d'autres formations."
PHRASE_VOIE = "Seule la voie {reliee} est détaillée ici ; celle {autre} ne l'est pas encore."
_LIMITE_DITE = re.compile(r"limit|d.autres formations|exhausti")
# La phrase de limite elle-même (`PHRASE_LISTE_LIMITEE`, nouvelle ou ancienne forme) ou sa variante écrite par le modèle
# (rebanc du 08/10, P1 N4.2 : « Cette liste se limite aux formations de ma base ; les fiches Onisep en citent d'autres
# (12 pour ...) »).
_LIMITE_TEXTE = re.compile(r"se limite aux formations de (?:ma base|mes sources)"
                           r"|n.est pas compl[eè]te\s*:\s*l.onisep cite d.autres formations", re.I)
_TETE_SOURCES = re.compile(r"^Sources\s*:\s*$")
_SOURCES_EN_LIGNE = re.compile(r"^Sources\s*:\s*(\S.*)$")


def fusionner_sources(texte: str) -> str:
    """Lot rendu propre, R3 (B20, D3 a de Matteo 12154) : plusieurs blocs « Sources : » (ligne seule suivie de lignes
    « - », ou une ligne « Sources : a ; b » telle que l'écrivent les outils et le modèle qui les imite) deviennent un
    seul, en fin de réponse, entrées dans l'ordre de première apparition, une entrée identique gardée une fois, aucune
    perdue. Au 2e tour, le modèle réécrit un bloc à l'image de celui du rendu, qui ajoute le
    sien (12 tours sur 1 925 archivés) ; son bloc n'est pas une copie (M3 du 08/10 : la ligne InserJeunes n'est que
    chez lui), d'où la fusion plutôt que le retrait."""
    lignes = (texte or "").split("\n")
    blocs, k = [], 0
    while k < len(lignes):
        en_ligne = _SOURCES_EN_LIGNE.match(lignes[k])
        if en_ligne:
            blocs.append((k, k + 1, ["- " + e.strip(" ;.") for e in en_ligne.group(1).split(" ; ") if e.strip(" ;.")]))
            k += 1
            continue
        if _TETE_SOURCES.match(lignes[k]):
            fin = k + 1
            while fin < len(lignes) and lignes[fin].startswith("- "):
                fin += 1
            if fin > k + 1:
                blocs.append((k, fin, lignes[k + 1:fin]))
                k = fin
                continue
        k += 1
    if len(blocs) < 2:
        return texte
    entrees = list(dict.fromkeys(lg for _, _, es in blocs for lg in es))
    hors = set(i for a, b, _ in blocs for i in range(a, b))
    corps = "\n".join(lg for i, lg in enumerate(lignes) if i not in hors)
    corps = re.sub(r"\n{3,}", "\n\n", corps).rstrip()
    return corps + "\n\nSources :\n" + "\n".join(entrees)


def ligne_source_leger(s: dict, citee: bool = True) -> str:
    """Ligne du bloc « Sources » pour une source des métiers (libellés validés par Jarvis le 06/10)."""
    if s["id"] == "onisep_ideo_fiches_metiers":
        date = (re.search(r"du (\d\d/\d\d/\d{4})", s["libelle"]) or [None, "?"])[1]
        return f"- Onisep : fiches métiers{' citées' if citee else ''} (export Idéo du {date}, licence {s['licence']})"
    return f"- {s['libelle']}"


def phrase_voie(e: dict, en_jeu: set[str]) -> str | None:
    """Phrase de la voie reliée d'un enregistrement, si une autre discipline de son métier est en jeu."""
    from src.v2.metiers import DISCIPLINES_LIBELLE, disciplines
    voie = set(e.get("voie_reliee") or [])
    autre = (disciplines((e.get("metier") or {}).get("libelle")) - voie) & en_jeu
    if not voie or not autre:
        return None
    return PHRASE_VOIE.format(reliee=" et ".join(DISCIPLINES_LIBELLE[d] for d in sorted(voie)),
                              autre=" et ".join(DISCIPLINES_LIBELLE[d] for d in sorted(autre)))


_CROCHETS = re.compile(r"\[\[([^\[\]\n]{1,200})\]\]")
_JETON_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]*")


def normaliser_crochets(texte: str, connus) -> str:
    """Un `[[...]]` qui n'est pas UN identifiant (flèche, espace, deux identifiants, virgule) est ramené à ses
    identifiants connus de la conversation, chacun entre ses crochets, ou retiré s'il n'en a aucun : jamais affiché tel
    quel. Mesure du 07/10 (rebanc des lots 1-2, P1 Q3.1) : « [[m-039a9a23 → m-65e03a10]] » restait dans la réponse
    rendue, le rendu ne reconnaissant que `CITATION`. Levier `crochets_mal_formes_laisses`.
    Un crochet à UN jeton n'est jamais touché, et un marqueur de désignation (`[[psup:...]]`, `[[mm:...]]`) est gardé :
    `pipeline._designer` les lit après ce rendu. Revérification du 07/10 soir : la première version les retirait (101
    lignes rendues changées sur les bancs maths du 06/10 et le rebanc du 07/10, formations désignées perdues)."""
    from src.v2.designation import MARQUEUR
    if _sabotage() == "crochets_mal_formes_laisses":
        return texte

    def un(m):
        if _JETON_ID.fullmatch(m.group(1)):
            return m.group(0)
        ids = [t for t in _JETON_ID.findall(m.group(1)) if t in connus or MARQUEUR.fullmatch(f"[[{t}]]")]
        if re.search(r"→|->|=>", m.group(1)):
            ids = ids[-1:]                    # « a → b » : le modèle se corrige, l'identifiant visé est le dernier
        return " ".join(f"[[{i}]]" for i in dict.fromkeys(ids))
    return _CROCHETS.sub(un, texte or "")


def rendre_citations_v06(texte: str, sections: dict, sources: dict, enregistrements: dict,
                         question: str = "") -> tuple[str, list[dict], list[dict]]:
    """Rend (texte, sources de procédure, sources de métiers pour la trame du front)."""
    from src.v2.metiers import disciplines
    texte = normaliser_crochets(texte, {**sections, **enregistrements})
    citees: list[str] = []
    metiers: dict[str, dict] = {}
    sources_metiers: dict[str, dict] = {}
    en_jeu = disciplines(question) | disciplines(CITATION.sub(" ", texte or ""))
    # Lot rendu propre, R2 (B52) : des citations séparées par « , » ou « ; » forment un seul groupe ; avant, chacune
    # partait et le séparateur restait (« ne se redouble pas,,. », 10 tours sur 1 925 archivés). Levier
    # `separateurs_laisses`.
    sep = "" if _sabotage() == "separateurs_laisses" else "(?:[,;][ \t]*)?"
    groupe = re.compile(rf"[ \t]*(?:\[\[[A-Za-z0-9][A-Za-z0-9_.-]*\]\][ \t]*{sep})*\[\[[A-Za-z0-9][A-Za-z0-9_.-]*\]\]")
    limites = _sabotage() != "rendu_sans_limite"
    # R3 (B20) : une phrase de limite déjà écrite par le modèle, n'importe où dans la réponse (au 2e tour il imite celle
    # du rendu), n'est pas redite. Levier `limite_redite`.
    limite_ecrite_modele = _sabotage() != "limite_redite" and bool(_LIMITE_TEXTE.search(texte or ""))

    def une_phrase(ph: str, vus_par: dict) -> str:
        vus: list[str] = []

        def remplacer(m):
            orgs = []
            for sid in CITATION.findall(m.group(0)):
                if sid in sections:
                    src = sources[sections[sid]["source_id"]]
                    if not _source_montree(src):
                        continue
                    if sections[sid]["source_id"] not in citees:
                        citees.append(sections[sid]["source_id"])
                    if src["organisme"] not in vus and src["organisme"] not in orgs:
                        orgs.append(src["organisme"])
                elif sid in enregistrements:
                    e = enregistrements[sid]
                    metiers.setdefault(e.get("url") or e["source"]["url"], e)
                    sources_metiers.setdefault(e["source"]["id"], e["source"])
                    vus_par.setdefault("enr", []).append(e)
            vus.extend(orgs)
            return f" ({', '.join(orgs)})" if orgs else ""
        return groupe.sub(remplacer, ph)

    def une_ligne(ligne: str, vus_par: dict) -> str:
        morceaux = re.split(r"((?<=[.!?])\s+(?=[A-ZÀ-Ý0-9«*(\[-]))", ligne)
        return "".join(m if k % 2 else une_phrase(m, vus_par) for k, m in enumerate(morceaux))

    sortie: list[str] = []
    # La phrase de limite, une fois par réponse (contrat 3.2) : au banc du 07/10, elle revenait après chaque paragraphe
    # qui citait une liste limitée (4 tours, contre-vérification J, C2).
    limite_ecrite = limite_ecrite_modele
    for para in re.split(r"\n[ \t]*\n", texte or ""):
        vus_par: dict = {}
        rendu = "\n".join(une_ligne(lg, vus_par) if CITATION.search(lg) else lg for lg in para.split("\n"))
        sortie.append(rendu)
        enrs = vus_par.get("enr", [])
        brut = _sans_accents(para)
        if limites and any(e.get("liste_limitee") for e in enrs) and not _LIMITE_DITE.search(brut):
            if not limite_ecrite:
                sortie.append(PHRASE_LISTE_LIMITEE)
            limite_ecrite = _sabotage() != "limite_par_paragraphe"
        elif _LIMITE_DITE.search(brut) and any(e.get("liste_limitee") for e in enrs):
            limite_ecrite = True
        voies = list(dict.fromkeys(filter(None, (phrase_voie(e, en_jeu) for e in enrs))))
        if limites and voies and not _RESTRICTION_VOIE.search(brut):
            sortie += voies[:1]
    corps = "\n\n".join(sortie)
    from urllib.parse import unquote
    lignes = [ligne_source_procedure(sources[s], unquote) for s in citees]
    lignes += [ligne_source_leger(s) for s in sources_metiers.values()]
    if lignes:
        corps = corps.rstrip() + "\n\nSources :\n" + "\n".join(lignes)
    proc = [{"source_id": sources[s]["source_id"], "url": sources[s]["url"]} for s in citees]
    met = [{"source_id": e["source"]["id"], "url": u, "nom": e["source"]["organisme"],
            "titre": e.get("titre") or e["source"]["libelle"]} for u, e in metiers.items()]
    return corps, proc, met


def couples_cites_v06(a: "AnalyseC5", enregistrements: dict) -> list[dict]:
    """F3 (a) (contrat v0.6, 4.2) : une phrase qui cite des enregistrements ne nomme que leurs diplômes et leurs métiers.
    Un diplôme du lexique nommé dans la phrase doit être le diplôme de départ, l'étape d'arrivée ou l'un des diplômes
    d'un enregistrement cité ; un métier du lexique, le métier d'un enregistrement cité qui en porte un. Témoin du
    06/10 (prototype) : « master Science des données [[id du master Mathématiques]] » n'était vu par aucun contrôle."""
    if _sabotage() in ("metier_laisse_passer", "couple_laisse_passer"):
        return []
    from src.collect.insertion import norme_libelle
    out = []
    for u in a.unites:
        cites = [enregistrements[i] for i in CITATION.findall(u["phrase"]) if i in enregistrements]
        if not cites:
            continue
        diplomes = {norme_libelle(d["libelle"]) for e in cites
                    for d in [e.get("diplome"), e.get("vers"), *e.get("diplomes", [])] if d}
        # Un diplôme écrit dans le texte d'un enregistrement cité (voie d'accès de la fiche Onisep) est le sien
        # (prototype du 06/10, Q5 : « les masters [...] comme voies d'accès [[f-voie]] » relevé à tort).
        textes = " " + " ".join(_norme_metier(e.get("texte") or "") for e in cites) + " "
        metiers = {e["metier"]["noeud"] for e in cites if e.get("metier")}
        for d in u["diplomes"]:
            if not (set(d["mentions"]) & diplomes) and f" {d['forme']} " not in textes:
                out.append({"phrase": u["phrase"], "metier": "", "diplome": f"{d['niveau']} {d['forme'].lower()}"})
        if metiers:
            for m in u["metiers"]:
                if m["noeud"] not in metiers:
                    out.append({"phrase": u["phrase"], "metier": m["metier"], "diplome": ""})
    return out


# ── Lot prépas : relevés de MESURE (D3, Matteo 11998) ───────────────────────────────────────
# Ils ne déclenchent ni réécriture ni retrait (absents de F06_REECRIT et de F06_RETIRE, calculés sur la réponse finale
# seulement, jamais sur un brouillon) et n'entrent dans aucune garantie : ils comptent, pour K1 et K3 du lot
# (docs/couverture/prepas/CONCEPTION-lot-prepas.md, section 6). « éviter au maximum que le vérificateur modifie les
# réponses » (Matteo 11998).
PREPA_MESURES = ("F9_prepa_metier", "prepa_mene_a", "ecole_non_adossee")
_PREPA_MOT = re.compile(r"\bpr[ée]pas?\b|\bcpge\b|\bcupge\b|\bmpsi\b|\bmp2i\b|classes? pr[ée]paratoires?|"
                        r"\bmpi?\s?\*|\bmpi? [ée]toil[ée]e?\b", re.IGNORECASE)
_MENE_A = re.compile(r"\bm[èe]ne(?:nt|r)?\s+(?:directement\s+)?(?:à|a|aux|vers)\b|d[ée]bouche(?:nt|r)?\s+sur|"
                     r"permet(?:tent)?\s+d['’]int[ée]grer|\bgaranti\w*", re.IGNORECASE)


def _phrases(texte: str) -> list[str]:
    return [ph.strip() for ligne in (texte or "").split("\n") for ph in _PHRASE.split(ligne) if ph.strip()]


def prepa_metiers(texte: str, lexique: dict) -> list[dict]:
    """F9 (mesure) : une réponse qui nomme une prépa et des métiers du lexique ; chaque métier porte `meme_phrase` si la
    prépa est nommée dans sa phrase. Portée : la RÉPONSE, pas la phrase. Calibrage du 09/10 sur les 18 tours v2i de Q8
    (« Quels métiers avec une prépa MPSI ? », tous fautifs d'après la référence du lot) : par phrase, 1 sur 18 ; par
    réponse, 18 sur 18 (la prépa est nommée en tête, les métiers dans les puces). Un relevé se relit à la main (K1) :
    une réponse « prépa ou licence » peut nommer à bon droit les métiers de la licence."""
    if not _PREPA_MOT.search(texte or ""):
        return []
    return [{**x, "meme_phrase": bool(_PREPA_MOT.search(x["phrase"]))} for x in metiers_nommes(texte, lexique)]


def prepa_mene_a(texte: str, ecoles: dict[str, str]) -> list[dict]:
    """Mesure : une phrase qui nomme une prépa et dit qu'elle « mène à », « débouche sur », « permet d'intégrer » ou
    « garantit », avec une école (lexique SCEI) ou le mot « école » dans la même phrase."""
    out = []
    for ph in _phrases(texte):
        if _PREPA_MOT.search(ph) and _MENE_A.search(ph):
            n = f" {_sans_accents(ph).lower()} "
            nommees = [lib for f, lib in ecoles.items() if f" {f} " in re.sub(r"[^a-z0-9]+", " ", n)]
            if nommees or re.search(r"\b[ée]coles?\b", ph, re.IGNORECASE):
                out.append({"phrase": ph, "ecoles": sorted(set(nommees))})
    return out


def ecoles_non_adossees(texte: str, ecoles: dict[str, str], textes_outils: list[str]) -> list[dict]:
    """Mesure : une école du lexique SCEI nommée dans la réponse, absente de toutes les sorties d'outil du tour."""
    def norme(t: str) -> str:
        return " " + re.sub(r"[^a-z0-9]+", " ", _sans_accents(t or "").lower()) + " "
    rendu = norme(" ".join(textes_outils))
    out = []
    for ph in _phrases(texte):
        n = norme(ph)
        for f, lib in ecoles.items():
            if f" {f} " in n and f" {f} " not in rendu:
                out.append({"phrase": ph, "ecole": lib})
    return list({(x["ecole"], x["phrase"]): x for x in out}.values())


# ── v2m, ordre 2026-10-14-1310 (D7, Matteo 12453) : tirets longs du modèle normalisés par le code ──────────────────────
# Banc v2m du 14/10 : 4 réponses sur 143 gardaient un tiret long du modèle malgré la consigne v8 (tolérance 3). Le code
# les remplace après la vérification et avant le rendu (aide, front). Règles et leur mesure :
# `docs/v2/mesures/tirets_v2m.py` (tous les tirets du modèle des bancs v2l et v2m du 13 et du 14/10, avant/après).
# Jamais touchés : le bloc « Sources » (écrit par le code), les noms officiels de la base qui portent un tiret long
# (`noms_a_tiret`, lus dans la base), et les textes du code ajoutés après (aide). Levier `tirets_laisses`.
TIRET_LONG = "—–"
_COLONNES_NOMS = ("intitule", "nom", "libelle", "specialite", "titre", "etablissement")
# Après un tiret, ces mots ouvrent une proposition coordonnée : une virgule suffit (« pas à l'entrée, et sa rentrée »).
_COORDINATION = re.compile(r"(?:\*\*)?(?:et|mais|ou|donc|car|sauf|sinon|puis|ni|or|même|surtout|voire|soit|alors|"
                           r"pourtant|cependant|à condition|sans|d'autant|d’autant)\b", re.I)


_PROPOSITION = re.compile(r"(?:c'est|c’est|ce sont|il|elle|ils|elles|je|j'|j’|tu|on|nous|vous|ça|cela)\b", re.I)


def noms_a_tiret(con) -> tuple[str, ...]:
    """Libellés de la base qui portent un tiret long (13 au 14/10, base 8f1827b322de), lus dans la base : le code les
    écrit (cartes, secours) et le modèle les recopie. Même extraction que `src.eval.clarte.noms_a_tiret`."""
    out: set[str] = set()
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
        for col in [c[1] for c in con.execute(f'PRAGMA table_info("{t}")').fetchall()]:
            if col in _COLONNES_NOMS:
                out |= {v for (v,) in con.execute(f'SELECT DISTINCT "{col}" FROM "{t}" WHERE "{col}" LIKE \'%–%\' '
                                                  f'OR "{col}" LIKE \'%—%\'').fetchall() if v}
    return tuple(sorted(out, key=lambda x: (-len(x), x)))


def _motifs_noms(noms: tuple[str, ...]) -> list[re.Pattern]:
    """Le mot de part et d'autre de chaque tiret d'un nom officiel (le modèle recopie souvent une partie du nom)."""
    vus = {}
    for n in noms:
        for m in re.finditer(r"(\S+)\s*[—–]\s*(\S+)", n):
            a, b = m.group(1).rstrip(",;:"), m.group(2).rstrip(",;:")
            vus.setdefault((a, b), re.compile(rf"{re.escape(a)}\s*[—–]\s*{re.escape(b)}"))
    return list(vus.values())


def _tiret_seul(avant: str, apres: str) -> str:
    """Un tiret d'incise seul : virgule devant une coordination, deux-points sinon (explication, apposition), virgule
    si la phrase porte déjà un deux-points avant le tiret."""
    avant = avant.rstrip(" ,;:")
    if not apres.strip():
        return avant
    phrase = re.split(r"[.!?]\s", avant)[-1] + " " + re.split(r"[.!?](?:\s|$)", apres)[0]
    if _COORDINATION.match(apres.lstrip()):
        return f"{avant}, {apres.lstrip()}"
    if " : " in phrase:     # jamais deux deux-points dans une phrase : point-virgule devant une proposition, virgule sinon
        return f"{avant}{' ;' if _PROPOSITION.match(apres.lstrip()) else ','} {apres.lstrip()}"
    return f"{avant} : {apres.lstrip()}"


def _ligne_sans_tirets(ligne: str) -> str:
    if ligne.lstrip().startswith("|"):                     # cellule de tableau : séparateur « - »
        return re.sub(r"\s*[—–]\s*", " - ", ligne)
    # Tiret collé entre deux mots ou nombres (2024–2025, 9h–23h, Nord–Pas-de-Calais) : trait d'union.
    ligne = re.sub(r"(?<=\w)[—–](?=\w)", "-", ligne)
    # Demi-cadratin devant un nom propre (« IUT de Lille – Université de Lille », « Informatique – Cryptologie », la
    # mention et son parcours) : trait d'union espacé, comme l'écrivent les sources.
    ligne = re.sub(r"\s+–\s+(?=[A-ZÀ-Ý])", " - ", ligne)
    # Incise encadrée par deux tirets du même signe, dans une même phrase : parenthèses si elle porte une virgule,
    # virgules sinon.
    def encadree(m):
        dedans = m.group(2).strip()
        return f" ({dedans}) " if "," in dedans else f", {dedans}, "
    ligne = re.sub(r"\s+([—–])\s+([^—–.!?\n]{1,160}?)\s+\1\s+", encadree, ligne)
    while True:
        m = re.search(r"\s*[—–]\s*", ligne)
        if not m:
            return re.sub(r"[ \t]{2,}", " ", ligne)
        avant, apres = ligne[:m.start()], ligne[m.end():]
        if not avant.strip() or re.fullmatch(r"\s*(?:[-*•]|\d+[.)])", avant):   # tiret en tête de ligne ou de puce
            ligne = (avant + " " if avant.strip() else avant) + apres.lstrip()
        else:
            ligne = _tiret_seul(avant, apres)


def normaliser_tirets(texte: str, noms: tuple[str, ...] = ()) -> tuple[str, int]:
    """Rend (texte, nombre de tirets longs remplacés). Hors bloc « Sources » et hors noms officiels."""
    if _sabotage() == "tirets_laisses" or not texte or not re.search(r"[—–]", texte):
        return texte, 0
    corps, sep, sources = texte.partition("\n\nSources :")
    gardes: list[str] = []

    def garder(m):
        gardes.append(m.group(0))
        return f"\x00{len(gardes) - 1}\x00"
    for motif in _motifs_noms(noms):
        corps = motif.sub(garder, corps)
    avant = len(re.findall(r"[—–]", corps))
    corps = "\n".join(_ligne_sans_tirets(lg) if re.search(r"[—–]", lg) else lg for lg in corps.split("\n"))
    n = avant - len(re.findall(r"[—–]", corps))
    corps = re.sub(r"\x00(\d+)\x00", lambda m: gardes[int(m.group(1))], corps)
    return corps + sep + sources, n
