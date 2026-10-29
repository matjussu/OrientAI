"""Chiffres désignés (ordre 2026-10-28-0840, `docs/chiffres/CONCEPTION-chiffres-designes.md`, go de Jarvis du 28/10).

Le modèle n'écrit plus de chiffre de formation : il écrit un JETON à la place de la formation qu'il présente avec ses
chiffres, `[[psup:39214|Places|Taux d'accès]]`, et le code le remplace par le nom de la formation et ses valeurs, tirés
de la même fiche : « Licence - Informatique - Portail René Descartes, Aix-Marseille Université - Site de Marseille
Saint Charles [[psup:39214]] (60 places, taux d'accès 44 %) ». Le marqueur `[[psup:39214]]` laissé par le rendu est
celui du lot B : la désignation (cartes, panneau, `designees`) et le retrait des marqueurs restent ceux d'avant.

Pourquoi (mesures de `docs/chiffres/ETAT-DES-LIEUX.md`, 28/10) : les 4 erreurs de fait chiffrées des bancs depuis le
13/10 sont des chiffres justes attachés à la mauvaise formation, ou généralisés ; le vérificateur adosse un chiffre à
n'importe quelle valeur de la conversation, et dans le texte libre la paire chiffre-formation n'est lisible que pour
44 % des chiffres (1 vraie alerte sur 40 relues). Ici, le nom et le chiffre sortent du même identifiant.

Grammaire :
- `[[ID|Libellé|Libellé...]]` : ID rendu par un outil (psup, psup_app, mm) ; chaque libellé est celui que la sortie
  d'outil écrit devant la valeur (« Taux d'accès », « Candidats ayant postulé », « taux d'emploi salarié en France à 12
  mois »), comparé après normalisation (casse, accents, apostrophes, espaces) au champ `libelle` de la valeur, entier,
  sans sa parenthèse finale, ou sans son préfixe « Insertion, » ;
- `@AAAA` après un libellé : cette année-là (par défaut, la plus récente) ; `~` : la forme « 1 sur 3 », que le code ne
  donne que si l'écart est de 2,5 points au plus ;
- `[[plage:ID,ID,...|Libellé]]` : la fourchette sur ces formations, rendue avec sa portée (« sur ces 3 formations »).
- `[[ens:XXXXXXXX#libellé]]` (B241, `:min` ou `:max` en option) : la fourchette d'un ensemble rendu par une recherche,
  toujours avec sa portée (« sur les 245 formations de cette recherche, 30 renseignées ») ;
- `[[ID#Libellé]]` : la valeur seule, placée par le modèle là où va le nombre dans sa phrase (exigence de Matteo 13716 :
  « il ne faut pas juste balancer des stats au milieu des phrases ») ; acceptée seulement dans une proposition (phrase,
  ou partie entre deux « ; ») qui désigne sa formation par son marqueur ou son jeton de nom, et aucune autre formation.
  Sinon, réécriture : la paire n'y serait pas prouvée. Le code n'y écrit pas l'année ; une année que la proposition
  écrit et qui n'est pas celle de la valeur désignée est relevée de même.
Nom écrit par le code (B253) : l'établissement seul, et la commune s'il ne la dit pas, quand la ligne avant le jeton ou
l'intertitre de son bloc dit déjà le type de formation et qu'aucune autre formation désignée n'a le même nom court ;
sinon l'intitulé de la carte et l'établissement.

Règles d'arrondi (décision de Matteo du 14/10 ; candidats au-dessus de 1 000 : décision de Jarvis du 28/10) : places et
frais exacts ; pourcentage à l'unité, ou fraction de dénominateur 2, 3, 4, 5 ou 10 si l'écart est de 2,5 points au
plus ; candidats exacts sous 1 000, « environ » à la centaine au-dessus ; salaire médian « environ » à la centaine ;
valeurs calculées par le code « environ » à la dizaine, hypothèse dans leur libellé ; l'année est écrite quand la
conversation porte plusieurs années de la même notion pour la même formation.

Contrôles (sur le brouillon, avant toute réécriture) :
- jeton invalide : identifiant non rendu dans la conversation, libellé inconnu pour lui, ou ambigu (deux valeurs
  différentes pour le même libellé et la même année) ;
- chiffre libre : un %, un montant, des places, un effectif ou une fraction hors jeton, sauf s'il vient de l'élève ou
  s'il est porté par une valeur qui n'est pas celle d'une formation (chiffres nationaux, procédures) ;
- valeur hors phrase : voir `[[ID#Libellé]]` ci-dessus ;
- lieu concurrent : la proposition d'un jeton nomme la commune ou le site d'une autre formation rendue, et pas les
  siens (« à Saint-Charles, [[psup:39213|Taux d'accès]] », cas V-INF-11.0 du banc v2p).
Un relevé déclenche la réécriture (une seule, comme aujourd'hui) ; ce qui reste après elle est retiré par phrase. Un
jeton qui reste mal formé ou tronqué après le rendu n'est jamais servi : sa phrase est retirée.

B285, secours sans perte (`docs/chiffres/CONCEPTION-B285-secours-sans-perte.md`, validée par Jarvis le 28/10) : une
phrase juste n'est jamais retirée parce qu'une réécriture a manqué l'échéance.
- Valeur hors proposition, la proposition ne désignant aucune formation, ou désignant la sienne parmi d'autres : gardée,
  sans réécriture ; le code écrit le nom court de sa formation à côté (`nommer`), hors des parenthèses du modèle. La
  paire est juste par construction : la valeur et le nom sortent du même identifiant.
- Proposition qui désigne une autre formation et pas la sienne, ou année écrite contredite : paire suspecte, réécriture
  puis retrait, comme avant (témoin Saint-Charles).
- Jeton invalide d'un identifiant rendu : réécriture, puis « (chiffre à vérifier sur sa fiche officielle) » à sa place,
  jamais un nombre ; un identifiant jamais rendu reste retiré.
- Chiffre libre et lieu concurrent : retirés, comme avant (auto-désignation écartée : 7,4 % de paires fausses).

Jeton de citation (réserve de Jarvis du 28/10 sur B285, forme validée le 28/10) : `[[ID#Texte publié par la source]]`
est rendu par le texte de la fiche ID, entre guillemets, recopié à l'octet, avec sa source, son établissement et son
année : « « 30260 euros en 2024 (10400 euros en 1re année, ...) » (selon l'Onisep, EPITA Paris, 2024) ». Le code le
cherche dans le bloc `[fiche ID]` des sorties d'outils de la conversation, jamais ailleurs ; texte de plus de 300
caractères coupé à la fin de la phrase qui porte le premier montant, la coupe marquée « […] ». Rendu après les
contrôles, qui ne lisent pas ses nombres ; exempté de la règle de même proposition (la citation nomme son établissement).

Valeurs calculées à la lecture d'une fiche (table fermée, Jarvis le 28/10 : « tout ajout se fait sur un besoin
mesuré ») : coût sur la durée du diplôme (droits annuels + CVEC, fois la durée ; durées du prompt validé par Matteo,
v8 ligne 31) ; part des admis avec mention (100 - sans mention) ; part mention bien ou mieux (B + TB + TBF).

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `rendu_decale` : chaque valeur rendue est décalée de 1 ;
- `jeton_non_rendu_accepte` : un identifiant jamais rendu par un outil est rendu quand même ;
- `chiffre_libre_laisse` : aucun chiffre libre n'est relevé ;
- `lieu_concurrent_ignore` : aucun lieu concurrent n'est relevé ;
- `arrondi_hors_regle` : la fraction est donnée quel que soit l'écart ;
- `jeton_brut_garde` : un jeton mal formé ou tronqué reste dans le texte ;
- `derives_absents` : aucune valeur calculée n'est ajoutée à la lecture d'une fiche.
- `valeur_hors_phrase_acceptee` : un jeton de valeur est accepté dans n'importe quelle phrase ;
- `nom_toujours_complet` : le nom court n'est jamais écrit (B253) ;
- `portee_absente` : la valeur d'un ensemble (B241) est écrite sans sa portée ;
- `nom_secours_autre_formation` : le nom écrit à côté d'une valeur hors proposition (B285) est celui d'une autre
  formation de la conversation ;
- `citation_autre_fiche` : la citation prend le texte publié de n'importe quelle fiche lue, pas celle de son identifiant ;
- `fraction_de_ses_ignoree` : « un tiers de ses admis » n'est pas lu (B281) ;
- `fraction_eleve_large` : toute fraction est prise pour celle de l'élève dès qu'il en a dit une (B283) ;
- `compte_voeux_large` : tout « N vœux » est pris pour un compte des formations désignées (B282) ;
- `portee_nationale_nommee` : une valeur nationale ou d'université est traitée comme une valeur de la formation, donc
  nommée par B285 (défaut de l'éclaireur ciblé du 29/10) ;
- `fraction_des_brute` : la forme orale reste « 1 sur 2 des diplômés » ;
- `nom_ambigu_ecrit` : le code écrit le nom d'une formation même quand une autre formation désignée a le même ;
- `annee_propre_contredite` : un jeton daté suivi de sa propre année est comparé aux autres années de la proposition
  (B293) ;
- `depuis_annee_contredite` : « depuis 2023 » contredit la valeur de 2025 même quand la série est constante (B302) ;
- `parenthese_doublee` : un nombre discordant seul entre parenthèses devient « ((chiffre à vérifier ...)) » (B303).
"""
from __future__ import annotations

