"""M1 (ordre 2026-12-03-1124) : les phrases d'insertion et d'apprentissage que l'élève lit, fabriquées une seule fois.

Textes validés par Matteo le 03/12 (16427, 16456, 16458), conception `docs/verite/m1-phrases/CONCEPTION.md` (sections 0,
2 et 3), écarts arbitrés par Jarvis le 03/12 (règle d'article, « p sur N » aux extrêmes, accords, mention de master au
libellé Onisep). Une ligne InserSup donne trois chaînes, dans cet ordre :
1. la phrase : les deux chiffres ensemble (taux d'emploi sur ceux qui ont arrêté leurs études, poursuite sur 10) ;
2. la précision : les effectifs qui les donnent ;
3. le périmètre : quand la ligne ne parle pas de cette seule formation (mention entière, plusieurs sites, deux
   promotions réunies).

Les mêmes chaînes vont à Claire (`lire_fiche`, `src/v2/outils.py`) et au site (`GET /v2/fiches`, champ
`insertion.phrases`, `src/api/fiches.py`) : aucune des deux surfaces ne les recompose. Garde :
`tests/test_insertion_m1.py` (égalité à l'octet, levier `fiches_phrase_recomposee`).

Leviers : `insertion_m1_avant` et `apprentissage_m1_absent` (`ORIENTIA_SABOTAGE_V2`, `lire_fiche` revient à la ligne
d'avant), `fiches_phrase_recomposee` (`ORIENTIA_SABOTAGE_PROD`, la route des fiches recompose sa phrase au lieu de
reprendre celle-ci).
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

# Seuil de publication d'InserSup : écrit dans la source (motif `exception_12`, « Moins de 20 sortants donc cumul de 2
# promotions » ; CSV brut, 6 540 lignes sans taux, `docs/verite/m1-phrases/sous_seuil_et_promotions.json`, 03/12) et
# vérifié sur la base servie 06178b961537 : 0 ligne avec taux sous 20 sortis, 0 ligne sans taux à 20 ou plus.
SEUIL_PUBLICATION = 20
# Libellés Onisep des mentions de master (267 sur 291 noms InserSup, 5 914 masters sur 6 506, rapprochement exact et
# unique ; `docs/verite/m1-phrases/libelles_mentions.json`, écrit par `ecrire_mentions_master.py`, 03/12). Les 24 autres
# gardent le nom de la source, en majuscules : aucune mise en minuscules par règle (Jarvis, 03/12).
MENTIONS = json.loads((Path(__file__).with_name("mentions_master.json")).read_text(encoding="utf-8"))
# Licences (bloc national, Jarvis 03/12, même règle, `norme_libelle` des deux côtés) : 41 noms sur 41 des noeuds
# nationaux, 0 ambigu ; masters nationaux : 179 sur 187, dans MENTIONS
# (`docs/verite/m1-phrases/libelles_mentions_national.json`). BUT : aucun libellé Onisep sans parcours, nom de la source.
MENTIONS_LICENCE = json.loads((Path(__file__).with_name("mentions_licence.json")).read_text(encoding="utf-8"))

# Apprentissage (C1, conception section 3). Phrase : règle de l'Onisep (« Parcoursup et apprentissage : conseils et
# démarches », lue le 03/12). Note : description du jeu `fr-esr-parcoursup-apprentissage` du ministère (métadonnées
# modifiées le 18/02/2026, lues le 03/12) ; « placé en Recherche de contrat » = « retenue sous réserve de contrat » est
# SUPPOSÉ (non écrit par les sources), la phrase n'en dépend pas.
APPRENTISSAGE_PHRASE = ("{n} en recherche d'entreprise : en apprentissage, on n'est admis qu'une fois le contrat "
                        "signé.")
APPRENTISSAGE_NOTE = ("{n} enregistrée{s} sur Parcoursup en {session} : le contrat signé doit y être saisi, et cette "
                      "saisie est parfois incomplète.")


def _n(x: float) -> int:
    """Arrondi à l'unité, moitié vers le haut (comme `Math.round` du site), sur un nombre positif."""
    return int(float(x) + 0.5)


def effectif(n: int) -> str:
    """Un effectif écrit, milliers séparés (« 2 411 », Jarvis 03/12). Espace ordinaire et non insécable : mesure du 03/12,
    `verificateur._EFFECTIF` lit « 2 411 diplômés » comme 2 411, mais « 2\u00a0411 » et « 2\u202f411 » comme 411."""
    return f"{n:,}".replace(",", " ")


