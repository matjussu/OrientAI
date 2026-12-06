"""M1 pour les BTS (ordre 2026-12-06-1105) : mesures de la source InserJeunes et de la base servie, lecture seule, aucun
appel réseau, aucun code du moteur modifié. Les phrases essayées ici sont un PROTOTYPE de conception (section 12 de
CONCEPTION.md), pas le code du moteur.

Lancer depuis la racine du dépôt :
    python docs/verite/m1-phrases/bts_mesures.py > docs/verite/m1-phrases/bts_mesures.json
Chemins (défauts de la machine de Claudette, 06/12) : variables BTS_BASE, BTS_CSV_LYCEE, BTS_CSV_CFA. Les deux CSV sont
contrôlés contre le verrou `data/reference/sources_officielles.json` (sha256) : un autre fichier arrête le script.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, ".")
from src.api import fiches  # noqa: E402  (la fonction même de la route GET /v2/fiches)

REF = Path.home() / "projets/clairiere"
BASE = Path(os.environ.get("BTS_BASE", REF / "ref/train-verite-2026-12-01/base/base_etape_c.sqlite"))
CSV = {"inserjeunes_bts": Path(os.environ.get("BTS_CSV_LYCEE", REF / "moteur/data/raw/inserjeunes_lycee_pro_bts.csv")),
       "inserjeunes_cfa_bts": Path(os.environ.get("BTS_CSV_CFA",
                                                  REF / "ref/insertion-2026-10-12/raw/inserjeunes_cfa_bts.csv"))}
ANNEE = "cumul 2023-2024"            # INSERJEUNES_ANNEE de src/collect/insertion.py, la seule lue par la base
EFFECTIFS = ("effectif", "nb_", "nombre")   # tout nom de colonne qui porterait un effectif


def f(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


# ── 1. Source : verrou, colonnes, dénominateurs ──

def source() -> dict:
    verrou = json.loads(Path("data/reference/sources_officielles.json").read_text(encoding="utf-8"))
    out = {}
    for nom, chemin in CSV.items():
        sha = hashlib.sha256(chemin.read_bytes()).hexdigest()
        if sha != verrou[nom]["sha256"]:
            raise SystemExit(f"{nom} : {chemin} n'est pas le fichier du verrou ({sha[:12]})")
        lignes = list(csv.DictReader(chemin.open(encoding="utf-8-sig"), delimiter=";"))
        cols = list(lignes[0])
        n = ok_p = ok_e = temoin_e_sur_tous = ok_somme = 0
        ecart_p = ecart_e = 0.0
        for r in lignes:
            tp, te6 = f(r["taux_poursuite_etudes"]), f(r["taux_emploi_6_mois"])
            pp, pe6, pa = (f(r[c]) for c in ("part_en_poursuite_d_etudes", "part_en_emploi_6_mois_apres_la_sortie",
                                              "part_des_autres_situations"))
            if None in (tp, te6, pp, pe6):
                continue
            n += 1
            ok_p += abs(tp - pp) <= 1
            ecart_p = max(ecart_p, abs(tp - pp))
            d = abs(pe6 - te6 * (100 - tp) / 100)
            ok_e += d <= 1.5
            ecart_e = max(ecart_e, d)
            # Témoin : l'hypothèse rivale « taux d'emploi rapporté à tous » (part = taux) ; vraie seulement si personne
            # ne poursuit. Elle doit tomber sur presque toutes les lignes, sinon le test ne discrimine pas.
            temoin_e_sur_tous += abs(pe6 - te6) <= 1.5
            ok_somme += pa is not None and abs(pp + pe6 + pa - 100) <= 1
        recent = [r for r in lignes if r["annee"] == ANNEE]
        te12 = [r for r in recent if f(r["taux_emploi_12_mois"]) is not None]
        tp_ = [r for r in recent if f(r["taux_poursuite_etudes"]) is not None]
        out[nom] = {
            "fichier": str(chemin).replace(str(Path.home()), "~"), "sha256": sha[:12], "lignes": len(lignes),
            "colonnes": cols,
            "colonnes_d_effectif": [c for c in cols if any(c.startswith(e) or e in c for e in EFFECTIFS)],
            "annees": dict(collections.Counter(r["annee"] for r in lignes)),
            "denominateur": {"lignes_avec_les_4_valeurs": n,
                             "poursuite_egale_part_de_tous_a_1_point": ok_p, "ecart_max_points": ecart_p,
                             "emploi_sur_sortants_a_1_5_point": ok_e, "ecart_max_points_emploi": round(ecart_e, 2),
                             "temoin_emploi_sur_tous_a_1_5_point": temoin_e_sur_tous,
                             "trois_parts_font_100_a_1_point": ok_somme},
            ANNEE: {"lignes": len(recent), "avec_taux_emploi_12m": len(te12), "avec_poursuite": len(tp_),
                    "emploi_sans_poursuite": sum(1 for r in te12 if f(r["taux_poursuite_etudes"]) is None),
                    "poursuite_sans_emploi": sum(1 for r in tp_ if f(r["taux_emploi_12_mois"]) is None),
                    "emploi_18_ou_24_mois": sum(1 for r in recent if f(r["taux_emploi_18_mois"]) is not None
                                               or f(r["taux_emploi_24_mois"]) is not None),
                    "duree_formation": dict(collections.Counter(r["duree_formation"] for r in recent))},
        }
    return out


# ── 2. Prototype des phrases (conception, section 12 ; pas le code du moteur) ──

def k_sur_10(tp: float, complement: bool = False) -> str:
    """La poursuite « sur 10 » (choix 2 du 03/12), depuis un pourcentage publié à l'unité (la source ne donne pas
    d'effectif, donc jamais « p sur N ») ; formes des extrêmes mesurés (section 12.3). `complement` : « ... leurs études »."""
    k = int(tp / 10 + 0.5)
    if tp == 0:
        return "aucun ne poursuit ses études"
    if k == 0:
        return "moins de 1 sur 10 poursuit" + (" ses études" if complement else "")
    if tp == 100:
        return "tous poursuivent" + (" leurs études" if complement else "")
    if k == 10:
        return "plus de 9 sur 10 poursuivent" + (" leurs études" if complement else "")
    return f"{k} sur 10 {'poursuit' if k == 1 else 'poursuivent'}" + (
        (" ses études" if k == 1 else " leurs études") if complement else "")