import math
import os
import re
import unicodedata

from src.v2 import verificateur as vf
from src.v2.designation import _ID, nom_carte

PROMPTS_CHIFFRES = ("v9", "v9l")
SABOTAGES = ("rendu_decale", "jeton_non_rendu_accepte", "chiffre_libre_laisse", "lieu_concurrent_ignore",
             "arrondi_hors_regle", "jeton_brut_garde", "derives_absents", "valeur_hors_phrase_acceptee",
             "nom_toujours_complet", "portee_absente", "nom_secours_autre_formation", "citation_autre_fiche",
             "fraction_de_ses_ignoree", "fraction_eleve_large", "compte_voeux_large", "portee_nationale_nommee",
             "fraction_des_brute", "nom_ambigu_ecrit", "annee_propre_contredite", "mot_pour_mot_ignore",
             "concordance_ignoree", "modificateur_garde", "depuis_annee_contredite", "parenthese_doublee")
ESPACES_FORMATION = ("psup", "psup_app", "mm")

JETON = re.compile(rf"\[\[({_ID})((?:\|[^\[\]|\n]+)+)\]\]")
MARQUEUR_SIMPLE = re.compile(rf"\[\[{_ID}\]\]")
MARQUEUR_SIMPLE_ID = re.compile(rf"\[\[({_ID})\]\]")
PLAGE = re.compile(rf"\[\[plage:((?:{_ID})(?:\s*,\s*{_ID})*)\|([^\[\]|\n]+)\]\]")
# Reste d'un jeton après le rendu : ouvert et jamais fermé, fermé d'un seul crochet, coupé (« [[psup:39214|Pla »).
# Jeton de valeur (exigence de Matteo 13716, relayée par Jarvis le 28/10) : la valeur seule, à la place du nombre dans la
# phrase du modèle, « elle accepte [[psup:39214#Taux d'accès]] des candidats ».
# B241 (format de Claudette 1, `Outils._bornes_ensemble`, v2s) : l'ensemble d'une recherche, `ens:` + 8 hexadécimaux,
# porte min, max et nombre de fiches renseignées d'un champ ; il se désigne par un jeton de valeur, jamais par un nom.
ENS = r"ens:[0-9a-f]{8}"
VALEUR = re.compile(rf"\[\[((?:{_ID})|{ENS})#([^\[\]|#\n]+)\]\]")
FRAGMENT = re.compile(rf"\[\[(?:plage:)?(?:{_ID})?[^\[\]\n]*[|#][^\n]*?(?:\]\]?|$)", re.MULTILINE)

DENOMINATEURS = (2, 3, 4, 5, 10)
TOLERANCE_FRACTION = 2.5
DUREES = {"licence": 3, "but": 3, "bts": 2, "master": 2}     # prompt v8, ligne 31 (validé par Matteo le 22/10)
REECRITURE_LIBRES = ("Ces chiffres sont écrits à la main : {liste}. Un chiffre de formation ne s'écrit que par un jeton "
                     "[[identifiant|Libellé]], le code écrit la valeur.")
REECRITURE_INVALIDES = "Ces jetons ne correspondent à aucune valeur lue dans cette conversation : {liste}."
REECRITURE_VALEURS = ("Dans ces phrases, une valeur [[identifiant#Libellé]] est dans une phrase qui désigne une autre "
                      "formation, ou l'année écrite n'est pas celle de la valeur : {liste}. Mets la valeur dans la "
                      "phrase où tu désignes sa formation ; pour une autre année, ajoute-la au libellé (@2024).")
# B285 : à la place d'un jeton invalide d'un identifiant rendu, après la réécriture (texte de Jarvis, 28/10).
FICHE = "(chiffre à vérifier sur sa fiche officielle)"
# Jeton de citation : le libellé, normalisé, et la ligne de la sortie d'outil qui porte le texte (`outils.py`, rendu de
# `cout.detail`, relevé sur les traces de l'éclaireur du 28/10 : « - Texte publié par la source : <texte> (2024, S3).
# Définition : ... »), et la ligne « Sources : S1 ... ; S3 Onisep, Idéo-... » du même résultat.
CITATION = "texte publie par la source"
LIGNE_TEXTE = re.compile(r"^- Texte publié par la source : (?P<texte>.+?) \((?P<annee>\d{4}), (?P<s>S\d+)\)\. Définition :",
                         re.M)
CITATION_MAX = 300
ARTICLES = {"Onisep": "l'Onisep"}
REECRITURE_LIEUX = ("Dans ces phrases, le jeton ne désigne pas la formation que la phrase nomme : {liste}. Mets le "
                    "jeton de la bonne formation, ou retire le nom.")


def _leviers() -> set[str]:
    """Leviers posés : un nom, ou plusieurs séparés par des virgules (le test de falsification des tolérances en
    coupe deux à la fois)."""
    return {x.strip() for x in (os.environ.get("ORIENTIA_SABOTAGE_V2") or "").split(",")} & set(SABOTAGES)


def _leve(nom: str) -> bool:
    return nom in _leviers()


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").replace("’", "'")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s).strip(" :").lower()


def sans_parenthese_finale(libelle: str) -> str:
    """Le libellé sans sa parenthèse finale, imbrications comprises (« Insertion, taux d'emploi à 6 mois (InserJeunes,
    ..., BTS ... (prédécesseur du BTS CIEL ...)) »). Éclaireur du 28/10, V-INF-03.0 : le motif sans imbrication laissait
    la parenthèse, et « taux d'emploi à 6 mois », recopié juste par le modèle, était refusé."""
    t = (libelle or "").rstrip()
    if not t.endswith(")"):
        return t
    profondeur = 0
    for i in range(len(t) - 1, -1, -1):
        profondeur += {")": 1, "(": -1}.get(t[i], 0)
        if profondeur == 0:
            return t[:i].rstrip()
    return t


def variantes(libelle: str) -> set[str]:
    """Les formes sous lesquelles la sortie d'outil écrit ce libellé devant sa valeur."""
    complet = norme(libelle)
    sans_par = norme(sans_parenthese_finale(libelle))
    sans_insertion = re.sub(r"^insertion, ", "", sans_par)
    return {complet, sans_par, sans_insertion}


def _annee(cle: str) -> str:
    return cle.partition("@")[2]


def analyser(groupe: str) -> list[dict]:
    """`|Places|Taux d'accès@2024~` -> [{libelle, annee, fraction}]."""
    out = []
    for brut in [x.strip() for x in groupe.split("|") if x.strip()]:
        fraction = brut.endswith("~")
        brut = brut.rstrip("~").strip()
        b = re.search(r":(min|max)$", brut)
        if b:
            brut = brut[:b.start()].strip()
        m = re.search(r"@(\d{4})$", brut)
        out.append({"libelle": brut[:m.start()].strip() if m else brut, "annee": m.group(1) if m else None,
                    "fraction": fraction, "borne": b.group(1) if b else None})
    return out


def est_ensemble(id_: str) -> bool:
    return (id_ or "").startswith("ens:")


def est_citation(libelle: str) -> bool:
    return norme(sans_parenthese_finale(libelle)) == CITATION


def _bloc(texte: str, id_: str) -> str | None:
    """Le bloc `[fiche ID]` d'une sortie d'outil, jusqu'au bloc suivant."""
    i = texte.find(f"[fiche {id_}]")
    if i < 0:
        return None
    j = texte.find("\n[fiche ", i + 1)
    return texte[i:j if j > 0 else len(texte)]


