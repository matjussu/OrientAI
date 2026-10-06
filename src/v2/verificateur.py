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
- `liste_complete` (M3) : la liste des diplômes d'un métier sans sa limite, et sans le relevé d'exhaustivité ;
- `source_generale` (M4) : la phrase générale de la v0.4 ter, sans la voie d'accès de la fiche Onisep ;
- `pluriels_et_formes` (M5) : ni pluriels ramenés au singulier, ni formes exclues ;
- `r2_partielle` (M6) : « débouché » et « mène à » ne sont plus relevés ;
- `temps_eleve_ignore` (M7) : ni public de la transition, ni relevés de temps (transition, ordre, MonMaster).
"""
from __future__ import annotations

import os
import re

from src.eval.battery.numbers import _TOLERANCE, NumberClaim, _to_float, extract_claims, table_numbers

SABOTAGES = ("verificateur_laisse_passer", "garder_phrase", "libelle_laisse_passer", "absence_laisse_passer",
             "citation_laisse_passer", "nombres_cites_laisse_passer", "url_encodee", "suite_laisse_passer",
             "metier_laisse_passer", "noms_libelles_seuls",
             "sortie_melangee", "c4_ignore_metiers", "couple_laisse_passer", "attribution_partout",
             "voie_toutes_disciplines", "sans_mise_en_garde", "liste_complete", "source_generale", "pluriels_et_formes",
             "r2_partielle", "temps_eleve_ignore")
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


def _unite_effectif(libelle: str) -> str | None:
    return "effectif" if _LIBELLE_EFFECTIF.search(libelle) else None


def chiffres(texte: str) -> list[NumberClaim]:
    """Chiffres contrôlés : ceux de `numbers.py` (pct, eur, places, tableaux compris), plus les effectifs."""
    out = list(extract_claims(texte))
    for ligne in (texte or "").splitlines():
        out += [NumberClaim(_to_float(m.group(1), m.group(2)), "effectif", ligne.strip()) for m in _EFFECTIF.finditer(ligne)]
    out += [NumberClaim(v, u, ligne) for v, u, ligne in table_numbers(texte, _unite_effectif) if u == "effectif"
            and not any(c.unit == "effectif" and c.line == ligne and c.value == v for c in out)]
    return out


def _fmt(v: float, unite: str) -> str:
    n = str(int(v)) if float(v).is_integer() else f"{v}".replace(".", ",")
    return n + {"pct": " %", "eur": " €", "places": " places", "effectif": ""}[unite]


def chiffres_eleve(messages: list[str]) -> list[tuple[float, str]]:
    return [(c.value, c.unit) for m in messages for c in chiffres(m)]


def verifier(texte: str, valeurs: list[dict], eleve: list[tuple[float, str]] | None = None) -> dict:
    """Statut de chaque chiffre du texte. `valeurs` : les valeurs structurées rendues par les outils."""
    eleve = eleve or []
    out = {"adosses": [], "eleve": [], "non_adosses": []}
    laisse_passer = _sabotage() == "verificateur_laisse_passer"
    for c in chiffres(texte):
        tol = TOLERANCE[c.unit]
        porteurs = [{"id": v["id"], "cle": v["cle"], "source_id": v["source_id"], "valeur": v["valeur"]}
                    for v in valeurs if v["unite"] == c.unit and abs(v["valeur"] - c.value) <= tol]
        rec = {"valeur": c.value, "unite": c.unit, "ligne": c.line}
        if porteurs or laisse_passer:
            out["adosses"].append(rec | {"porteurs": porteurs, "ambigu": len({p["id"] for p in porteurs}) > 1})
        elif any(u == c.unit and abs(v - c.value) <= tol for v, u in eleve):
            out["eleve"].append(rec)
        else:
            out["non_adosses"].append(rec)
    return out


# ── Libellé (CONTRAT-etape4, 6.1) ────────────────────────────────────────────────────────────
_NATIONAL = re.compile(r"\bnationa(?:l|le|ux|les)\b", re.IGNORECASE)
_PAR_AN = re.compile(r"par an\b|/\s?an\b|\bannuel", re.IGNORECASE)
_CYCLE = re.compile(r"du cycle|au total|pour tout le cycle|sur tout le cycle", re.IGNORECASE)


def _contexte(ligne: str, texte: str) -> str:
    """La ligne du chiffre ; pour une ligne de tableau, l'en-tête du tableau en plus (la portée y est souvent)."""
    if not ligne.strip().startswith("|"):
        return ligne
    bloc = []
    for lg in texte.split("\n"):
        if lg.strip().startswith("|"):
            bloc.append(lg)
            if lg.strip() == ligne.strip():
                return "\n".join(bloc[:2] + [ligne])
        else:
            bloc = []
    return ligne


