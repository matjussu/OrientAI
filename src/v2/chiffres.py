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
- `nom_en_clair_ignore` : une valeur dont la formation est nommée en clair (sans marqueur) est refusée comme avant
  l'éclaireur du 28/10.
"""
from __future__ import annotations

import math
import os
import re
import unicodedata

from src.v2 import verificateur as vf
from src.v2.designation import _ID, nom_carte

PROMPTS_CHIFFRES = ("v9",)
SABOTAGES = ("rendu_decale", "jeton_non_rendu_accepte", "chiffre_libre_laisse", "lieu_concurrent_ignore",
             "arrondi_hors_regle", "jeton_brut_garde", "derives_absents", "valeur_hors_phrase_acceptee",
             "nom_toujours_complet", "nom_en_clair_ignore")
ESPACES_FORMATION = ("psup", "psup_app", "mm")

JETON = re.compile(rf"\[\[({_ID})((?:\|[^\[\]|\n]+)+)\]\]")
MARQUEUR_SIMPLE = re.compile(rf"\[\[{_ID}\]\]")
MARQUEUR_SIMPLE_ID = re.compile(rf"\[\[({_ID})\]\]")
PLAGE = re.compile(rf"\[\[plage:((?:{_ID})(?:\s*,\s*{_ID})*)\|([^\[\]|\n]+)\]\]")
# Reste d'un jeton après le rendu : ouvert et jamais fermé, fermé d'un seul crochet, coupé (« [[psup:39214|Pla »).
# Jeton de valeur (exigence de Matteo 13716, relayée par Jarvis le 28/10) : la valeur seule, à la place du nombre dans la
# phrase du modèle, « elle accepte [[psup:39214#Taux d'accès]] des candidats ».
VALEUR = re.compile(rf"\[\[({_ID})#([^\[\]|#\n]+)\]\]")
FRAGMENT = re.compile(rf"\[\[(?:plage:)?(?:{_ID})?[^\[\]\n]*[|#][^\n]*?(?:\]\]?|$)", re.MULTILINE)

DENOMINATEURS = (2, 3, 4, 5, 10)
TOLERANCE_FRACTION = 2.5
DUREES = {"licence": 3, "but": 3, "bts": 2, "master": 2}     # prompt v8, ligne 31 (validé par Matteo le 22/10)
REECRITURE_LIBRES = ("Ces chiffres sont écrits à la main : {liste}. Un chiffre de formation ne s'écrit que par un jeton "
                     "[[identifiant|Libellé]], le code écrit la valeur.")
REECRITURE_INVALIDES = "Ces jetons ne correspondent à aucune valeur lue dans cette conversation : {liste}."
REECRITURE_VALEURS = ("Dans ces phrases, une valeur [[identifiant#Libellé]] n'est pas dans la phrase qui désigne sa "
                      "formation, la phrase en désigne plusieurs, ou l'année écrite n'est pas celle de la valeur : "
                      "{liste}. Mets la valeur dans la phrase où tu désignes sa formation, et elle seule ; pour une "
                      "autre année, ajoute-la au libellé (@2024).")
REECRITURE_LIEUX = ("Dans ces phrases, le jeton ne désigne pas la formation que la phrase nomme : {liste}. Mets le "
                    "jeton de la bonne formation, ou retire le nom.")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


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
        m = re.search(r"@(\d{4})$", brut)
        out.append({"libelle": brut[:m.start()].strip() if m else brut, "annee": m.group(1) if m else None,
                    "fraction": fraction})
    return out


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
        if (ecart <= TOLERANCE_FRACTION or _sabotage() == "arrondi_hors_regle") and (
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
    val = v["valeur"] + (1 if _sabotage() == "rendu_decale" else 0)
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
    val = v["valeur"] + (1 if _sabotage() == "rendu_decale" else 0)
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


def jetons(texte: str, valeurs: list[dict], ids_rendus) -> tuple[list[dict], list[dict]]:
    """(jetons valides, jetons invalides) du texte, chacun avec ses valeurs résolues ou son motif."""
    rendus = set(ids_rendus or [])
    valides, invalides = [], []
    for m in JETON.finditer(texte or ""):
        id_, demandes = m.group(1), analyser(m.group(2))
        if id_ not in rendus and _sabotage() != "jeton_non_rendu_accepte":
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
        if id_ not in rendus and _sabotage() != "jeton_non_rendu_accepte":
            invalides.append({"jeton": m.group(0), "motif": "non_rendu"})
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
        if any(i not in rendus for i in ids) and _sabotage() != "jeton_non_rendu_accepte":
            fautes.append("identifiant non rendu")
        if fautes or len(ids) < 2:
            invalides.append({"jeton": m.group(0), "motif": "; ".join(fautes) or "une seule formation"})
        else:
            valides.append({"jeton": m.group(0), "plage": True, "ids": ids, "demande": d,
                            "valeurs": [v for _, v, _, _ in res]})
    return valides, invalides


_NOMBRE_ECRIT = re.compile(r"(?:environ )?\d(?:[\d  ]*\d)?(?:,\d)?")


def _ecrire_plage(j: dict) -> str:
    vals = sorted(j["valeurs"], key=lambda v: v["valeur"])
    bas, haut = dict(vals[0]), dict(vals[-1])
    d = dict(j["demande"], fraction=False)
    a, b = ecrire(bas, d, False), ecrire(haut, d, False)
    # « de 0 à 175 € » : la notion et l'unité ne s'écrivent qu'une fois, sur la borne haute.
    na, nb = _NOMBRE_ECRIT.search(a), _NOMBRE_ECRIT.search(b)
    if na and nb:
        texte = b[:nb.start()] + f"de {na.group(0).strip()} à {nb.group(0).strip()}" + b[nb.end():]
    else:
        texte = f"de {a} à {b}"
    return f"{texte} (sur ces {len(j['ids'])} formations)"


def rendre(texte: str, valeurs: list[dict], ids_rendus, par_id: dict) -> tuple[str, list[dict], list[dict]]:
    """Texte rendu, valeurs écrites (au format des chiffres adossés du vérificateur), jetons invalides laissés."""
    valides, invalides = jetons(texte, valeurs, ids_rendus)
    par_jeton = {j["jeton"]: j for j in valides}
    # B253 : deux formations désignées au même nom court gardent leur nom complet.
    designes = set(MARQUEUR_SIMPLE_ID.findall(texte or "")) | {j["id"] for j in valides if "id" in j}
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
                return m.group(0)
            if j.get("plage"):
                ecrites.extend(_record(v, ligne) for v in j["valeurs"])
                return _ecrire_plage(j)
            ecrites.extend(_record(v, ligne) for _, v, _ in j["valeurs"])
            if j.get("seule"):
                d, v, plus = j["valeurs"][0]
                return ecrire_valeur(v, d, plus)
            corps = ", ".join(ecrire(v, d, plus) for d, v, plus in j["valeurs"])
            f = par_id.get(j["id"])
            court = (f is not None and _sabotage() != "nom_toujours_complet" and nom_court(f)
                     and len(courts.get(norme(nom_court(f)), ())) == 1 and _type_dit(f, _contexte(lignes, k, m.start())))
            return f"{nom_court(f) if court else nom(j['id'], par_id)} [[{j['id']}]] ({corps})"
        sortie.append(PLAGE.sub(un, VALEUR.sub(un, JETON.sub(un, ligne))))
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
    if _sabotage() == "jeton_brut_garde" or not FRAGMENT.search(texte or ""):
        return texte, []
    return retirer_phrases_marquees(texte, lambda ph: bool(FRAGMENT.search(ph)))


# ── Contrôles du brouillon ────────────────────────────────────────────────────────────────────

def masquer(texte: str) -> str:
    """Le texte vu par les autres contrôles : un jeton redevient le marqueur du lot B, sans ses libellés (aucun nombre
    d'un jeton n'est lu ailleurs que par le rendu)."""
    marqueur = lambda m: f"[[{m.group(1)}]]"      # noqa: E731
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
    if p.get("source_id") in SOURCES_NATIONALES:
        return False
    return (p["id"] or "").split(":")[0] in ESPACES_FORMATION and portee in ("formation", None)


def libres(texte: str, valeurs: list[dict], eleve) -> list[dict]:
    """Chiffres écrits hors jeton qui ne viennent ni de l'élève ni d'une valeur hors formation."""
    if _sabotage() == "chiffre_libre_laisse":
        return []
    r = vf.verifier(masquer(texte), valeurs, eleve)
    par_cle = {(v.get("id"), v.get("cle")): v for v in valeurs}
    out = list(r["non_adosses"])
    out += [c for c in r["adosses"] if all(_de_formation(p, par_cle) for p in c["porteurs"])
            and not any(u == c["unite"] and abs(x - c["valeur"]) <= vf.TOLERANCE.get(u, 0.5) for x, u in eleve or [])]
    return out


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
    if _sabotage() == "lieu_concurrent_ignore":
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


# Mots d'un nom d'établissement qui ne le distinguent pas (formes de `norme`).
MOTS_GENERIQUES = {"lycee", "lycees", "universite", "institut", "ecole", "campus", "site", "prive", "privee", "public",
                   "publique", "general", "generale", "technologique", "professionnel", "polyvalent", "superieur",
                   "superieure", "centre", "formation", "formations", "saint", "sainte", "notre", "dame", "pole",
                   "france", "national", "nationale", "regional", "academie", "groupe", "faculte", "etudes", "sciences",
                   "technologie", "metiers", "enseignement", "lettres"}


def noms_en_clair(f: dict) -> set[str]:
    """Ce par quoi le texte nomme une formation sans marqueur : ses lieux (commune, site) et les mots distinctifs de
    son établissement (« brequigny », « basch », « efrei »)."""
    mots = {m for m in re.findall(r"[a-z0-9]+", norme(f.get("etablissement") or "").replace("-", " "))
            if len(m) >= 4 and m not in MOTS_GENERIQUES and not m.isdigit()}
    return lieux(f) | mots


def _nomme(noms: set[str], texte_norme: str) -> set[str]:
    return {x for x in noms if f" {x} " in texte_norme}


def _intertitre(lignes: list[str], k: int) -> str:
    """L'intertitre ou la ligne d'introduction du bloc au-dessus de la ligne k (8 lignes au plus)."""
    for j in range(k - 1, max(-1, k - 9), -1):
        s = lignes[j].strip()
        if s.startswith("#") or (s.startswith("**") and s.rstrip(" :").endswith("**")) or s.endswith(":"):
            return s
    return ""


def _designation_au_dessus(lignes: list[str], k: int, avant: str) -> set[str]:
    """La désignation la plus proche au-dessus d'une proposition : les propositions précédentes de sa ligne, sinon la
    dernière ligne de son bloc qui désigne une formation (au plus 8 lignes, lignes vides sautées, arrêt sur un
    intertitre qui n'en désigne aucune)."""
    if _designes(avant):
        return _designes(avant)
    for j in range(k - 1, max(-1, k - 9), -1):
        s = lignes[j].strip()
        if not s:
            continue
        d = _designes(s)
        if d:
            return d
        if s.startswith("#"):
            return set()
    return set()


def valeurs_hors_phrase(texte: str, valeurs: list[dict] | None = None, ids_rendus=None,
                        par_id: dict | None = None) -> list[dict]:
    """Jetons de valeur dont la formation n'est pas celle que le texte désigne à cet endroit. Accepté : la proposition
    (phrase, ou partie entre deux « ; ») désigne sa formation et elle seule ; ou elle n'en désigne aucune et la
    désignation la plus proche au-dessus (propositions précédentes de la ligne, ligne ou intertitre du bloc) est sa
    formation et elle seule (« **BUT de Lens** [[psup:7520]] » puis « - [[psup:7520#Places]] »). Refusé : la valeur
    d'Aix dans une phrase qui désigne Saint-Charles, ou après elle (« Elle accepte [[psup:39213#Taux d'accès]] »).
    Éclaireur du 28/10 : la règle limitée à la proposition refusait 25 des 37 relevés des 1ers brouillons, des puces
    sous l'intertitre de leur formation."""
    if _sabotage() == "valeur_hors_phrase_acceptee":
        return []
    out = []
    lignes = (texte or "").split("\n")
    for k, ligne in enumerate(lignes):
        debut = 0
        for prop in _PROPOSITION.split(ligne):
            pos = ligne.find(prop, debut)
            avant, debut = ligne[:max(pos, 0)], max(pos, 0) + len(prop)
            vals = list(VALEUR.finditer(prop))
            if not vals:
                continue
            noms = _designes(prop)
            tous = noms | {m.group(1) for m in vals}
            hors = VALEUR.sub(" ", JETON.sub(" ", prop))
            for m in vals:
                motif = None
                if noms:
                    if m.group(1) not in noms:
                        motif = "formation non désignée dans la phrase"
                    elif len(tous) > 1:
                        motif = "plusieurs formations désignées dans la phrase"
                else:
                    dessus = _designation_au_dessus(lignes, k, avant)
                    if dessus != {m.group(1)} or len({x.group(1) for x in vals}) > 1:
                        motif = ("formation non désignée dans la phrase ni au-dessus" if m.group(1) not in dessus
                                 else "plusieurs formations désignées au-dessus")
                        # Nommée en clair (éclaireur du 28/10 : les 15 refus restants après la règle de bloc étaient
                        # des paires justes, « à Bréquigny [[psup:17725#...]] », « **Efrei (privé)** » puis « Son
                        # entrée principale [[psup:30824#...]] ») : acceptée si le texte local nomme la formation du
                        # jeton et aucune autre formation rendue, mots partagés exclus.
                        if motif and par_id is not None and m.group(1) in par_id and \
                                _sabotage() != "nom_en_clair_ignore":
                            siens = noms_en_clair(par_id[m.group(1)])
                            tete = _intertitre(lignes, k)

                            def lecture(texte_local: str) -> tuple[set, set]:
                                t = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", norme(
                                    VALEUR.sub(" ", JETON.sub(" ", texte_local))).replace("-", " "))) + " "
                                return _nomme(siens, t), {x for i in (ids_rendus or []) if i != m.group(1)
                                                         and i in par_id for x in _nomme(noms_en_clair(par_id[i])
                                                                                         - siens, t)}
                            # La proposition d'abord (« ; [[...]] au lycée Basch ; ») ; ce qui la précède sur sa ligne
                            # seulement si elle ne nomme rien.
                            a_soi, a_autres = lecture(prop)
                            if not a_soi and not a_autres:
                                a_soi, a_autres = lecture(f"{avant} {prop}")
                            t_soi, t_autres = lecture(tete)
                            if (a_soi or t_soi) and not a_autres and not (t_autres and not a_soi):
                                motif = None
                if motif is None and valeurs is not None:
                    v, _, _ = resoudre(m.group(1), analyser(m.group(2))[0], valeurs)
                    ecrites = set(_ANNEE_ECRITE.findall(hors))
                    if v and _annee(v["cle"]) and ecrites and _annee(v["cle"]) not in ecrites:
                        motif = f"année écrite {', '.join(sorted(ecrites))}, valeur de {_annee(v['cle'])}"
                if motif:
                    out.append({"jeton": m.group(0), "phrase": prop.strip(), "motif": motif})
    return out