# ── Périmètre ──

def _de(nom: str) -> str:
    """« de » + nom d'établissement, avec l'article qu'il demande (écart 2 arbitré par Jarvis le 03/12)."""
    premier = nom.split(" ", 1)[0]
    if premier == "Université":
        return "de l'université " + nom.split(" ", 1)[1] if " " in nom else "de l'université"
    if premier in ("Institut", "École", "Ecole", "Établissement", "Etablissement", "Observatoire", "Académie",
                   "Office", "Instituts"):
        return ("des " if premier.endswith("s") else "de l'") + nom
    if premier in ("Facultés", "Écoles", "Ecoles"):
        return "des " + nom
    if premier == "Le":                                     # « Le Mans Université » : du Mans Université
        return "du " + nom.split(" ", 1)[1]
    if premier == "Les":
        return "des " + nom.split(" ", 1)[1]
    if premier in ("Centre", "Conservatoire", "Muséum", "Museum", "Collège", "Groupe", "Pôle"):
        return "du " + nom
    if nom[:1].lower() in "aeiouyhéèêàâîôû":
        return "d'" + nom
    return "de " + nom


def _toute(nom: str) -> str:
    """« de toute l'université X » pour une université, sinon « de l'ensemble de X » (écart 2, Jarvis, 03/12)."""
    if nom.startswith("Université "):
        return "de toute l'université " + nom[len("Université "):]
    return "de l'ensemble " + _de(nom)


def mention(diplome: str, libelles: dict | None = None) -> str:
    """Le nom d'une mention : libellé Onisep (première lettre en capitale) si le rapprochement est exact, sinon celui de
    la source tel quel. Par défaut, les masters."""
    propre = (MENTIONS if libelles is None else libelles).get(diplome)
    return propre[:1].upper() + propre[1:] if propre else diplome


def promotions(promotion: str | None) -> list[str] | None:
    """Les deux années d'une ligne qui réunit deux promotions (« 2023,2024 »), sinon None."""
    if not promotion or "," not in str(promotion):
        return None
    return sorted(a.strip() for a in str(promotion).split(","))


def perimetre(lg: dict, type_formation: str | None, partagee: bool) -> str | None:
    morceaux = []
    if type_formation == "master":
        morceaux.append(f"du master {mention(lg['diplome'])} {_de(lg['etablissement'])}, toutes spécialités confondues")
    elif partagee:
        morceaux.append(f"{_toute(lg['etablissement'])}, tous sites confondus")
    deux = promotions(lg.get("promotion"))
    if deux:
        p = f"promotions {deux[0]} et {deux[1]} réunies"
        morceaux.append(p if morceaux else f"des {p}")
    if not morceaux:
        return None
    return "Chiffres " + ", ".join(morceaux) + "."


_PARTAGEES: dict[str, frozenset] = {}


def cle_ligne(lg: dict) -> tuple:
    return (lg.get("perimetre_json"), lg.get("promotion"), lg.get("source_id"))


def lignes_partagees(con: sqlite3.Connection) -> frozenset:
    """Clés des lignes InserSup de rang 1 portées par des formations d'établissements différents (même `perimetre_json`,
    même promotion, même source : conception, section 2, « Le périmètre, mesuré »). Une fois par fichier de base."""
    chemin = next((r[2] for r in con.execute("PRAGMA database_list") if r[1] == "main"), "") or str(id(con))
    if chemin not in _PARTAGEES:
        etabs: dict[tuple, set] = {}
        for pj, promo, sid, etab in con.execute(
                "SELECT i.perimetre_json, i.promotion, i.source_id, f.etablissement FROM insertion_lue i "
                "JOIN formation f ON f.id = i.id WHERE i.rang = 1 AND i.dispositif = 'InserSup'"):
            etabs.setdefault((pj, promo, sid), set()).add(etab)
        _PARTAGEES[chemin] = frozenset(k for k, v in etabs.items() if len(v) > 1)
    return _PARTAGEES[chemin]


# ── Phrase et précision ──