def _faute_de_libelle(porteur: dict, contexte: str) -> str | None:
    """Ce que la phrase contredit dans le libellé ou la portée du porteur, ou None."""
    lib = (porteur.get("libelle") or "").lower()
    if porteur.get("portee") == "nationale" and not _NATIONAL.search(contexte):
        return "chiffre national, dis-le national"
    if "du cycle" in lib and _PAR_AN.search(contexte):
        return "montant pour tout le cycle, pas par an"
    if ("par an" in lib or "annuel" in lib) and _CYCLE.search(contexte):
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
        porteurs = [v for v in valeurs if v["unite"] == c["unite"] and abs(v["valeur"] - c["valeur"]) <= TOLERANCE[c["unite"]]]
        ctx = _contexte(c["ligne"], texte)
        fautes = [_faute_de_libelle(p, ctx) for p in porteurs]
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


def absences(texte: str) -> list[str]:
    """Phrases qui affirment qu'une formation n'existe pas (ou qu'aucune n'a une valeur). « non publié » et « non
    disponible » sont voulus par le prompt : ils ne comptent pas."""
    if _sabotage() == "absence_laisse_passer":
        return []
    out = []
    for ligne in (texte or "").split("\n"):
        for phrase in _PHRASE.split(ligne):
            if _ABSENCE.search(phrase) and not _PAS_UNE_ABSENCE.search(phrase):
                out.append(phrase.strip())
    return out