def cas_bts(lg: dict) -> str:
    te, tp = lg.get("taux_emploi_12m"), lg.get("taux_poursuite_etudes")
    if te is not None and tp is not None:
        return "personne_ne_poursuit" if tp == 0 else "emploi_et_poursuite"
    if tp is not None:
        return "tous_poursuivent" if tp == 100 else "poursuite_seule"
    if te is not None:
        return "emploi_seul"                       # 0 ligne dans la source (cumul 2023-2024) et dans la base
    return "aucun_chiffre"


def phrase_bts(lg: dict) -> str | None:
    te, tp, k = lg.get("taux_emploi_12m"), lg.get("taux_poursuite_etudes"), cas_bts(lg)
    if k == "emploi_et_poursuite":
        return f"{int(te)} % de ceux qui arrêtent leurs études sont en emploi ; {k_sur_10(tp)}."
    if k == "personne_ne_poursuit":
        return f"{int(te)} % de ceux qui sortent de ce BTS sont en emploi ; aucun ne poursuit ses études."
    if k == "tous_poursuivent":
        return "Tous poursuivent leurs études : il n'y a donc pas de taux d'emploi."
    if k == "poursuite_seule":
        return f"Taux d'emploi non publié ; {k_sur_10(tp, complement=True)}."
    return None


PRECISION_EMPLOI = ("Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui redoublent. "
                    "La source ne publie pas les effectifs.")
PRECISION_SANS_EMPLOI = "Poursuivre compte aussi ceux qui redoublent. La source ne publie pas les effectifs."