def citation(id_: str, textes: list[str], par_id: dict) -> str | None:
    """« « texte » (selon la source, établissement, année) », le texte de la fiche ID recopié à l'octet ; None si aucune
    sortie d'outil de la conversation ne porte de texte publié pour cette fiche."""
    for t in reversed(textes or []):
        if _leve("citation_autre_fiche"):
            m = LIGNE_TEXTE.search(t)
        else:
            bloc = _bloc(t, id_)
            m = LIGNE_TEXTE.search(bloc) if bloc else None
        if not m:
            continue
        sources = next((x for x in t.split("\n") if x.startswith("Sources :")), "")
        s = re.search(rf"\b{m.group('s')} ([^;,]+)", sources)
        source = s.group(1).strip() if s else None
        texte = m.group("texte")
        if len(texte) > CITATION_MAX:
            fin = re.search(r"\d[^.]*\.", texte)
            texte = f"{texte[:fin.end()]} […]" if fin else texte
        etab = (par_id.get(id_) or {}).get("etablissement") or id_
        attribution = ", ".join(filter(None, [f"selon {ARTICLES.get(source, source)}" if source else None, etab,
                                              m.group("annee")]))
        return f"« {texte} » ({attribution})"
    return None


def ensemble(id_: str, demande: dict, valeurs: list[dict]) -> dict | None:
    """Min, max et nombre de fiches renseignées d'un ensemble pour le libellé demandé (« coût de scolarité annuel »,
    « taux d'accès (session 2025) » ou « taux d'accès »), avec sa portée ; None s'il manque une borne."""
    cible = norme(demande["libelle"])
    par_borne = {}
    for v in valeurs:
        if v.get("id") != id_:
            continue
        base, _, borne = v["cle"].rpartition(":")
        lib = re.sub(r",\s+(?:minimum|maximum) sur les .*$", "", v.get("libelle") or "")
        if borne in ("min", "max") and cible in variantes(lib):
            par_borne[borne] = v
            par_borne["cle"] = base
    if "min" not in par_borne or "max" not in par_borne:
        return None
    n = next((v for v in valeurs if v.get("id") == id_ and v["cle"] == f"{par_borne['cle']}:n"), None)
    return {"min": par_borne["min"], "max": par_borne["max"], "n": n,
            "portee": re.sub(r"^ensemble\s*:\s*", "", par_borne["min"].get("portee") or "")}


def ecrire_ensemble(e: dict, borne: str | None) -> str:
    """« de 2 972 € à 5 562 € (sur les 245 formations de cette recherche, 30 renseignées) », ou une borne seule ; la
    portée est toujours écrite."""
    d = {"fraction": False}
    if _leve("portee_absente"):
        return ecrire_valeur(e[borne or "max"], d, False)
    if borne:
        return f"{ecrire_valeur(e[borne], d, False)} ({'minimum' if borne == 'min' else 'maximum'} {e['portee']})"
    return f"de {ecrire_valeur(e['min'], d, False)} à {ecrire_valeur(e['max'], d, False)} ({e['portee']})"


def resoudre(id_: str, demande: dict, valeurs: list[dict]) -> tuple[dict | None, str | None, bool]:
    """(valeur, motif d'invalidité, plusieurs années dans la conversation)."""
    cible = norme(demande["libelle"])
    cands = [v for v in valeurs if v.get("id") == id_ and cible in variantes(v.get("libelle") or "")]
    if not cands:
        return None, "libelle_inconnu", False
    annees = {_annee(v["cle"]) for v in cands}
    if demande["annee"]:
        cands = [v for v in cands if _annee(v["cle"]) == demande["annee"]]
        if not cands:
            return None, "annee_inconnue", len(annees) > 1
    elif len(annees) > 1:
        derniere = max(annees)
        cands = [v for v in cands if _annee(v["cle"]) == derniere]
    distincts = {(v["cle"], v["valeur"]) for v in cands}
    if len({x[1] for x in distincts}) > 1:
        return None, "ambigu", len(annees) > 1
    return cands[0], None, len(annees) > 1


# ── Écriture des valeurs ──────────────────────────────────────────────────────────────────────

def arrondi(v: float, pas: float = 1) -> float:
    """Au plus proche, la moitié vers le haut (l'arrondi de Python va au pair : 2 450 donnait 2 400, mesuré au rejeu du
    28/10)."""
    return math.floor(v / pas + 0.5) * pas


def nombre(v: float) -> str:
    """Entier à espaces de milliers, ou une décimale à la virgule."""
    if float(v).is_integer():
        return f"{int(v):,}".replace(",", " ")
    return f"{v:.1f}".replace(".", ",")


def _fraction(pct: float) -> tuple[int, int] | None:
    meilleur = None
    for d in DENOMINATEURS:
        n = int(arrondi(pct * d / 100))
        if not 0 < n < d:
            continue
        ecart = abs(100 * n / d - pct)
        if (ecart <= TOLERANCE_FRACTION or _leve("arrondi_hors_regle")) and (
                meilleur is None or ecart < meilleur[0] - 1e-9):
            meilleur = (ecart, n, d)
    return (meilleur[1], meilleur[2]) if meilleur else None


def _notion(cle: str) -> str:
    return cle.partition("@")[0]


# Forme courte des notions les plus citées (mesure `docs/chiffres/mesures/notions_citees.txt` : les 13 premières portent
# 66 % des chiffres adossés). Les autres : « libellé : valeur ».
COURTES = {
    "taux_acces": "taux d'accès {v}",
    "places": "{v} places",
    "capacite_accueil": "capacité d'accueil {v} places",
    "candidats_ont_postule": "{v} candidats",
    "cout.droits_inscription_eur": "droits d'inscription {v} par an",
    "cout.cvec_eur": "CVEC {v}",
    "cout.scolarite_total_eur": "frais de scolarité du cycle {v}",
    "cout.scolarite_annuel_eur": "frais de scolarité {v} par an",
    "repartition_admis_bac_general": "{v} des admis en bac général",
    "repartition_admis_bac_techno": "{v} des admis en bac technologique",
    "repartition_admis_bac_pro": "{v} des admis en bac professionnel",
}
FRACTIONS = {
    "taux_acces": lambda n, d: f"{n} candidat{'s' if n > 1 else ''} sur {d} {'ont' if n > 1 else 'a'} reçu une "
                               f"proposition",
    "repartition_admis_bac_general": lambda n, d: f"{n} admis sur {d} en bac général",
    "repartition_admis_bac_techno": lambda n, d: f"{n} admis sur {d} en bac technologique",
    "repartition_admis_bac_pro": lambda n, d: f"{n} admis sur {d} en bac professionnel",
}


def ecrire(v: dict, demande: dict, plusieurs_annees: bool) -> str:
    """La valeur selon les règles d'arrondi, avec sa notion."""
    val = v["valeur"] + (1 if _leve("rendu_decale") else 0)
    notion, unite = _notion(v["cle"]), v["unite"]
    libelle = sans_parenthese_finale(v.get("libelle") or notion)
    if notion.startswith("derive.") and unite == "eur":
        corps = f"{libelle[:1].lower()}{libelle[1:]} : environ {nombre(arrondi(val, 10))} €"
    elif unite == "pct":
        f = _fraction(val) if demande.get("fraction") and notion in FRACTIONS else None
        if f:
            corps = FRACTIONS[notion](*f)
        else:
            txt = f"{nombre(arrondi(val))} %"
            corps = COURTES[notion].format(v=txt) if notion in COURTES else f"{libelle[:1].lower()}{libelle[1:]} : {txt}"
    elif unite == "eur":
        environ = "salaire" in notion
        txt = (f"environ {nombre(arrondi(val, 100))} €" if environ else f"{nombre(val)} €")
        corps = COURTES[notion].format(v=txt) if notion in COURTES else f"{libelle[:1].lower()}{libelle[1:]} : {txt}"
    else:
        txt = (f"environ {nombre(arrondi(val, 100))}" if unite == "effectif" and val >= 1000 else nombre(val))
        if notion in COURTES:
            corps = COURTES[notion].format(v=txt)
        else:
            corps = f"{libelle[:1].lower()}{libelle[1:]} : {txt}"
    annee = _annee(v["cle"])
    return f"{corps} en {annee}" if plusieurs_annees and annee else corps


def ecrire_valeur(v: dict, demande: dict, plusieurs_annees: bool) -> str:
    """La valeur seule, pour le jeton placé dans la phrase : « 44 % », « 2 sur 5 », « 60 places », « 178 € »,
    « environ 2 900 » ; la notion est dans la phrase du modèle."""
    val = v["valeur"] + (1 if _leve("rendu_decale") else 0)
    notion, unite = _notion(v["cle"]), v["unite"]
    if unite == "pct":
        f = _fraction(val) if demande.get("fraction") else None
        txt = f"{f[0]} sur {f[1]}" if f else f"{nombre(arrondi(val))} %"
    elif unite == "eur":
        if notion.startswith("derive."):
            txt = f"environ {nombre(arrondi(val, 10))} €"
        elif "salaire" in notion:
            txt = f"environ {nombre(arrondi(val, 100))} €"
        else:
            txt = f"{nombre(val)} €"
    elif unite == "places":
        txt = f"{nombre(val)} place{'s' if val > 1 else ''}"
    else:
        txt = f"environ {nombre(arrondi(val, 100))}" if val >= 1000 else nombre(val)
    # Pas d'année dans la phrase (« 44 % en 2025 des candidats » casse la phrase) : la valeur est celle de l'année
    # désignée (la plus récente par défaut), et une année que la phrase du modèle contredit est relevée
    # (`valeurs_hors_phrase`).
    return txt


