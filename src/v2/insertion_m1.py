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

BTS (lot 3, ordre 2026-12-10-1750) : `phrases_bts` fabrique les phrases des lignes InserJeunes, les mêmes pour la route
(`insertion.phrases` et `insertion.autres_phrases`) et `lire_fiche` ; garde `tests/test_insertion_m1_bts.py`, levier
`bts_toutes_options` (`ORIENTIA_SABOTAGE_V2`, B858 éteint).
"""
from __future__ import annotations

import json
import os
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


# ── BTS (InserJeunes), lot 3 (ordre 2026-12-10-1750) ──
# Textes validés par Matteo le 10/12 (16548, 16550 : poursuite en pourcentage, précision sans « La source ne publie pas les
# effectifs. »), choix B1 à B8 tranchés par Jarvis le 10/12 ; extrêmes et séries arbitrés par Jarvis le 10/12. Conception :
# `docs/verite/m1-phrases/CONCEPTION.md`, section 11. Dénominateurs vérifiés sur les deux fichiers de la source (11.2) :
# l'emploi est rapporté à ceux qui ont quitté toute formation, la poursuite à tous les inscrits de dernière année.

PRECISION_BTS_EMPLOI = "Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui redoublent."
PRECISION_BTS_SANS_EMPLOI = "Poursuivre compte aussi ceux qui redoublent."
# Ancien BTS mesuré à la place du nouveau (B17) : table fermée des 4 relations de la base servie 06178b961537 (rang 1 : 124
# CIEL A, 56 CIEL B, 33 biologie médicale, 30 diététique et nutrition ; `bts_mesures.py`, 06/12).
ANCIENS_BTS = {"prédécesseur du BTS CIEL option A": "BTS Systèmes numériques option A",
               "prédécesseur du BTS CIEL option B": "BTS Systèmes numériques option B",
               "prédécesseur du BTS biologie médicale": "BTS Analyses de biologie médicale",
               "prédécesseur du BTS diététique et nutrition": "BTS Diététique"}
_NOMBRES = {2: "deux", 3: "trois", 4: "quatre"}
_RANGS = {1: "Première", 2: "Deuxième", 3: "Troisième", 4: "Quatrième"}

# B860 (ordre 2026-12-10-2040) : les deux séries de même libellé d'un BTS, nommées. Textes validés par Matteo (16581,
# 16582), seuls sur la ligne de périmètre. La table vient de la mesure de #395 (`docs/verite/m1-phrases/series/`,
# `table_noms.py`) : 56 fiches ancien et nouveau programme, 4 BTS en un an et en deux ans. Une fiche hors table, ou dont
# une série n'y est pas, garde la numérotation. Ordre affiché : le nouveau programme, puis le BTS en deux ans, d'abord.
NOMS_SERIES = {"nouveau": "Nouveau programme de ce BTS, depuis 2024.",
               "ancien": "Ancien programme de ce BTS, jusqu'en 2023.",
               "deux_ans": "BTS préparé en deux ans.",
               "un_an": "BTS préparé en un an."}
_ORDRE_SERIES = {"nouveau": 0, "ancien": 1, "deux_ans": 0, "un_an": 1}
SERIES_NOMMEES = json.loads((Path(__file__).with_name("bts_series_noms.json")).read_text(encoding="utf-8"))["fiches"]


def _code_formation(lg: dict) -> str | None:
    p = json.loads(lg.get("perimetre_json") or "{}")
    return p.get("code_formation_mefstat11") or p.get("code_formation_apprentissage")


def _noms_du_groupe(lignes: list[dict]) -> list[str] | None:
    """Le nom de chaque ligne d'une série de même libellé, ou None si la fiche ou une de ses lignes est hors table."""
    if os.environ.get("ORIENTIA_SABOTAGE_V2") == "bts_series_numerotees":   # levier de B860
        return None
    table = SERIES_NOMMEES.get(lignes[0].get("id") or "") or {}
    noms = [table.get(_code_formation(lg) or "") for lg in lignes]
    return noms if all(noms) and len(set(noms)) == len(noms) else None