# Ancien BTS mesuré à la place du nouveau (B17 et lot insertion), nommé en clair : table fermée des 4 relations de la base
# servie (rang 1 : 124 CIEL A, 56 CIEL B, 33 biologie médicale, 30 diététique et nutrition ; mesure du 06/12).
ANCIENS = {"prédécesseur du BTS CIEL option A": "BTS Systèmes numériques option A",
           "prédécesseur du BTS CIEL option B": "BTS Systèmes numériques option B",
           "prédécesseur du BTS biologie médicale": "BTS Analyses de biologie médicale",
           "prédécesseur du BTS diététique et nutrition": "BTS Diététique"}


def precision_bts(lg: dict) -> str | None:
    k = cas_bts(lg)
    if k in ("emploi_et_poursuite", "personne_ne_poursuit"):
        return PRECISION_EMPLOI
    if k == "poursuite_seule":
        return PRECISION_SANS_EMPLOI
    return None


NOMBRES = {2: "deux", 3: "trois", 4: "quatre"}


def perimetre_bts(lg: dict, n_lignes: int = 1) -> str:
    """Qui la ligne compte, dans la forme du choix 13 (« promotions 2023 et 2024 réunies ») : la source cumule toujours deux
    années d'inscrits en dernière année, diplômés ou non (métadonnées des deux jeux, lues le 06/12). Devant, ce qui la
    distingue de la fiche : apprentis du CFA, ancien BTS mesuré, option, ou ligne parmi plusieurs."""
    tete = []
    rel = json.loads(lg.get("perimetre_json") or "{}").get("predecesseur") or ""
    ancien = next((v for c, v in ANCIENS.items() if rel.startswith(c)), None)
    if ancien:
        tete.append(f"de l'ancien {ancien}, que ce BTS remplace")
    if n_lignes > 1:
        m = re.search(r"option\s*:?\s*([a-e])\b", _ascii(lg.get("diplome")))
        tete.append(f"de l'option {m.group(1).upper()}" if m else
                    f"d'une des {NOMBRES.get(n_lignes, n_lignes)} lignes que la source publie ici pour ce BTS")
    if lg.get("regime") == "apprentissage":
        tete.append("des apprentis de ce CFA")
    tete.append("des promotions 2023 et 2024 réunies" if not tete else "promotions 2023 et 2024 réunies")
    return "Chiffres " + ", ".join(tete) + ", diplômés ou non."


# ── 3. Base servie ──