def nom(id_: str, par_id: dict) -> str:
    f = par_id.get(id_)
    if not f:
        return id_
    lieu = nom_court(f)
    return f"{nom_carte(f)}, {lieu}" if lieu else nom_carte(f)


def nom_court(f: dict) -> str:
    """B253 : l'établissement, et la commune s'il ne la dit pas."""
    lieu = f.get("etablissement") or ""
    if f.get("commune") and norme(f["commune"]) not in norme(lieu):
        lieu = f"{lieu}, {f['commune']}" if lieu else f["commune"]
    return lieu


# B253 : mots qui disent le type d'une formation ; le nom court suffit quand le contexte du jeton en porte un.
TYPES_MOTS = {"licence": ("licence", "licences", "portail", "portails"), "but": ("but", "iut"),
              "bts": ("bts",), "master": ("master", "masters"), "ifsi": ("ifsi", "infirmier", "infirmiers"),
              "cpge": ("prepa", "prepas", "cpge", "classe preparatoire", "classes preparatoires")}


def _type_dit(f: dict, contexte: str) -> bool:
    mots = set(TYPES_MOTS.get(f.get("type") or "", ()))
    tete = norme((f.get("intitule") or "").split(" - ")[0])
    if len(tete) >= 3:
        mots.add(tete)
    c = " " + re.sub(r"[^a-z0-9. ]", " ", norme(contexte)) + " "
    return any(f" {m} " in c for m in mots)


def _contexte(lignes: list[str], k: int, debut: int) -> str:
    """Le texte de la ligne avant le jeton, et l'intertitre ou l'introduction du bloc au-dessus."""
    avant = lignes[k][:debut]
    for j in range(k - 1, max(-1, k - 12), -1):
        s = lignes[j].strip()
        if not s:
            continue
        if s.startswith("#") or (s.startswith("**") and s.rstrip(" :").endswith("**")) or s.endswith(":"):
            return f"{s} {avant}"
    return avant


# ── Rendu ─────────────────────────────────────────────────────────────────────────────────────

def _record(v: dict, ligne: str) -> dict:
    return {"valeur": v["valeur"], "unite": v["unite"], "ligne": ligne, "ambigu": False, "jeton": True,
            "porteurs": [{"id": v["id"], "cle": v["cle"], "source_id": v.get("source_id"), "valeur": v["valeur"]}]}


def jetons(texte: str, valeurs: list[dict], ids_rendus, textes: list[str] | None = None,
           par_id: dict | None = None) -> tuple[list[dict], list[dict]]:
    """(jetons valides, jetons invalides) du texte, chacun avec ses valeurs résolues ou son motif ; `textes` : les
    sorties d'outils de la conversation, où se lit le texte d'un jeton de citation."""
    rendus = set(ids_rendus or [])
    valides, invalides = [], []
    for m in JETON.finditer(texte or ""):
        id_, demandes = m.group(1), analyser(m.group(2))
        if id_ not in rendus and not _leve("jeton_non_rendu_accepte"):
            invalides.append({"jeton": m.group(0), "motif": "non_rendu"})
            continue
        res = [(d, *resoudre(id_, d, valeurs)) for d in demandes]
        fautes = [f"{d['libelle']} ({motif})" for d, _, motif, _ in res if motif]
        if fautes:
            invalides.append({"jeton": m.group(0), "motif": "; ".join(fautes)})
        else:
            valides.append({"jeton": m.group(0), "id": id_, "valeurs": [(d, v, plus) for d, v, _, plus in res]})
    for m in VALEUR.finditer(texte or ""):
        id_, d = m.group(1), analyser(m.group(2))[0]
        if est_ensemble(id_):
            # Rendu par un outil de la conversation : ses valeurs sont dans `valeurs` (pas dans `ids_rendus`).
            e = ensemble(id_, d, valeurs)
            if e is None:
                invalides.append({"jeton": m.group(0), "motif": f"{d['libelle']} (ensemble inconnu)"})
            else:
                valides.append({"jeton": m.group(0), "id": id_, "ensemble": e, "borne": d.get("borne")})
            continue
        if id_ not in rendus and not _leve("jeton_non_rendu_accepte"):
            invalides.append({"jeton": m.group(0), "motif": "non_rendu"})
            continue
        if est_citation(d["libelle"]):
            c = citation(id_, textes, par_id or {})
            if c is None:
                invalides.append({"jeton": m.group(0), "motif": f"{d['libelle']} (aucun texte publié pour cette fiche)"})
            else:
                valides.append({"jeton": m.group(0), "id": id_, "citation": c})
            continue
        v, motif, plus = resoudre(id_, d, valeurs)
        if motif:
            invalides.append({"jeton": m.group(0), "motif": f"{d['libelle']} ({motif})"})
        else:
            valides.append({"jeton": m.group(0), "id": id_, "seule": True, "valeurs": [(d, v, plus)]})
    for m in PLAGE.finditer(texte or ""):
        ids = [x.strip() for x in m.group(1).split(",")]
        d = analyser(m.group(2))[0]
        res = [(i, *resoudre(i, d, valeurs)) for i in ids]
        fautes = [f"{i} ({motif})" for i, _, motif, _ in res if motif]
        if any(i not in rendus for i in ids) and not _leve("jeton_non_rendu_accepte"):
            fautes.append("identifiant non rendu")
        if fautes or len(ids) < 2:
            invalides.append({"jeton": m.group(0), "motif": "; ".join(fautes) or "une seule formation"})
        else:
            valides.append({"jeton": m.group(0), "plage": True, "ids": ids, "demande": d,
                            "valeurs": [v for _, v, _, _ in res]})
    return valides, invalides


_UNITE_ECRITE = re.compile(r"\s(?:%|€|places?)$")


def _ecrire_plage(j: dict, unite_ecrite_apres: bool = False) -> str:
    """« de 32 à 36 % (sur ces 3 formations) » : les valeurs seules, la notion est dans la phrase du modèle (reprise de
    l'éclaireur du 28/10, V-INF-11.0 : « va de part sans mention : de 32 à 36 % »). L'unité ne s'écrit qu'une fois."""
    vals = sorted(j["valeurs"], key=lambda v: v["valeur"])
    d = dict(j["demande"], fraction=False)
    a, b = ecrire_valeur(vals[0], d, False), ecrire_valeur(vals[-1], d, False)
    a = _UNITE_ECRITE.sub("", a) if _UNITE_ECRITE.search(b) else a
    if unite_ecrite_apres:
        b = _UNITE_ECRITE.sub("", b)
    return f"de {a} à {b} (sur ces {len(j['ids'])} formations)"


# Le modèle écrit parfois l'unité après le jeton (« [[id#Places]] places ») : le code ne la redouble pas (reprise de
# l'éclaireur du 28/10, V-INF-11.0 : « 56 places places »).
_UNITE_APRES = re.compile(r"^\s*(?:places?\b|%|€)")


def _non_rendu(x: dict) -> bool:
    return x["motif"] == "non_rendu" or "identifiant non rendu" in x["motif"]


# Forme orale suivie de son nom (éclaireur ciblé du 29/10, PIE-02.0 : « c'est plutôt 1 sur 2 des diplômés ») : le code
# écrit « 1 diplômé sur 2 » pour les noms de cette table fermée, et le pourcentage (« 48 % des diplômés ») sinon.
_NOMS_FRACTION = {"diplomes": ("diplômé", "diplômés"), "candidats": ("candidat", "candidats"),
                  "admis": ("admis", "admis"), "etudiants": ("étudiant", "étudiants"), "eleves": ("élève", "élèves"),
                  "inscrits": ("inscrit", "inscrits"), "bacheliers": ("bachelier", "bacheliers"),
                  "sortants": ("sortant", "sortants"), "apprentis": ("apprenti", "apprentis")}
_FRACTION_DES = re.compile(VALEUR.pattern + r"(?P<suite>\s+(?:des|de ces|de ses|de leurs)\s+(?P<nom>[\wÀ-ÿ]+))")