def cas_bts(lg: dict) -> str | None:
    """Le cas de la section 11.4 ; None sans chiffre, ou emploi sans poursuite (0 ligne dans la source et dans la base)."""
    if lg.get("dispositif") != "InserJeunes":
        return None
    te, tp = lg.get("taux_emploi_12m"), lg.get("taux_poursuite_etudes")
    if tp is None:
        return None
    if te is not None:
        return "personne_ne_poursuit" if _n(tp) == 0 else "emploi_et_poursuite"
    return "tous_poursuivent" if _n(tp) == 100 else "poursuite_seule"


def _ascii(s: str | None) -> str:
    import re
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower())


_VIDES = {"option", "de", "des", "du", "la", "le", "les", "et", "en", "a", "b", "c", "d", "e", "apprentissage",
          "apprentis", "ce", "cfa", "d'", "l'", "-", ":"}


def option(texte: str | None) -> tuple[str | None, frozenset] | None:
    """(lettre, mots propres) de l'option nommée, None si le texte n'en nomme pas. Les mots du nom du diplôme sont retirés :
    sinon « systèmes » rapproche les options A et B de « Maintenance des systèmes » (`psup_app:14436`, mesure du 06/12)."""
    import re
    t = re.sub(r"\(.*?\)", "", _ascii(texte))
    if "option" not in t:
        return None
    avant, apres = t.split("option", 1)
    m = re.match(r"\s*:?\s*([a-e])\b", apres)

    def mots(x: str) -> set:
        return {w for w in re.findall(r"[a-z']+", x) if w not in _VIDES and len(w) > 2}
    return (m.group(1) if m else None), frozenset(mots(apres) - mots(avant))


def meme_option(fiche: tuple, ligne: tuple | None) -> bool | None:
    """Même option ? Par la lettre quand les deux la portent, sinon par un mot propre commun ; None si rien à comparer."""
    if ligne is None:
        return None
    if fiche[0] and ligne[0]:
        return fiche[0] == ligne[0]
    return bool(fiche[1] & ligne[1]) if fiche[1] and ligne[1] else None


def _phrase_bts(lg: dict, k: str) -> tuple[str, dict]:
    te, tp = lg.get("taux_emploi_12m"), _n(lg["taux_poursuite_etudes"])
    ecrits: dict[str, tuple[float, str]] = {"taux_poursuite_etudes": (float(tp), "pct")}
    if te is not None:
        ecrits["taux_emploi_12m"] = (float(_n(te)), "pct")
    if k == "personne_ne_poursuit":
        return f"{_n(te)} % de ceux qui sortent de ce BTS sont en emploi ; aucun ne poursuit ses études.", ecrits
    if k == "tous_poursuivent":
        return "Tous poursuivent leurs études : il n'y a donc pas de taux d'emploi.", ecrits
    if k == "poursuite_seule":
        return f"Taux d'emploi non publié ; {tp} % poursuivent leurs études.", ecrits
    return f"{_n(te)} % de ceux qui arrêtent leurs études sont en emploi ; {tp} % poursuivent.", ecrits


def perimetre_bts(lg: dict, serie: tuple[int, int] | None = None, lettre: str | None = None) -> str:
    """La source réunit toujours deux années d'inscrits en dernière année, diplômés ou non (métadonnées des deux jeux, lues le
    06/12) : le périmètre est toujours écrit (B4). Devant : série parmi plusieurs de même libellé, ancien BTS, option, CFA."""
    tete = []
    rel = json.loads(lg.get("perimetre_json") or "{}").get("predecesseur") or ""
    ancien = next((v for c, v in ANCIENS_BTS.items() if rel.startswith(c)), None)
    if ancien:
        tete.append(f"de l'ancien {ancien}, que ce BTS remplace")
    if lettre:
        tete.append(f"de l'option {lettre.upper()}")
    if lg.get("regime") == "apprentissage":
        tete.append("des apprentis de ce CFA")
    if serie:
        i, n = serie
        debut = f"{_RANGS.get(i, f'{i}e')} des {_NOMBRES.get(n, n)} séries de chiffres publiées pour ce BTS"
        return ", ".join([debut, *tete, "promotions 2023 et 2024 réunies, diplômés ou non."])
    tete.append("des promotions 2023 et 2024 réunies" if not tete else "promotions 2023 et 2024 réunies")
    return "Chiffres " + ", ".join(tete) + ", diplômés ou non."