def base() -> dict:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ").fetchall())
    cols = [r[1] for r in con.execute("PRAGMA table_info(insertion_lue)")]
    par_id: dict[str, list[dict]] = collections.defaultdict(list)
    for r in con.execute("SELECT * FROM insertion_lue WHERE dispositif = 'InserJeunes' ORDER BY id, rang"):
        par_id[r[0]].append(dict(zip(cols, r)))
    fiche = {i: con.execute("SELECT espace, type, intitule FROM formation WHERE id = ?", (i,)).fetchone()
             for i in par_id}
    bts = dict(con.execute("SELECT espace, count(*) FROM formation WHERE type = 'bts' GROUP BY espace").fetchall())

    cas = collections.Counter()
    cas_source = collections.Counter()
    k10 = collections.Counter()
    extremes = collections.Counter()
    route = collections.Counter()
    plusieurs = collections.Counter()
    divergences = collections.Counter()
    exemples_div: dict[str, str] = {}
    pred = collections.Counter()
    sans_phrase = []
    formes = collections.Counter()
    for i, lignes in par_id.items():
        r1 = lignes[0]
        k = cas_bts(r1)
        cas[k] += 1
        cas_source[(k, r1["source_id"])] += 1
        tp, te = r1["taux_poursuite_etudes"], r1["taux_emploi_12m"]
        if tp is not None:
            k10[k_sur_10(tp)] += 1
            extremes["poursuite_0"] += tp == 0
            extremes["poursuite_1_a_4"] += 0 < tp < 5
            extremes["poursuite_95_a_99"] += 95 <= tp < 100
            extremes["poursuite_100"] += tp == 100
        if te is not None:
            extremes["emploi_100"] += te == 100
            extremes["emploi_0"] += te == 0
            extremes["emploi_sous_30"] += te < 30
        # Ce que la route rend aujourd'hui (rang 1 seul, chiffres non nuls)
        esp = fiche[i]
        ins = fiches._insertion(con, i, esp[0], regles) if esp else None
        route["tuiles" if ins else "rien (« Pas encore de chiffres »)"] += 1
        if phrase_bts(r1) is not None:
            per = perimetre_bts(r1, len(lignes))
            formes[("apprentissage " if r1["regime"] == "apprentissage" else "voie scolaire ")
                   + ("ancien BTS" if "ancien" in per else "option" if "option" in per
                      else "une des lignes" if "lignes que la source" in per else "simple")] += 1
        if phrase_bts(r1) is None and k != "aucun_chiffre":
            sans_phrase.append(i)
        if json.loads(r1["perimetre_json"] or "{}").get("predecesseur"):
            pred[r1["source_id"]] += 1
        if len(lignes) > 1:
            meme_libelle = len({lg["diplome"] for lg in lignes}) == 1
            plusieurs["meme_libelle (B496, deux codes)" if meme_libelle else "libelles_differents (options)"] += 1
            nb = lambda lg: sum(lg[c] is not None for c in ("taux_emploi_12m", "taux_poursuite_etudes"))  # noqa: E731
            if any(nb(lg) > nb(r1) for lg in lignes[1:]):
                d = ("rang 1 sans chiffre, une autre ligne en a" if nb(r1) == 0 else
                     "rang 1 sans taux d'emploi, une autre ligne en a un")
                divergences[d] += 1
                exemples_div.setdefault(d, i)
            elif any((lg["taux_emploi_12m"], lg["taux_poursuite_etudes"]) != (te, tp) for lg in lignes[1:]):
                divergences["autant de chiffres, valeurs différentes"] += 1
                exemples_div.setdefault("autant de chiffres, valeurs différentes", i)
            else:
                divergences["lignes aux mêmes valeurs"] += 1
    return {
        "base": f"{BASE.name} (sha256 {sha})",
        "fiches_bts": bts,
        "fiches_avec_ligne_inserjeunes": len(par_id),
        "fiches_bts_sans_ligne": sum(bts.values()) - len(par_id),
        "cas_rang_1": dict(cas),
        "cas_rang_1_par_source": {f"{a} / {b}": n for (a, b), n in sorted(cas_source.items())},
        "poursuite_sur_10": dict(sorted(k10.items(), key=lambda x: -x[1])),
        "extremes": dict(extremes),
        "route_aujourd_hui": dict(route),
        "rang_1_predecesseur": dict(pred),
        "fiches_a_plusieurs_lignes": dict(plusieurs),
        "plusieurs_lignes_ce_qui_differe": dict(divergences),
        "exemples_divergence": exemples_div,
        "lignes_sans_phrase_hors_aucun_chiffre": sans_phrase,
        "perimetre_de_la_ligne_de_la_fiche": dict(formes),
    }


# ── 3 bis. Option de la fiche contre option de la ligne (clé de rapprochement sans option, src/collect/insertion.py) ──

def _ascii(s: str) -> str:
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower())


_VIDES = {"option", "de", "des", "du", "la", "le", "les", "et", "en", "a", "b", "c", "d", "e", "apprentissage",
          "apprentis", "ce", "cfa", "d'", "l'", "-", ":"}


def _option(texte: str) -> tuple[str | None, set[str]] | None:
    """(lettre, mots propres) de l'option nommée, None si le texte n'en nomme pas. « option A Systèmes de production » du
    « BTS Maintenance des systèmes » -> ("a", {production}) : les mots du nom du diplôme sont retirés, sinon « systèmes »
    rapproche les options A et B (premier essai du 06/12, `psup_app:14436` manqué)."""
    t = re.sub(r"\(.*?\)", "", _ascii(texte))
    if "option" not in t:
        return None
    avant, apres = t.split("option", 1)
    m = re.match(r"\s*:?\s*([a-e])\b", apres)
    mots = lambda x: {w for w in re.findall(r"[a-z']+", x) if w not in _VIDES and len(w) > 2}  # noqa: E731
    return (m.group(1) if m else None), mots(apres) - mots(avant)