def _forme_orale_nommee(j: dict, m: re.Match) -> str | None:
    """« N nom(s) sur D » à la place de « [[id#...~]] des noms », ou « X % des noms » ; None si rien à changer."""
    d, v, _ = j["valeurs"][0]
    if not d.get("fraction") or v["unite"] != "pct" or _leve("fraction_des_brute"):
        return None
    f = _fraction(v["valeur"] + (1 if _leve("rendu_decale") else 0))
    formes = _NOMS_FRACTION.get(norme(m.group("nom")))
    if f is None:
        return None
    if formes is None:
        return f"{ecrire_valeur(v, dict(d, fraction=False), False)}{m.group('suite')}"
    return f"{f[0]} {formes[0] if f[0] == 1 else formes[1]} sur {f[1]}"


def rendre(texte: str, valeurs: list[dict], ids_rendus, par_id: dict,
           textes: list[str] | None = None) -> tuple[str, list[dict], list[dict]]:
    """Texte rendu, valeurs écrites (au format des chiffres adossés du vérificateur), jetons invalides. Un jeton
    invalide d'un identifiant rendu devient FICHE (B285) ; celui d'un identifiant jamais rendu reste, et sa phrase part
    avec `retirer_fragments`."""
    valides, invalides = jetons(texte, valeurs, ids_rendus, textes, par_id)
    par_jeton = {j["jeton"]: j for j in valides}
    fiche = {x["jeton"] for x in invalides if not _non_rendu(x)}
    # B253 : deux formations désignées au même nom court gardent leur nom complet.
    designes = set(MARQUEUR_SIMPLE_ID.findall(texte or "")) | {j["id"] for j in valides
                                                               if "id" in j and not est_ensemble(j["id"])}
    courts: dict[str, set] = {}
    for i in designes:
        if i in par_id:
            courts.setdefault(norme(nom_court(par_id[i])), set()).add(i)
    ecrites: list[dict] = []
    lignes = (texte or "").split("\n")
    sortie = []
    for k, ligne in enumerate(lignes):
        def un(m, ligne=ligne, k=k):
            j = par_jeton.get(m.group(0))
            if j is None:
                if m.group(0) not in fiche:
                    return m.group(0)
                jm = JETON.fullmatch(m.group(0))
                if jm and jm.group(1) in par_id:
                    return f"{nom(jm.group(1), par_id)} [[{jm.group(1)}]] {FICHE}"
                return FICHE
            if j.get("citation"):
                return j["citation"]
            if j.get("plage"):
                ecrites.extend(_record(v, ligne) for v in j["valeurs"])
                txt = _ecrire_plage(j, bool(_UNITE_APRES.match(ligne[m.end():])))
                # « va de [[plage:...]] » : le « de » est déjà écrit (prototype B285, V-INF-11.0 : « va de de 32 à 36 % »)
                return txt[3:] if re.search(r"\bde\s*$", ligne[:m.start()]) else txt
            if j.get("ensemble"):
                e, borne = j["ensemble"], j.get("borne")
                ecrites.extend(_record(e[b], ligne) for b in ((borne,) if borne else ("min", "max")))
                return ecrire_ensemble(e, borne)
            ecrites.extend(_record(v, ligne) for _, v, _ in j["valeurs"])
            if j.get("seule"):
                d, v, plus = j["valeurs"][0]
                txt = ecrire_valeur(v, d, plus)
                return _UNITE_ECRITE.sub("", txt) if _UNITE_APRES.match(ligne[m.end():]) else txt
            corps = ", ".join(ecrire(v, d, plus) for d, v, plus in j["valeurs"])
            f = par_id.get(j["id"])
            court = (f is not None and not _leve("nom_toujours_complet") and nom_court(f)
                     and len(courts.get(norme(nom_court(f)), ())) == 1 and _type_dit(f, _contexte(lignes, k, m.start())))
            return f"{nom_court(f) if court else nom(j['id'], par_id)} [[{j['id']}]] ({corps})"
        def oral(m):
            j = par_jeton.get(m.group(0)[:m.start("suite") - m.start()])
            txt = _forme_orale_nommee(j, m) if j and j.get("seule") else None
            if txt is None:
                return m.group(0)
            ecrites.extend(_record(v, ligne) for _, v, _ in j["valeurs"])
            return txt
        sortie.append(PLAGE.sub(un, VALEUR.sub(un, JETON.sub(un, _FRACTION_DES.sub(oral, ligne)))))
    return "\n".join(sortie), ecrites, invalides


def retirer_phrases_marquees(texte: str, a_retirer) -> tuple[str, list[str]]:
    """Retire les phrases (ou lignes de tableau) désignées par `a_retirer`, un prédicat sur la phrase ; garde les puces
    et les lignes vides comme `verificateur.retirer_phrases`. Rend (texte, phrases retirées)."""
    retirees, lignes_out = [], []
    for ligne in (texte or "").split("\n"):
        if ligne.strip().startswith("|"):
            if a_retirer(ligne.strip()):
                retirees.append(ligne.strip())
            else:
                lignes_out.append(ligne)
            continue
        m = re.match(r"^(\s*(?:[-*•]|\d+[.)]|#+|>)\s+)?(.*)$", ligne)
        prefixe, corps = m.group(1) or "", m.group(2)
        phrases = vf._PHRASE.split(corps)
        if not any(a_retirer(ph.strip()) for ph in phrases if ph.strip()):
            lignes_out.append(ligne)
            continue
        gardees = []
        for ph in phrases:
            if ph.strip() and a_retirer(ph.strip()):
                retirees.append(ph.strip())
            elif ph.strip():
                gardees.append(ph.strip())
        if gardees:
            lignes_out.append(prefixe + " ".join(gardees))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lignes_out)).strip(), retirees


def retirer_fragments(texte: str) -> tuple[str, list[str]]:
    """Garde du flux : aucune phrase ne part avec un reste de jeton (mal formé, invalide resté, tronqué)."""
    if _leve("jeton_brut_garde") or not FRAGMENT.search(texte or ""):
        return texte, []
    return retirer_phrases_marquees(texte, lambda ph: bool(FRAGMENT.search(ph)))


# ── Contrôles du brouillon ────────────────────────────────────────────────────────────────────

def masquer(texte: str) -> str:
    """Le texte vu par les autres contrôles : un jeton redevient le marqueur du lot B, sans ses libellés (aucun nombre
    d'un jeton n'est lu ailleurs que par le rendu)."""
    marqueur = lambda m: " " if est_ensemble(m.group(1)) else f"[[{m.group(1)}]]"      # noqa: E731
    return PLAGE.sub(" ", VALEUR.sub(marqueur, JETON.sub(marqueur, texte or "")))


# Montants nationaux par nature, portés dans la base par chaque fiche publique : barème des droits d'inscription et
# CVEC. Les citer en général (« 178 € de droits + 105 € de CVEC ») n'est pas un chiffre d'une formation. Mesure du 28/10
# (`docs/chiffres/mesures/faux_positifs_libres/`, risque de Matteo 13723) : c'est la seule classe de phrases justes que
# le contrôle relevait sans qu'un jeton puisse les écrire naturellement ; sources relevées sur les traces d'octobre
# (cout.droits_inscription_eur : tableau_droits_2026_2027 823 fois, service_public_f36520 87 ; cout.cvec_eur :
# service_public_f36520 801).
SOURCES_NATIONALES = ("tableau_droits_2026_2027", "service_public_f36520")


def _de_formation(p: dict, valeurs_par_cle: dict) -> bool:
    v = valeurs_par_cle.get((p["id"], p["cle"]))
    portee = (v or {}).get("portee")
    if est_ensemble(p["id"]):
        return True          # une borne d'ensemble écrite à la main perdrait sa portée : elle passe par un jeton
    if p.get("source_id") in SOURCES_NATIONALES:
        return False
    return (p["id"] or "").split(":")[0] in ESPACES_FORMATION and portee in ("formation", None)


# B281 (éclaireur du 28/10, V-INF-02.0 : « un tiers de ses admis » passé sans jeton) : la fraction en mots après « de
# ses » ou « de nos », que `verificateur._FRACTION_MOT` ne lit pas (« des », « de ces », « de leurs »). Lue ici et pas
# dans le vérificateur, servi en prod (décision de Jarvis du 28/10 : la v2r ne bouge pas) ; vocabulaire et qualificatifs
# repris du vérificateur, seul le déterminant change.
_FRACTION_SES = re.compile(vf._QUALIF + r"\b(?:la\s+)?(?P<f>" + "|".join(vf._VALEUR_MOT) + r")\s+(?:de ses|de nos)\s+"
                           r"(?:\w+\s+)?(?P<nom>" + vf._PERSONNES + r")\b", re.IGNORECASE)