def phrases_bts(intitule: str | None, lignes: list[dict]) -> list[tuple[dict, dict]]:
    """Les lignes InserJeunes d'une fiche que lisent le site ET Claire (B859), dans l'ordre de leur rang, chacune avec ses
    phrases {cas, phrase, precision, perimetre, ecrits}. B858 : quand l'intitulé de la fiche nomme une option, les lignes
    d'une autre option sont retirées. Puis seules restent les lignes qui ont un chiffre. « De l'option X » seulement quand
    les options des lignes de la fiche diffèrent ; plusieurs lignes de même libellé (deux codes, B496) : numérotées."""
    lignes = sorted((lg for lg in lignes if lg.get("dispositif") == "InserJeunes"), key=lambda lg: lg.get("rang") or 0)
    of = option(intitule)
    if of and os.environ.get("ORIENTIA_SABOTAGE_V2") != "bts_toutes_options":   # levier de B858
        lignes = [lg for lg in lignes if meme_option(of, option(lg.get("diplome"))) is not False]
    lettres = {(option(lg.get("diplome")) or (None,))[0] for lg in lignes}
    options_differentes = len(lettres) > 1 and None not in lettres
    avec = [(lg, k) for lg in lignes if (k := cas_bts(lg)) is not None]
    par_libelle: dict[str, list[int]] = {}
    for j, (lg, _) in enumerate(avec):
        par_libelle.setdefault(lg.get("diplome") or "", []).append(j)
    nom_de: dict[int, str] = {}
    for groupe in par_libelle.values():
        noms = _noms_du_groupe([avec[j][0] for j in groupe]) if len(groupe) > 1 else None
        if noms:   # B860 : chaque série prend son nom, et les places du groupe sont reprises dans l'ordre des noms
            rangees = sorted(zip(noms, (avec[j] for j in groupe)), key=lambda x: _ORDRE_SERIES[x[0]])
            for j, (nom, paire) in zip(groupe, rangees):
                avec[j] = paire
                nom_de[j] = nom
    out = []
    for j, (lg, k) in enumerate(avec):
        groupe = par_libelle[lg.get("diplome") or ""]
        serie = (groupe.index(j) + 1, len(groupe)) if len(groupe) > 1 else None
        lettre = (option(lg.get("diplome")) or (None,))[0] if options_differentes else None
        phrase, ecrits = _phrase_bts(lg, k)
        precision = (PRECISION_BTS_EMPLOI if k in ("emploi_et_poursuite", "personne_ne_poursuit") else
                     PRECISION_BTS_SANS_EMPLOI if k == "poursuite_seule" else None)
        out.append((lg, {"cas": k, "phrase": phrase, "precision": precision,
                         "perimetre": NOMS_SERIES[nom_de[j]] if j in nom_de else perimetre_bts(lg, serie, lettre),
                         "ecrits": ecrits}))
    return out


def bts_de(con: sqlite3.Connection, id_: str) -> list[tuple[dict, dict]]:
    """`phrases_bts` lu dans la base pour une formation (seul point d'entrée des deux surfaces)."""
    r = con.execute("SELECT intitule FROM formation WHERE id = ?", (id_,)).fetchone()
    cur = con.execute("SELECT * FROM insertion_lue WHERE id = ? AND dispositif = 'InserJeunes' ORDER BY rang", (id_,))
    cols = [d[0] for d in cur.description]
    return phrases_bts(r[0] if r else None, [dict(zip(cols, x)) for x in cur.fetchall()])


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