def cas(lg: dict) -> str | None:
    """Le cas de la conception (section 2) ; None pour une ligne qui n'en est pas une (InserJeunes, ligne de salaire
    seul, taux sans poursuivants : 0 ligne de ce dernier type dans la base servie, mesure de `tests/test_insertion_m1.py`)."""
    if lg.get("dispositif", "InserSup") != "InserSup":
        return None
    s, p, t = lg.get("effectif_sortants"), lg.get("effectif_poursuivants"), lg.get("taux_emploi_salarie_fr_12m")
    if s is None:
        return None
    if t is None:
        if s == 0:
            return "tous_poursuivent"
        return "sous_le_seuil" if s < SEUIL_PUBLICATION else "taux_absent"
    if p is None:
        return None
    return "personne_ne_poursuit" if p == 0 else "courant"


def _emploi(e: int) -> str:
    if e == 0:
        return "aucun n'a d'emploi salarié en France"
    return f"{effectif(e)} {'a' if e == 1 else 'ont'} un emploi salarié en France"


def _diplomes_suivis(n: int) -> str:
    return f"{effectif(n)} diplômé{'' if n == 1 else 's'} suivi{'' if n == 1 else 's'}"


def phrases(lg: dict, type_formation: str | None = None, partagee: bool = False) -> dict | None:
    """{cas, phrase, precision, perimetre, ecrits} d'une ligne InserSup ; None hors des cas. `ecrits` : les nombres que
    les phrases écrivent, à déclarer au vérificateur (cle -> valeur, unité)."""
    k = cas(lg)
    if k is None:
        return None
    s = _n(lg["effectif_sortants"])
    ecrits: dict[str, tuple[float, str]] = {}
    precision = None
    if k == "tous_poursuivent":
        phrase = "Tous les diplômés suivis poursuivent leurs études : il n'y a donc pas de taux d'emploi."
    elif k == "sous_le_seuil":
        phrase = (f"Taux d'emploi non publié : seul 1 diplômé a arrêté ses études." if s == 1 else
                  f"Taux d'emploi non publié : seuls {effectif(s)} diplômés ont arrêté leurs études.")
        ecrits["effectif_sortants"] = (s, "effectif")
    elif k == "taux_absent":
        # Aucune ligne de la base servie (mesure du test) : la phrase ne dit que le fait.
        phrase = "Taux d'emploi non publié."
    else:
        t, p = float(lg["taux_emploi_salarie_fr_12m"]), _n(lg["effectif_poursuivants"])
        suivis, e, tx = s + p, _n(float(lg["taux_emploi_salarie_fr_12m"]) * s / 100), _n(t)
        ecrits["taux_emploi_salarie_fr_12m"] = (float(tx), "pct")      # la valeur écrite, arrondie (écrit = déclaré)
        ecrits["diplomes_suivis"] = (suivis, "effectif")
        ecrits["en_emploi_salarie_fr"] = (e, "effectif")
        if k == "personne_ne_poursuit":
            phrase = f"{tx} % des diplômés sont en emploi ; aucun ne poursuit ses études."
            precision = (f"Un an après le diplôme, sur {_diplomes_suivis(suivis)} : tous ont arrêté leurs études, dont "
                         f"{_emploi(e)}.")
        else:
            dix = _n(10 * p / suivis)
            if p >= 10 and 1 <= dix <= 9:
                poursuite = f"{dix} sur 10"
                ecrits["poursuite_sur_10"] = (10.0 * dix, "pct")
                un = dix == 1
            else:                    # moins de 10 poursuivants, ou « 0 sur 10 » / « 10 sur 10 » (écart 3, Jarvis, 03/12)
                poursuite = f"{effectif(p)} sur {effectif(suivis)}"
                ecrits["effectif_poursuivants"] = (p, "effectif")
                un = p == 1
            phrase = (f"{tx} % de ceux qui arrêtent leurs études sont en emploi ; {poursuite} "
                      f"{'poursuit' if un else 'poursuivent'}.")
            precision = (f"Un an après le diplôme, sur {_diplomes_suivis(suivis)} : {effectif(s)} "
                         f"{'a arrêté ses' if s == 1 else 'ont arrêté leurs'} études, dont {_emploi(e)}.")
        ecrits["effectif_sortants"] = (s, "effectif")
    return {"cas": k, "phrase": phrase, "precision": precision,
            "perimetre": perimetre(lg, type_formation, partagee), "ecrits": ecrits}


def textes(ph: dict) -> list[str]:
    """Les chaînes que l'élève lit, dans l'ordre (phrase, précision, périmètre), sans les absentes."""
    return [x for x in (ph["phrase"], ph["precision"], ph["perimetre"]) if x]