_VOEUX = re.compile(r"(?<![\d.,])(\d+)\s+v(?:oe|œ)ux\b", re.IGNORECASE)


def _fractions_de_ses(texte: str, valeurs: list[dict]) -> list[dict]:
    if _leve("fraction_de_ses_ignoree"):
        return []
    out = []
    for ligne in (texte or "").splitlines():
        for m in _FRACTION_SES.finditer(ligne):
            n, d = vf._VALEUR_MOT[m["f"].lower()]
            unite = f"{vf._UNITE_QUALIF[(m['q'] or '').lower() or None]}:{vf._classe(m['nom'])}"
            porteurs = [{"id": v["id"], "cle": v["cle"], "source_id": v["source_id"], "valeur": v["valeur"]}
                        for v in vf._porteurs(unite, 100 * n / d, valeurs)]
            out.append({"valeur": 100 * n / d, "unite": unite, "ligne": ligne, "porteurs": porteurs,
                        "ambigu": len({p["id"] for p in porteurs}) > 1})
    return out


def _de_l_eleve(c: dict, eleve) -> bool:
    """B283 (reprise de l'éclaireur du 28/10, PIE-02 : « pas neuf sur dix » répond à « 9 diplômés sur 10 ») : une
    fraction, ou un pourcentage, égale à une fraction qu'un message de l'élève a dite ; un autre chiffre, à sa tolérance
    dans la même unité."""
    fractions = [x for x, u in eleve or [] if vf.est_fraction(u)]
    if vf.est_fraction(c["unite"]) or c["unite"] == "pct":
        if _leve("fraction_eleve_large") and fractions:
            return True
        tol = 1e-6 if vf.est_fraction(c["unite"]) else 0.5
        if any(abs(x - c["valeur"]) <= tol for x in fractions):
            return True
    return any(u == c["unite"] and abs(x - c["valeur"]) <= vf.TOLERANCE.get(u, 0.5) for x, u in eleve or [])


def _comptes_de_voeux(texte: str) -> list[tuple[float, str]]:
    """B282 (même reprise, V-SAN-20.1 : « Je trouve 8 vœux de PASS ..., aux taux d'accès [[plage:...]] ») : un « N
    vœux » dont N est le nombre de formations distinctes désignées dans sa phrase (marqueurs, jetons, identifiants d'une
    fourchette) est un compte de ce qui est listé, pas un effectif de candidats. Rend (N, phrase masquée)."""
    out = []
    for ligne in (texte or "").split("\n"):
        for ph in vf._PHRASE.split(ligne):
            ids = set(MARQUEUR_SIMPLE_ID.findall(ph)) | {m.group(1) for m in JETON.finditer(ph)}
            ids |= {m.group(1) for m in VALEUR.finditer(ph) if not est_ensemble(m.group(1))}
            for m in PLAGE.finditer(ph):
                ids |= {x.strip() for x in m.group(1).split(",")}
            for m in _VOEUX.finditer(ph):
                if _leve("compte_voeux_large") or int(m.group(1)) == len(ids):
                    out.append((float(m.group(1)), masquer(ph).strip()))
    return out


def libres(texte: str, valeurs: list[dict], eleve) -> list[dict]:
    """Chiffres écrits hors jeton qui ne viennent ni de l'élève ni d'une valeur hors formation, et qui ne sont pas un
    compte des formations désignées dans leur phrase."""
    if _leve("chiffre_libre_laisse"):
        return []
    r = vf.verifier(masquer(texte), valeurs, eleve)
    par_cle = {(v.get("id"), v.get("cle")): v for v in valeurs}
    candidats = list(r["non_adosses"]) + [c for c in r["adosses"] if all(_de_formation(p, par_cle)
                                                                        for p in c["porteurs"])]
    candidats += [c for c in _fractions_de_ses(masquer(texte), valeurs)
                  if not c["porteurs"] or all(_de_formation(p, par_cle) for p in c["porteurs"])]
    comptes = _comptes_de_voeux(texte)
    return [c for c in candidats if not _de_l_eleve(c, eleve)
            and not (c["unite"] == "effectif" and any(n == c["valeur"] and ph in (c.get("ligne") or "")
                                                      for n, ph in comptes))]


def lieux(f: dict) -> set[str]:
    """Commune, site de l'établissement (« Site de Marseille Saint Charles » : aussi « saint charles »), et ce que sa
    parenthèse nomme (« Montperrin »), normalisés, tirets en espaces."""
    out = set()
    commune = norme(f.get("commune") or "")
    if commune:
        out.add(commune)
    etab = f.get("etablissement") or ""
    m = re.search(r"\bSite (?:de |d'|d’|du )?(.+)$", etab)
    if m:
        site = norme(re.sub(r"\([^()]*\)", " ", m.group(1)))
        out.add(site)
        if commune and site.startswith(commune + " "):
            out.add(site[len(commune) + 1:])
        out |= {norme(x) for x in re.findall(r"\(([^()]*)\)", m.group(1))}
    return {re.sub(r"\s+", " ", x.replace("-", " ")).strip() for x in out if len(x) >= 4}


AVANT_JETON = 80     # caractères lus devant un jeton : la place du nom que le modèle aurait écrit lui-même


def lieux_concurrents(texte: str, ids_rendus, par_id: dict) -> list[dict]:
    """Jetons précédés, dans leur phrase et depuis le jeton ou le marqueur précédent, du lieu d'une autre formation
    rendue et d'aucun des leurs (« à Saint-Charles, [[psup:39213|Taux d'accès]] »)."""
    if _leve("lieu_concurrent_ignore"):
        return []
    autres = {i: lieux(par_id[i]) for i in (ids_rendus or []) if i in par_id}
    out = []
    for ligne in (texte or "").split("\n"):
        for prop in vf._PHRASE.split(ligne):
            debut = 0
            for m in re.finditer(rf"{JETON.pattern}|{VALEUR.pattern}|{MARQUEUR_SIMPLE.pattern}", prop):
                devant, debut = prop[max(debut, m.start() - AVANT_JETON):m.start()], m.end()
                jm = JETON.fullmatch(m.group(0)) or VALEUR.fullmatch(m.group(0))
                if not jm:
                    continue
                id_ = jm.group(1)
                if est_ensemble(id_):
                    continue
                siens = lieux(par_id[id_]) if id_ in par_id else set()
                libre = " " + re.sub(r"[^a-z0-9 ]", " ", norme(devant).replace("-", " ")) + " "
                libre = re.sub(r"\s+", " ", libre)
                if any(f" {x} " in libre for x in siens):
                    continue
                # Un lieu que le nom de l'établissement du jeton contient n'est pas concurrent (« Lyon 1 » pour une
                # fiche de Villeurbanne, « Paris-Saclay » : rejeu du 28/10, 70 fausses alertes sur 3 514 sans ce filtre).
                f = par_id.get(id_) or {}
                propre = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", norme(
                    f"{f.get('etablissement') or ''} {f.get('commune') or ''}").replace("-", " "))) + " "
                vus = sorted({x for i, ls in autres.items() if i != id_ for x in ls - siens
                              if f" {x} " in libre and f" {x} " not in propre})
                if vus:
                    out.append({"jeton": m.group(0), "phrase": prop.strip(), "lieux": vus})
    return out



_PROPOSITION = re.compile(r"(?<=[;.!?])\s+")


_ANNEE_ECRITE = re.compile(r"\b(20[12]\d)\b")


def _designes(texte: str) -> set[str]:
    """Formations désignées par un marqueur ou un jeton de nom (pas par un jeton de valeur)."""
    return set(MARQUEUR_SIMPLE_ID.findall(texte)) | {m.group(1) for m in JETON.finditer(texte)}


# Portée d'une valeur, pour la règle de même proposition et le nom écrit par B285 (éclaireur ciblé du 29/10,
# `results/multiversion/2026-10-28_eclaireur_chiffres_cible/RAPPORT.md`, section 3 : B285 avait accolé le nom d'une
# formation à un chiffre national, PIE-02.0 et V-MAT-02.0 ; décision de Jarvis du 29/10). Portées relevées dans les
# traces du 28/10 : `formation` ; sans portée, `insertion.*` (InserSup de la mention dans l'établissement : le chiffre de
# la formation), `procedure`, `scei2025.*` ; `nationale`, `national` (InserSup national, SIES santé) ; `universite`
# (capacités de 2e année santé) ; `predecesseur` (insertion du BTS prédécesseur).
# - FORMATION : la règle s'applique, B285 nomme ;
# - HORS : la valeur ne dit rien d'une formation : hors de la règle, jamais nommée ;
# - le reste (prédécesseur, sans portée hors insertion) : la règle stricte s'applique, jamais nommée (une paire hors
#   proposition reste suspecte : réécriture, puis retrait).
PORTEES_HORS = ("nationale", "national", "universite")