def phrases_portant(c: dict) -> list[str]:
    """Les phrases de la ligne d'un chiffre qui le portent (la ligne entière pour une ligne de tableau)."""
    ligne = c["ligne"]
    if ligne.strip().startswith("|"):
        return [ligne.strip()]
    tol = TOLERANCE[c["unite"]]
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
                raisons.append(f"trouver_formation a montré {m.get('montres', 10)} candidats sur {m.get('nb_candidats')}")
            elif m.get("nb_candidats") == 0:
                raisons.append("trouver_formation n'a rien trouvé (0 dans la base ne veut pas dire 0 en réalité)")
    return " ; ".join(dict.fromkeys(raisons)) or None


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
    bloc = "\n".join(f"- {x['organisme']} : « {x['titre_page']} », {decoder(x['url'])} "
                      f"(relevé le {x['date_releve'][:10]})" for x in liste)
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
        n = _norme(ligne)
        if not _EST_PUCE.match(ligne):
            bloc_master = bool(_MASTER.search(n))
        # Phrase porteuse : la phrase pour « master X », la ligne entière pour une tête de puce (elle est la suite).
        trouvees = [(x, ph.strip()) for ph in _PHRASE.split(ligne) for x in apres.findall(_norme(ph))]
        g = _PUCE_GRAS.match(ligne)
        if g and bloc_master and (m := tete.match(_norme(g.group(1)))):
            trouvees.append((m.group(1), ligne.strip()))
        out += [{"norme": x, "mention": lexique[x], "phrase": ph} for x, ph in dict.fromkeys(trouvees)]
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
REECRITURE_ABSENCES = ("Ces phrases disent qu'un métier n'est pas dans ma base, alors qu'il y est : {liste}. Appelle "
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
_ABSENCE_BASE = re.compile(r"pas (?:encore )?reli|n'est pas dans ma base|ne figure pas dans ma base|pas dans ma base"
                           r"|je n'ai pas (?:ce|de|le) metier|n'existe pas dans ma base|ma base ne (?:porte|contient)")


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
            for x in alt.findall(_norme_metier(ph)):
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
    return [{**nommes[0], "phrase": ph} for ph in _phrases(texte)
            if _INTERDITES_REPONSE.search(_sans_accents(ph))
            or (ph in porteuses and _INTERDITES.search(_sans_accents(ph)))]


def sans_sens(texte: str, lexique: dict[str, tuple[str, str]]) -> list[dict]:
    """C5 (v0.4 bis, 11562) : un métier est nommé et la réponse ne porte pas la phrase de sens de l'Onisep (« formation
    minimale », « accessible avec ce diplôme »). Lu seulement si l'outil a rendu un lien de l'Onisep (le pipeline en
    décide : la phrase de sens ne vaut pas pour un métier atteint par une étape)."""
    if _sabotage() == "metier_laisse_passer" or _SENS.search(_sans_accents(texte)):
        return []
    return metiers_nommes(texte, lexique)


def fausses_absences(texte: str, lexique: dict[str, tuple[str, str]]) -> list[dict]:
    """C5 (v0.4) : phrases qui disent absent de la base un métier que l'outil rend (banc du 05/10, Q5 passe 2 :
    « "data scientist" exactement n'est pas relié dans ma base »)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    return [x for x in metiers_nommes(texte, lexique) if _ABSENCE_BASE.search(_sans_accents(x["phrase"]))]


def sans_attribution(texte: str, lexique: dict[str, tuple[str, str]],
                     marques: dict[str, list[tuple[str, ...]]] | None = None) -> list[dict]:
    """C5 (v0.4, c4 du banc) : un métier est nommé et sa source n'est citée nulle part dans la réponse.
    v0.4 ter (11567) : `marques` donne, par métier rendu, les marques de chaque source de son lien ; il faut l'une des
    marques de chacune. Sans `marques` : l'Onisep (comportement v0.4)."""
    if _sabotage() == "metier_laisse_passer":
        return []
    t = _sans_accents(texte)
    if marques is None:
        return [] if "onisep" in t else metiers_nommes(texte, lexique)
    return [x for x in metiers_nommes(texte, lexique)
            if any(not any(m in t for m in source) for source in marques.get(x["noeud"], []))]


_ETAPE = re.compile(r"\bcapes\b|\bconcours\b|\bm2e\b|\binspe\b|etapes? d.acces")


def attribution_fautive(texte: str, lexique: dict[str, tuple[str, str]], hors_onisep: set[str],
                        minimale: set[str]) -> list[dict]:
    """C5 (v0.4 ter, 11567) : quand l'outil a rendu un métier par une étape d'une autre source que l'Onisep
    (`hors_onisep`), une phrase qui attribue à l'Onisep une étape (concours, M2E, Inspé), ou qui dit « formation
    minimale » en nommant un métier qui n'a pas été rendu par un lien de l'Onisep (`minimale`). Rejeu Q3 + Q4 : « Selon
    l'Onisep, les étapes d'accès sont les suivantes », « le master M2E [...] cité comme la formation minimale »."""
    if _sabotage() == "metier_laisse_passer" or not hors_onisep:
        return []
    noms = {}
    for x in metiers_nommes(texte, lexique):
        noms.setdefault(x["phrase"], set()).add(x["noeud"])
    out = []
    for ph in _phrases(texte):
        t = _sans_accents(ph)
        if ("onisep" in t and _ETAPE.search(t)) or (_SENS.search(t) and noms.get(ph, set()) - minimale):
            out.append({"phrase": ph, "metier": "", "noeud": ""})
    return out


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