def pour_ligne(con: sqlite3.Connection, lg: dict, type_formation: str | None) -> dict | None:
    """`phrases` avec le périmètre « plusieurs sites » lu dans la base (seul point d'entrée des deux surfaces)."""
    return phrases(lg, type_formation, cle_ligne(lg) in lignes_partagees(con))


# ── Apprentissage (C1) ──

def apprentissage(recherche: float | None, propositions: float | None, session: str | None) -> dict | None:
    """{phrase, note} d'une formation en apprentissage de Parcoursup, quand elle a des candidats en recherche de contrat ;
    la note seulement à 0 proposition (4 241 formations, `docs/verite/m1-phrases/cas_apprentissage.json`)."""
    if recherche is None or _n(recherche) <= 0:
        return None
    r = _n(recherche)
    phrase = APPRENTISSAGE_PHRASE.format(n=f"{effectif(r)} candidat{'' if r == 1 else 's'}")
    note = None
    if propositions is not None and _n(propositions) == 0 and session:
        note = APPRENTISSAGE_NOTE.format(n="0 proposition d'admission", s="", session=session)
    return {"phrase": phrase, "note": note}


def apprentissage_de(con: sqlite3.Connection, id_: str) -> dict | None:
    """`apprentissage` lu dans la base pour une formation : la session la plus récente qui porte des candidats en
    recherche de contrat, et les propositions de la même session (seul point d'entrée des deux surfaces)."""
    lu: dict[str, dict[str, float]] = {}
    for champ, session, num in con.execute(
            "SELECT champ, session, valeur_num FROM valeur_lue WHERE id = ? AND statut = 'disponible' AND champ IN "
            "('voeux_recherche_contrat', 'propositions_envoyees_bilan_final') AND valeur_num IS NOT NULL", (id_,)):
        lu.setdefault(champ, {})[session or ""] = num
    recherche = lu.get("voeux_recherche_contrat") or {}
    if not recherche:
        return None
    session = max(recherche)
    return apprentissage(recherche[session], (lu.get("propositions_envoyees_bilan_final") or {}).get(session),
                         session or None)


# ── Bloc national de la mention (Jarvis 03/12 : « partout », Matteo 16456) ──

NATIONAL = ("insertion_nationale_emploi_salarie_fr", "insertion_nationale_sortants", "insertion_nationale_poursuivants")
_TYPE_NOEUD = {"but": "BUT", "Licence générale": "licence", "Master LMD": "master"}


def perimetre_national(con: sqlite3.Connection, fid: str) -> str:
    """« Chiffres du BUT INFORMATIQUE, France entière (37 établissements). » Nom et nombre d'établissements lus dans le
    noeud national lié à la fiche (lien `insersup_national_mention` : 9 594 fiches sur 9 594, mesure du 03/12)."""
    r = con.execute("SELECT n.noeud_id, n.attributs_json FROM lien l JOIN noeud n ON n.noeud_id = l.vers "
                    "WHERE l.regle_id = 'insersup_national_mention' AND l.de = ?", (fid,)).fetchone()
    if r is None:
        return "Chiffres de la mention, France entière."
    _, _, type_noeud, nom = r[0].split(":", 3)
    t = _TYPE_NOEUD.get(type_noeud)
    quoi = {"BUT": f"du BUT {nom}", "licence": f"de la licence {mention(nom, MENTIONS_LICENCE)}",
            "master": f"du master {mention(nom)}"}.get(t, f"de la mention {nom}")
    n = json.loads(r[1] or "{}").get("etablissements")
    return f"Chiffres {quoi}, France entière" + (f" ({effectif(n)} établissements)." if n else ".")


def national(con: sqlite3.Connection, fid: str, valeurs: dict[str, tuple[float, str | None]]) -> dict | None:
    """`phrases` du chiffre national de la mention : `valeurs` = champ -> (valeur, millésime), les trois de `NATIONAL`
    disponibles (9 594 fiches sur 9 594, mesure du 03/12) ; None sinon. Même table, même précision ; le périmètre dit la
    France entière."""
    if any(valeurs.get(c) is None or valeurs[c][0] is None for c in NATIONAL):
        return None
    lg = {"dispositif": "InserSup", "promotion": valeurs[NATIONAL[0]][1],
          "taux_emploi_salarie_fr_12m": valeurs[NATIONAL[0]][0], "effectif_sortants": valeurs[NATIONAL[1]][0],
          "effectif_poursuivants": valeurs[NATIONAL[2]][0]}
    ph = phrases(lg)
    if ph is not None:
        ph["perimetre"] = perimetre_national(con, fid)
    return ph