def classe_portee(v: dict) -> str:
    p = v.get("portee")
    if p in PORTEES_HORS and not _leve("portee_nationale_nommee"):
        return "hors"
    if p == "formation" or (p is None and v["cle"].startswith("insertion.")) or p in PORTEES_HORS:
        return "formation"
    return "stricte"


def valeurs_hors_phrase(texte: str, valeurs: list[dict] | None = None) -> list[dict]:
    """Jetons de valeur dont la proposition (phrase, ou partie entre deux « ; ») ne désigne pas leur formation par son
    marqueur ou son jeton de nom, ou en désigne une autre, ou écrit une autre année que celle de la valeur.

    Règle stricte, sans tolérance. Test de falsification du 28/10 (`docs/chiffres/mesures/falsification_paires/`,
    arbitrage de Jarvis : une tolérance qui accepte des paires fausses en proportion non nulle est retirée) : sur 2 570
    paires fausses fabriquées, la formation « nommée en clair » en acceptait 31,4 %, la désignation « au-dessus »
    12,7 % (puces sœurs), puis 0,08 % restreinte à l'intertitre ; la règle stricte, 0."""
    if _leve("valeur_hors_phrase_acceptee"):
        return []
    out = []
    for ligne in (texte or "").split("\n"):
        for prop in _PROPOSITION.split(ligne):
            vals = [m for m in VALEUR.finditer(prop) if not est_ensemble(m.group(1)) and not est_citation(m.group(2))]
            resolues = {m.group(0): resoudre(m.group(1), analyser(m.group(2))[0], valeurs)[0] if valeurs is not None
                        else None for m in vals}
            vals = [m for m in vals if not (resolues[m.group(0)] and classe_portee(resolues[m.group(0)]) == "hors")]
            if not vals:
                continue
            noms = _designes(prop)
            tous = noms | {m.group(1) for m in vals}
            # L'année écrite juste après un jeton de cette année (« [[id#Taux d'accès@2024]] en 2024 ») est la sienne :
            # elle ne contredit pas les autres jetons (reprise de l'éclaireur du 28/10, V-INF-11.0 : 4 refus à tort).
            sans_dates = re.sub(r"\[\[[^\]]*@(\d{4})[^\]]*\]\]\s*[),]?\s*(?:en\s+)?\1\b", " ", prop)
            # B293 (recette du lot du 29/10, V-INF-11.0, phrase juste retirée) : ce jeton-là ne se compare pas non plus
            # aux autres années de la proposition (« ... en 2025, contre [[id#Taux d'accès@2024]] en 2024 »).
            dates_propres = set() if _leve("annee_propre_contredite") else {
                d.start() for d in re.finditer(r"\[\[[^\]]*@(\d{4})[^\]]*\]\]\s*[),]?\s*(?:en\s+)?\1\b", prop)}
            hors = VALEUR.sub(" ", JETON.sub(" ", sans_dates))
            for m in vals:
                motifs, suspect = [], False
                v = resolues[m.group(0)]
                if m.group(1) not in noms:
                    motifs.append("formation non désignée dans la phrase")
                    # B285 : la proposition désigne une autre formation, pas la sienne ; ou la valeur n'est pas de
                    # portée formation (prédécesseur...) et le code ne la nommera pas. B292 (29/10) : la garder quand
                    # son bloc parle de sa formation acceptait en silence 11,0 % des paires fausses fabriquées
                    # (`docs/chiffres/mesures/falsification_paires/resultat_bloc.json`) : retiré.
                    suspect = bool(noms) or bool(v and classe_portee(v) == "stricte")
                elif len(tous) > 1:
                    motifs.append("plusieurs formations désignées dans la phrase")
                    suspect = bool(v and classe_portee(v) == "stricte")
                if valeurs is not None and m.start() not in dates_propres:
                    ecrites = set(_ANNEE_ECRITE.findall(hors))
                    if v and not _leve("depuis_annee_contredite"):
                        ecrites -= _depuis_constante(hors, v, valeurs)
                    if v and _annee(v["cle"]) and ecrites and _annee(v["cle"]) not in ecrites:
                        motifs.append(f"année écrite {', '.join(sorted(ecrites))}, valeur de {_annee(v['cle'])}")
                        suspect = True
                if motifs:
                    out.append({"jeton": m.group(0), "phrase": prop.strip(), "motif": " ; ".join(motifs),
                                "suspect": suspect})
    return out


def _depuis_constante(hors: str, v: dict, valeurs: list[dict]) -> set[str]:
    """B302 (éclaireur 2 de la voie (b), 29/10, V-INF-13.0 : « 104 places, inchangées depuis 2023 », phrase juste
    retirée) : les années écrites après « depuis » qui ne contredisent pas la valeur, parce que chaque année de celle-là
    à celle de la valeur porte la même valeur dans les valeurs lues. Une année manquante ou une valeur différente : la
    contradiction reste."""
    fin = _annee(v["cle"])
    if not fin.isdigit():
        return set()
    champ, out = v["cle"].partition("@")[0], set()
    serie = {_annee(x["cle"]): x.get("valeur") for x in valeurs
             if x.get("id") == v.get("id") and x["cle"].partition("@")[0] == champ}
    for debut in re.findall(r"\bdepuis\s+(20[12]\d)\b", hors):
        if int(debut) < int(fin) and all(serie.get(str(a)) == v.get("valeur") for a in range(int(debut), int(fin) + 1)):
            out.add(debut)
    return out


def _hors_parentheses(prop: str, pos: int) -> int:
    """La position d'insertion ramenée après la parenthèse du modèle qui la contient (le contenu des jetons, dont les
    libellés ont des parenthèses, n'est pas compté)."""
    plat = re.sub(r"\[\[[^\]]*\]\]", lambda m: "x" * len(m.group(0)), prop)
    profondeur = 0
    for c in plat[:pos]:
        profondeur += {"(": 1, ")": -1}.get(c, 0)
    i = pos
    while profondeur > 0 and i < len(plat):
        profondeur += {"(": 1, ")": -1}.get(plat[i], 0)
        i += 1
    return i if profondeur == 0 else pos


def _designees(texte: str) -> list[str]:
    return list(dict.fromkeys(MARQUEUR_SIMPLE_ID.findall(texte or "") + [m.group(1) for m in JETON.finditer(texte or "")]
                              + [m.group(1) for m in VALEUR.finditer(texte or "") if not est_ensemble(m.group(1))]))


def nom_distinctif(id_: str, designes: list[str], par_id: dict) -> str:
    """Le nom écrit par B285 (accord de Jarvis du 29/10, mesure `docs/chiffres/mesures/nom_distinctif.json`, 431
    réponses : médiane 50 -> 44 caractères, 90e centile 139 -> 100) : le nom court (B253) si aucune autre formation
    désignée n'a le même ; sinon le dernier segment de l'intitulé qu'aucune rivale ne porte, suivi du nom court
    (« Parcours DEFI Mathématiques, Université de Rennes (EPE) ») ; sinon le nom complet, « (en apprentissage) » quand
    la fiche l'est et pas une rivale."""
    f = par_id[id_]
    court = nom_court(f)
    rivaux = [i for i in designes if i != id_ and i in par_id and norme(nom_court(par_id[i])) == norme(court)]
    if court and not rivaux:
        return court
    autres = {norme(x) for i in rivaux for x in (par_id[i].get("intitule") or "").split(" - ")}
    propres = [x.strip() for x in (f.get("intitule") or "").split(" - ") if x.strip() and norme(x) not in autres]
    if propres and court:
        return f"{propres[-1]}, {court}"
    appr = f.get("apprentissage") and any(not par_id[i].get("apprentissage") for i in rivaux)
    return nom(id_, par_id) + (" (en apprentissage)" if appr else "")


def noms_ambigus(texte: str, par_id: dict) -> set[str]:
    """Formations désignées dont le nom distinctif reste celui d'une autre formation désignée du texte : des fiches aux
    attributs publics identiques (mesure du 29/10 : 43 sur 2 108 formations désignées, dans 18 réponses sur 431 ; EPITA
    x3, Lyon 2, PASS de Rennes, MIAGE de Nantes). Le code n'écrit jamais leur nom : critère de Jarvis, aucun nom
    ambigu ; leur valeur hors proposition suit la règle stricte."""
    if _leve("nom_ambigu_ecrit"):
        return set()
    ids = [i for i in _designees(texte) if i in par_id]
    noms = {i: norme(nom_distinctif(i, ids, par_id)) for i in ids}
    return {i for i in ids if any(noms[j] == noms[i] for j in ids if j != i)}