def _accord(fiche: tuple, ligne: tuple | None) -> bool | None:
    """Même option ? Par la lettre quand les deux la portent, sinon par un mot propre commun ; None si rien à comparer."""
    if ligne is None:
        return None
    if fiche[0] and ligne[0]:
        return fiche[0] == ligne[0]
    return bool(fiche[1] & ligne[1]) if fiche[1] and ligne[1] else None


def options() -> dict:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    c = collections.Counter()
    ex: dict[str, list[str]] = collections.defaultdict(list)
    for i, intitule in con.execute(
            "SELECT f.id, f.intitule FROM formation f WHERE EXISTS (SELECT 1 FROM insertion_lue i WHERE i.id = f.id "
            "AND i.dispositif = 'InserJeunes') ORDER BY f.id"):
        of = _option(intitule)
        if not of:
            continue
        lignes = [r[0] for r in con.execute(
            "SELECT diplome FROM insertion_lue WHERE id = ? AND dispositif = 'InserJeunes' ORDER BY rang", (i,))]
        acc = [_accord(of, _option(lg)) for lg in lignes]
        if all(a is None for a in acc):
            k = "aucune ligne comparable (ligne sans option, ou nom d'option sans mot commun)"
        elif acc[0]:
            k = "rang 1 de la même option"
        elif any(acc):
            k = "rang 1 d'une AUTRE option (la sienne plus bas)"
        elif any(a is False for a in acc) and not any(acc):
            k = "aucune ligne de son option"
        else:
            k = "rang 1 non comparable"
        c[k] += 1
        ex[k].append(i)
    return {"fiches_dont_l_intitule_nomme_une_option": dict(c),
            "ids": {k: v for k, v in ex.items() if k != "rang 1 de la même option"}}


# ── 4. Fiches réelles ──

# Ids tirés par requête le 06/12 (premier id par cas, ORDER BY id), pas tapés de mémoire : extrêmes et prédécesseurs.
REELS = ("psup_app:46220", "psup_app:14436", "psup_app:45202", "psup:20862", "psup:11981", "psup:29031", "psup:45511",
         "psup:10062", "psup:10028", "psup_app:10010", "psup:10033", "psup:10053", "psup:10270", "psup:10167")


def reels() -> dict:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    cols = [r[1] for r in con.execute("PRAGMA table_info(insertion_lue)")]
    out = {}
    for i in REELS:
        lignes = [dict(zip(cols, r)) for r in con.execute(
            "SELECT * FROM insertion_lue WHERE id = ? AND dispositif = 'InserJeunes' ORDER BY rang", (i,))]
        intitule = con.execute("SELECT intitule FROM formation WHERE id = ?", (i,)).fetchone()
        rendu = []
        for lg in lignes:
            ph = phrase_bts(lg)
            rendu.append({"rang": lg["rang"], "diplome_source": lg["diplome"], "etablissement": lg["etablissement"],
                          "emploi_12m": lg["taux_emploi_12m"], "emploi_6m": lg["taux_emploi_6m"],
                          "poursuite": lg["taux_poursuite_etudes"], "cas": cas_bts(lg), "phrase": ph,
                          "precision": precision_bts(lg) if ph else None,
                          "perimetre": perimetre_bts(lg, len(lignes)) if ph else None,
                          "part_de_tous_en_emploi_estimee": (round(lg["taux_emploi_12m"] *
                                                                   (100 - lg["taux_poursuite_etudes"]) / 100)
                                                             if lg["taux_emploi_12m"] is not None
                                                             and lg["taux_poursuite_etudes"] is not None else None)})
        out[i] = {"intitule": intitule[0] if intitule else None, "lignes": rendu}
    return out


if __name__ == "__main__":
    print(json.dumps({"date": "2026-12-06", "source": source(), "base": base(), "options": options(), "reels": reels()},
                     ensure_ascii=False, indent=1))