def controler(texte: str, valeurs: list[dict], eleve, ids_rendus, par_id: dict) -> dict:
    valides, invalides = jetons(texte, valeurs, ids_rendus)
    return {"chiffres_libres": libres(texte, valeurs, eleve), "jetons_invalides": invalides,
            "lieux_concurrents": lieux_concurrents(texte, ids_rendus, par_id),
            "valeurs_hors_phrase": valeurs_hors_phrase(texte, valeurs, ids_rendus, par_id), "jetons": len(valides)}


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
    """Prédicat des phrases à retirer après la réécriture : jeton invalide ou à lieu concurrent, chiffre libre."""
    fautifs = [x["jeton"] for k in ("jetons_invalides", "lieux_concurrents", "valeurs_hors_phrase")
               for x in v.get(k) or []]
    libres_restants = bool(v.get("chiffres_libres"))

    def predicat(ph: str) -> bool:
        return any(j in ph for j in fautifs) or (libres_restants and bool(libres(ph, valeurs, eleve)))
    return predicat


# ── Valeurs calculées à la lecture d'une fiche ────────────────────────────────────────────────

def derives(valeurs: list[dict], par_id: dict) -> tuple[list[dict], list[str]]:
    """Valeurs calculées par le code (table fermée) et leurs lignes de texte, par fiche lue."""
    if _sabotage() == "derives_absents":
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