def nommer(texte: str, valeurs: list[dict], ids_rendus, par_id: dict) -> tuple[str, list[dict]]:
    """B285 : le nom de leur formation à côté des valeurs hors proposition non suspectes, de portée formation.
    - Une seule formation en jeu dans la proposition : son nom en fin de proposition, hors des parenthèses du modèle ;
      plusieurs : en fin de proposition, « (dans l'ordre : A ; B) », jamais au milieu de la phrase (forme demandée par
      Jarvis le 29/10, après l'éclaireur ciblé : « 82 % (IUT ...) des admis à Aix »).
    - Un nom à chaque proposition. B292 (29/10) : « un nom par bloc » (aucun nom quand le bloc parle déjà de la
      formation) acceptait en silence 11,0 % des paires fausses fabriquées, contre 0 avec un nom par proposition
      (`docs/chiffres/mesures/falsification_paires/resultat_bloc.json`) : retiré, la répétition reste (B288).
    - Le nom distinctif (`nom_distinctif`) ; jamais un nom ambigu (`noms_ambigus` : la valeur est alors suspecte au
      contrôle, réécrite puis retirée, et n'arrive pas ici). Rend (texte, noms écrits)."""
    designes = [i for i in _designees(texte) if i in par_id]
    ambigus = noms_ambigus(texte, par_id)
    autres = [i for i in list(ids_rendus or []) + designes if i in par_id]

    def libelle(id_: str) -> str:
        if _leve("nom_secours_autre_formation"):
            id_ = next((i for i in autres if i != id_), id_)
        return nom_distinctif(id_, designes, par_id) if id_ in par_id else id_

    ecrits, sortie = [], []
    for ligne in (texte or "").split("\n"):
        morceaux = re.split(r"((?<=[;.!?])\s+)", ligne)
        for k in range(0, len(morceaux), 2):
            prop = morceaux[k]
            a_nommer = {x["jeton"] for x in valeurs_hors_phrase(prop, valeurs) if not x["suspect"]}
            # un jeton invalide n'a pas de paire à prouver : `rendre` écrit FICHE à sa place, sans nom
            vals = [m for m in VALEUR.finditer(prop) if m.group(0) in a_nommer
                    and resoudre(m.group(1), analyser(m.group(2))[0], valeurs)[0] is not None]
            ids = [i for i in dict.fromkeys(m.group(1) for m in vals) if i not in ambigus]
            if not ids:
                continue
            fin = _hors_parentheses(prop, re.search(r"[.;:!?]?\s*$", prop).start())
            noms_ecrits = [libelle(i) for i in ids]
            ajout = noms_ecrits[0] if len(ids) == 1 else "dans l'ordre : " + " ; ".join(noms_ecrits)
            morceaux[k] = f"{prop[:fin]} ({ajout}){prop[fin:]}"
            ecrits += [{"id": i, "nom": n} for i, n in zip(ids, noms_ecrits)]
        sortie.append("".join(morceaux))
    return "\n".join(sortie), ecrits


def controler(texte: str, valeurs: list[dict], eleve, ids_rendus, par_id: dict,
              textes: list[str] | None = None) -> dict:
    """Relevés du brouillon. `valeurs_hors_phrase` : les paires suspectes seules (réécriture, puis retrait) ;
    `valeurs_a_nommer` : les valeurs hors proposition que le code nommera (B285), sans réécriture."""
    valides, invalides = jetons(texte, valeurs, ids_rendus, textes, par_id)
    hors = valeurs_hors_phrase(texte, valeurs)
    ambigus = noms_ambigus(texte, par_id)
    for x in hors:
        if not x["suspect"] and VALEUR.match(x["jeton"]).group(1) in ambigus:
            x["suspect"], x["motif"] = True, f"{x['motif']} ; nom de formation ambigu, le code ne peut pas la nommer"
    return {"chiffres_libres": libres(texte, valeurs, eleve), "jetons_invalides": invalides,
            "lieux_concurrents": lieux_concurrents(texte, ids_rendus, par_id),
            "valeurs_hors_phrase": [x for x in hors if x["suspect"]],
            "valeurs_a_nommer": [x for x in hors if not x["suspect"]], "jetons": len(valides)}


def message(v: dict) -> str:
    morceaux = []
    if v.get("chiffres_libres"):
        morceaux.append(REECRITURE_LIBRES.format(liste=", ".join(dict.fromkeys(
            vf._fmt(c["valeur"], c["unite"]) for c in v["chiffres_libres"]))))
    if v.get("jetons_invalides"):
        morceaux.append(REECRITURE_INVALIDES.format(liste=" ; ".join(
            f"{x['jeton']} ({x['motif']})" for x in v["jetons_invalides"])))
    if v.get("lieux_concurrents"):
        morceaux.append(REECRITURE_LIEUX.format(liste=" | ".join(x["phrase"] for x in v["lieux_concurrents"])))
    if v.get("valeurs_hors_phrase"):
        morceaux.append(REECRITURE_VALEURS.format(liste=" | ".join(f"{x['phrase']} ({x['motif']})"
                                                                    for x in v["valeurs_hors_phrase"])))
    return " ".join(morceaux)


def phrases_a_retirer(v: dict, valeurs: list[dict], eleve):
    """Prédicat des phrases à retirer après la réécriture : jeton à lieu concurrent ou à paire suspecte, chiffre libre.
    Un jeton invalide n'en retire plus aucune (B285) : `rendre` écrit FICHE à sa place, ou laisse au retrait des
    fragments celui d'un identifiant jamais rendu."""
    fautifs = [x["jeton"] for k in ("lieux_concurrents", "valeurs_hors_phrase") for x in v.get(k) or []]
    libres_restants = bool(v.get("chiffres_libres"))

    def predicat(ph: str) -> bool:
        return any(j in ph for j in fautifs) or (libres_restants and bool(libres(ph, valeurs, eleve)))
    return predicat


# ── Valeurs calculées à la lecture d'une fiche ────────────────────────────────────────────────

def derives(valeurs: list[dict], par_id: dict) -> tuple[list[dict], list[str]]:
    """Valeurs calculées par le code (table fermée) et leurs lignes de texte, par fiche lue."""
    if _leve("derives_absents"):
        return [], []
    nouvelles, lignes = [], []
    par_id_vals: dict[str, dict[str, dict]] = {}
    for v in valeurs:
        par_id_vals.setdefault(v.get("id"), {})[v["cle"]] = v
    for id_, vs in par_id_vals.items():
        f = par_id.get(id_) or {}
        ajout = []
        duree = DUREES.get(f.get("type"))
        d, c = vs.get("cout.droits_inscription_eur"), vs.get("cout.cvec_eur")
        if duree and d and c:
            ajout.append(("derive.cout_diplome", (d["valeur"] + c["valeur"]) * duree, "eur",
                          f"Coût du diplôme sur {duree} ans (droits d'inscription et CVEC annuels, fois {duree} ; "
                          f"calcul de Clairière, hors bourse)", d.get("source_id")))
        annees = {_annee(k) for k in vs if k.startswith("part_mention_")}
        for a in sorted(annees):
            sm = vs.get(f"part_mention_sans_mention@{a}")
            if sm:
                ajout.append((f"derive.part_avec_mention@{a}", 100 - sm["valeur"], "pct",
                              "Part des admis avec mention (100 moins la part sans mention ; calcul de Clairière)",
                              sm.get("source_id")))
            b, tb, tbf = (vs.get(f"part_mention_{x}@{a}") for x in ("b", "tb", "tbf"))
            if b and tb and tbf:
                ajout.append((f"derive.part_bien_ou_mieux@{a}", b["valeur"] + tb["valeur"] + tbf["valeur"], "pct",
                              "Part des admis avec mention bien ou mieux (bien, très bien, félicitations ; calcul de "
                              "Clairière)", b.get("source_id")))
        for cle, val, unite, libelle, src in ajout:
            if cle in vs:
                continue
            nv = {"valeur": round(val, 2), "unite": unite, "id": id_, "cle": cle, "source_id": src,
                  "portee": "formation", "libelle": libelle}
            nouvelles.append(nv)
            annee = _annee(cle)
            txt = f"{nombre(arrondi(val))} %" if unite == "pct" else f"{nombre(round(val, 2))} euros"
            lignes.append(f"- [{id_}] {libelle} : {txt}" + (f" (session {annee})" if annee else ""))
    return nouvelles, lignes
