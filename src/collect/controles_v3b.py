"""V3b couche 1 : contrôles T-V3B de la BASE (CONCEPTION-couche-1.md, section 8 ; PLAN-construction-couche1.md, section 2).

Écrits AVANT la construction (arbitrage de Jarvis du 18/11) : ce module n'est branché nulle part. La construction (C2)
l'appellera depuis `base_etape_c.controler` ; d'ici là, sur la base servie, les contrôles de présence sont ROUGES
(la donnée n'est pas là), et c'est le témoin qu'ils voient l'absence.

Contrat de données que C2 doit produire (table `valeur`, session « - ») sur chaque fiche de la couche 1, fiche
Parcoursup enrichie ou fiche neuve `univ:e…` :
- `ecole_cle` (texte « AF|UAI », clé de `data/reference/v3b_actions.json`) ; `ecole_porte` sur les fiches neuves ;
- `ecole_rncp`, `ecole_rncp_type`, `ecole_rncp_fin` (« JJ/MM/AAAA ») ; `ecole_valeur_diplome` (phrase D3 ou D4, puis la
  partie « Mot officiel et date, à ne donner que si l'élève le demande : ... ») ;
- `ecole_prix_total` (nombre), `ecole_prix` (nombre = moyenne par an arrondie D7, ou vide pour une fourchette ; texte) ;
- `ecole_places_2026` (texte JSON : liste de {n, page, colonne, libelle, nombre} tirés de `v3b_places_2026.csv`) ;
- `ecole_delivre_par` (texte, seulement pour un verdict `autre_ecole` de `v3b_tiers.csv`) ;
- `ecole_devenir_12m` (texte JSON : part_emploi_sal_fr, part_poursuite, part_autre, diplomes, promo, uai, diplome, et
  `mention` = MENTION_TOUS_CAMPUS dès que l'UAI de la ligne InserSup n'est pas celui du lieu : décision B523 de Matteo,
  15724, option A).

Leviers : `LEVIERS` nomme, pour chaque contrôle, le sabotage `ORIENTIA_SABOTAGE_C` que C2 devra câbler DANS la
construction (règle 9 : on casse la propriété par un levier explicite et le contrôle doit rougir). Tant que C2 n'existe
pas, les témoins positifs sont des bases fautives construites par les tests (`tests/test_controles_v3b.py`).
Une preuve sur zéro élément échoue : sans aucune fiche de la couche 1, `controler` rend une faute.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import unicodedata
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
REF = RACINE / "data/reference"
TYPES_RECONNUS = {"Diplôme visé", "Diplôme visé grade de licence", "Diplôme visé grade de master",
                  "Diplôme conférant le grade de Licence", "Diplôme conférant le grade de Master"}
MARQUE_DEMANDE = "à ne donner que si l'élève le demande"
MOTS_INTERDITS = re.compile(r"reconnue?s? par l['’]\s*[ée]tat|[ée]coles? reconnues?", re.I)
RATTACHE = {"rattache_nomme", "rattache_probable"}
NEUVE_PERMISE = {"aucune_fiche", "entree_en_cours_d_etudes"}
DERNIERE_PROMO_NON_SALARIES = "2022"
MENTION_TOUS_CAMPUS = "chiffres de l'école, tous campus confondus"

LEVIERS = {
    "T-V3B-RECO": "reco_sans_rncp",
    "T-V3B-ECHEANCE": "echeance_affichee",
    "T-V3B-RATTACHE": "rattache_par_lieu",
    "T-V3B-DOUBLON": "doublon_neuve",
    "T-V3B-MOTS": "mot_reconnue",
    "T-V3B-PRIX": "prix_incoherent_garde",
    "T-V3B-PLACES": "places_autre_ecole",
    # B528 (Jarvis, 18/11) : une porte qui nomme un campus ne va qu'à la fiche de ce campus (Strate Sèvres / Lyon, ISC
    # Paris / Orléans) ; un campus sans fiche chez nous (Marrakech, Yaoundé, Douala) n'est rattaché à rien.
    "T-V3B-CAMPUS": "places_autre_campus",
    # Relecture indépendante du 18/11 (P-02 et sœurs) : un total (« 1072, toutes voies confondues », ou nombre principal
    # égal à la somme des admissions par année) et ses parties ne sont jamais des portes distinctes.
    "T-V3B-TOTAL": "total_et_parties",
    # Décision de Jarvis (18/11, RUBIKA) : une ligne dont le document se contredit n'affiche aucun de ses nombres.
    "T-V3B-INCOHERENT": "incoherent_affiche",
    # Revue des 20 fiches (Jarvis, 18/11) : des places sans campus données à plusieurs lieux de l'école se disent
    # « pour toute l'école, le document ne précise pas le campus ».
    "T-V3B-PORTEE": "places_portee_tue",
    # Retour de Matteo (15742) : chaque fiche dit après quoi on y entre et pour combien d'années.
    "T-V3B-ENTREE": "entree_absente",
    # Décision 14 de Matteo (option B, 18/11) : fiches des concours communs, depuis l'annexe 1 et la table seules.
    "T-V3B-CONCOURS": "concours_compte_large",
    # Relecture d'affichage du 18/11 (E-03) : l'année d'une admission sur titres est celle du programme.
    "T-V3B-ANNEE": "programme_debut_porte",
    # D (relecture d'affichage du 18/11) : le nom du lieu Onisep dans les noms de recherche.
    "T-V3B-ALIAS": "alias_sans_lieu",
    "T-V3B-TIERS": "tiers_par_siren",
    "T-V3B-EMPLOI": "taux_brut_seul",
    "T-V3B-BLOC": "bloc_melange",          # et bloc_sans_grade, bloc_master_porte (sorties d'outils, sorties_v3b.py)
    "T-V3B-CANONIQUE": "construction_a_blanc",
    # Garde de construction (demande de Jarvis, 18/11) : une source du lot dont la licence n'est pas exposée par le
    # moteur (LICENCES_EXPOSEES) serait filtrée sans bruit à l'affichage ; la construction échoue (ecoles_v3b).
    "T-V3B-LICENCE": "source_non_exposee",
}


def arrondi_d7(x: float) -> int:
    pas = 1000 if x >= 10_000 else 100
    return int(x / pas + 0.5) * pas


# Fichiers de data/reference/ que lit la couche 1 (tables gelées en C1) : leurs sha256 vont au manifeste de la base.
FICHIERS = ("v3b_actions.json", "v3b_rattachements.csv", "v3b_places_2026.csv", "v3b_places_ecoles.csv", "v3b_tiers.csv",
            "v3b_insersup.json", "v3b_insersup_n3.csv", "v3b_domaines_neuves.csv", "v3b_annexe1.txt")


def entrees(ref: Path = REF) -> list[Path]:
    return [ref / n for n in FICHIERS]


def tables(ref: Path = REF) -> dict:
    """Les tables relues et gelées (C1), indexées pour les contrôles."""
    def csv_(nom):
        with open(ref / nom, encoding="utf-8") as f:
            return list(csv.DictReader(f, delimiter=";"))
    actions = {x["cle"]: x for x in json.loads((ref / "v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    rat = {r["cle"]: r for r in csv_("v3b_rattachements.csv")}
    places = defaultdict(list)
    for r in csv_("v3b_places_2026.csv"):
        places[int(r["n"])].append(r)
    return {"actions": actions, "rattachements": rat, "tiers": {r["cle"]: r for r in csv_("v3b_tiers.csv")},
            "places": places, "places_ecoles": {int(r["n"]): r for r in csv_("v3b_places_ecoles.csv")},
            "insersup": json.loads((ref / "v3b_insersup.json").read_text(encoding="utf-8"))["couples"],
            "insersup_n3": {r["cle"]: r for r in csv_("v3b_insersup_n3.csv")},
            "domaines_neuves": {r["cle"]: r for r in csv_("v3b_domaines_neuves.csv")}}


def couple_insersup(t: dict, cle: str) -> tuple[str, str, str] | None:
    """(UAI du lieu, UAI InserSup, code) relus pour une clé : table des 198 ou table des 144 entrées en cours
    d'études ; None sans ligne relue."""
    r = t["rattachements"].get(cle) or t["insersup_n3"].get(cle)
    if not r or not r["insersup_uai"]:
        return None
    return r["uai"], r["insersup_uai"], r["insersup_diplome"]


def couple_soeur(t: dict, cle: str) -> tuple[str, str, str, str] | None:
    """B647 (ordre 2026-11-30-2035) : (UAI du lieu, UAI InserSup, code, clé de la sœur) pour une clé SANS ligne relue,
    quand ses sœurs (autres clés du même RNCP) portent une seule et même ligne InserSup publiée, et qu'aucune des deux
    n'a son diplôme délivré par une autre école (D6). Plusieurs lignes chez les sœurs (ESRA Rennes : Paris et Nice) :
    None, rien à choisir. Relevé du 30/11 sur la base 9956b97769a3 : 9 fiches sans devenir avec une sœur qui en a un ;
    6 servies par cette règle, 3 écartées (ESRA Rennes, UTC et Sports Management School par D6)."""
    a = t["actions"].get(cle)
    autre = lambda k: (t["tiers"].get(k) or {}).get("verdict") == "autre_ecole"     # noqa: E731
    if a is None or couple_insersup(t, cle) is not None or autre(cle):
        return None
    lignes: dict[tuple[str, str], list[str]] = {}
    for k, b in t["actions"].items():
        c = couple_insersup(t, k) if k != cle and b["rncp"] == a["rncp"] and not autre(k) else None
        if c and t["insersup"].get(f"{c[1]}|{c[2]}", {}).get("statut") == "publie":
            lignes.setdefault((c[1], c[2]), []).append(k)
    if len(lignes) != 1:
        return None
    (couple, soeurs), = lignes.items()
    return a["uai"], couple[0], couple[1], sorted(soeurs)[0]


def fiches(con: sqlite3.Connection) -> dict[str, dict]:
    """{id : {champ : (valeur_num, valeur_texte)}} des fiches qui portent un champ `ecole_*`."""
    out: dict[str, dict] = defaultdict(dict)
    for id_, champ, num, txt in con.execute(
            "SELECT id, champ, valeur_num, valeur_texte FROM valeur WHERE champ LIKE 'ecole\\_%' ESCAPE '\\'"):
        out[id_][champ] = (num, txt)
    return dict(out)


def _txt(f: dict, champ: str) -> str | None:
    return f.get(champ, (None, None))[1]


def _num(f: dict, champ: str):
    return f.get(champ, (None, None))[0]


def t_reco(con, t, fs, cles: set | None = None) -> list[str]:
    """Toute valeur de diplôme vient d'un code RNCP de l'export daté (via la clé), de type visé ou grade, avec sa date
    de fin ; et la donnée est LÀ : chaque fiche rattachée et chaque fiche neuve attendue porte son code."""
    out = []
    for id_, f in fs.items():
        cle, code = _txt(f, "ecole_cle"), _txt(f, "ecole_rncp")
        a = t["actions"].get(cle or "")
        if not code or a is None or code != a["rncp"]:
            out.append(f"{id_} : code RNCP {code!r} absent ou différent de celui de la clé {cle!r}")
        elif _txt(f, "ecole_rncp_type") not in TYPES_RECONNUS or not _txt(f, "ecole_rncp_fin"):
            out.append(f"{id_} : type RNCP ni visé ni grade, ou date de fin absente")
    portees = {i for i, f in fs.items() if _txt(f, "ecole_rncp")}
    for cle, r in t["rattachements"].items():
        if cles is not None and cle not in cles:
            continue
        if r["statut"] in RATTACHE:
            for fid in r["fiches"].split():
                if fid not in portees:
                    out.append(f"donnée absente : {fid} (rattachée à {cle}) ne porte pas de code RNCP")
    neuves = {_txt(f, "ecole_cle") for i, f in fs.items() if i.startswith("univ:e")}
    for cle, a in t["actions"].items():
        if cles is not None and cle not in cles:
            continue
        if a["rattachement"] in NEUVE_PERMISE and cle not in neuves:
            out.append(f"donnée absente : aucune fiche neuve pour {cle} ({a['rattachement']})")
    return out


def _formes_date(fin: str) -> list[str]:
    j, m, a = fin.split("/")
    mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
            "novembre", "décembre"][int(m) - 1]
    return [fin, f"{int(j)} {mois} {a}", f"{int(j)}er {mois} {a}" if j == "01" else f"{int(j)} {mois} {a}", f"{a}-{m}-{j}"]


def t_echeance(con, t, fs) -> list[str]:
    """D2 : la date de fin est en base ; dans le texte, elle n'apparaît qu'après la marque « à ne donner que si l'élève
    le demande », jamais dans un autre champ ni avant la marque."""
    out = []
    for id_, f in fs.items():
        fin = _txt(f, "ecole_rncp_fin")
        if not fin:
            out.append(f"{id_} : date de fin absente")
            continue
        formes = _formes_date(fin)
        for champ, (_, txt) in f.items():
            if not txt or champ in ("ecole_rncp_fin",):
                continue
            avant = txt.split(MARQUE_DEMANDE)[0] if champ == "ecole_valeur_diplome" else txt
            if any(x in avant for x in formes):
                out.append(f"{id_} : date de fin dite hors de la partie « si l'élève le demande » ({champ})")
        if MARQUE_DEMANDE not in (_txt(f, "ecole_valeur_diplome") or ""):
            out.append(f"{id_} : valeur du diplôme sans la partie « si l'élève le demande »")
    return out


def t_rattache(con, t, fs) -> list[str]:
    """Rattachement par la table relue seulement ; une fiche Parcoursup, un diplôme."""
    out = []
    for id_, f in fs.items():
        if id_.startswith("univ:"):
            continue
        cle = _txt(f, "ecole_cle")
        r = t["rattachements"].get(cle or "")
        if r is None or r["statut"] not in RATTACHE or id_ not in r["fiches"].split():
            out.append(f"{id_} : enrichie par {cle!r}, que la table relue ne rattache pas à cette fiche")
    deux = defaultdict(set)
    for id_, cle, in con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_cle'"):
        deux[id_].add(cle)
    out += [f"{i} : deux diplômes {sorted(v)}" for i, v in deux.items() if len(v) > 1]
    return out


def t_doublon(con, t, fs) -> list[str]:
    """Aucune fiche neuve pour une ligne hors base, même action ou non départagée ; aucune au même lieu, même diplôme et
    même porte qu'une fiche enrichie."""
    out, enrichies = [], set()
    for id_, f in fs.items():
        if not id_.startswith("univ:"):
            a = t["actions"].get(_txt(f, "ecole_cle") or "")
            if a:
                enrichies.add((a["uai"], a["rncp"], a["porte"]))
    for id_, f in fs.items():
        if not id_.startswith("univ:"):
            continue
        a = t["actions"].get(_txt(f, "ecole_cle") or "")
        if a is None or a["rattachement"] not in NEUVE_PERMISE:
            out.append(f"{id_} : fiche neuve pour une ligne « {a and a['rattachement']} »")
        elif (a["uai"], a["rncp"], _txt(f, "ecole_porte") or a["porte"]) in enrichies:
            out.append(f"{id_} : double une fiche enrichie (même lieu, diplôme, porte)")
    return out


def t_mots(con, t, fs) -> list[str]:
    return [f"{i} : mot interdit dans {c}" for i, f in fs.items() for c, (_, txt) in f.items()
            if txt and MOTS_INTERDITS.search(txt)]


_PAR_ANNEES = re.compile(r"(\d[\d ]*) euros(?: par an)? en (?:1re|1ère|1ere)( et (?:2e|2ème))?( et (?:3e|3ème))? ann")
_PAR_AN = re.compile(r"(\d[\d ]*) euros par an")


def couverture(p: dict, duree: int | None) -> tuple[int, int] | None:
    """(k, montant annuel) quand le total publié ne couvre que k années d'un cursus de `duree` ans ; sinon None.
    Relecture d'affichage du 18/11 (E-02, C2 de Jarvis) : IFM, « 28 400 euros (14 200 euros par an) » sur 3 ans, était
    rendu « environ 9 500 euros par an ». Deux formes lues dans les textes de prix de l'Onisep (relevé du 18/11 sur les
    291 prix « total ») : un « X euros par an » unique dont le total est un nombre entier de fois (2 sur 3 : IFM, GEM x2) ;
    « X euros (par an) en 1re et 2e années » dont la somme fait le total (EM Normandie, Excelia x3, ICN 2 sur 4). Mesure :
    8 actions. Un détail qui couvre toute la durée, ou un « /an » d'une autre forme, ne déclenche rien."""
    t, total = p.get("texte_source") or "", p.get("total")
    if p.get("statut") != "total" or not total or not duree:
        return None
    m = _PAR_ANNEES.search(t)
    if m:
        x, n = int(m.group(1).replace(" ", "")), 1 + bool(m.group(2)) + bool(m.group(3))
        return (n, x) if abs(x * n - total) <= 0.01 * total and n < duree else None
    m = _PAR_AN.search(t)
    if m:
        x = int(m.group(1).replace(" ", ""))
        k = total / x if x else 0
        if abs(k - round(k)) < 0.05 and 1 <= round(k) < duree:
            return round(k), x
    return None


def phrase_couverture(p: dict, duree: int, k: int, x: int) -> str:
    """Contre-relecture du 19/11 (S-06, F-16, F-17) : le .replace(",", " ") s'appliquait à la phrase entière et mangeait
    sa ponctuation (« (selon l'Onisep  tarif 2026) ; le total publié  17 800 euros  ne couvre… »). Les milliers se
    séparent sur les nombres seuls. Levier `ORIENTIA_SABOTAGE_C=virgules_mangees` : la phrase d'avant."""
    if os.environ.get("ORIENTIA_SABOTAGE_C") == "virgules_mangees":
        return (f"{x:,} euros par an (selon l'Onisep, tarif {p['annee_tarif']}) ; le total publié, {p['total']:,} "
                f"euros, ne couvre que {k} années sur les {duree} du cursus").replace(",", " ")
    n = lambda v: f"{int(v):,}".replace(",", " ")      # noqa: E731
    return (f"{n(x)} euros par an (selon l'Onisep, tarif {p['annee_tarif']}) ; le total publié, {n(p['total'])} euros, "
            f"ne couvre que {k} années sur les {duree} du cursus")


def t_prix(con, t, fs) -> list[str]:
    """Moyenne = total de la source / durée, arrondie D7 ; fourchette sans moyenne ; prix écarté ou non publié : rien."""
    out = []
    for id_, f in fs.items():
        a = t["actions"].get(_txt(f, "ecole_cle") or "")
        if a is None:
            continue
        p, num, tot = a["prix"], _num(f, "ecole_prix"), _num(f, "ecole_prix_total")
        cv = couverture(p, a.get("duree_ans"))
        if cv:
            # C2 : le montant annuel publié, et le total dit pour k années sur N (jamais divisé par la durée).
            k, x = cv
            if num != x or tot is not None or \
                    f"ne couvre que {k} années sur les {a['duree_ans']}" not in (_txt(f, "ecole_prix") or ""):
                out.append(f"{id_} : total pour {k} années sur {a['duree_ans']}, rendu {num} ({_txt(f, 'ecole_prix')!r})")
        elif p["statut"] == "total" and p["duree"] == 1:
            # A4 (19/11) : un an, le prix publié tel quel, ni total à part ni moyenne.
            if num != p["total"] or tot is not None or "pour 1 an" not in (_txt(f, "ecole_prix") or ""):
                out.append(f"{id_} : prix d'un an {p['total']} rendu {tot}/{num} ({_txt(f, 'ecole_prix')!r})")
        elif p["statut"] == "total":
            if tot != p["total"] or num != arrondi_d7(p["total"] / p["duree"]):
                out.append(f"{id_} : prix {tot}/{num} au lieu de {p['total']}/{arrondi_d7(p['total'] / p['duree'])}")
        elif p["statut"] == "premiere_annee":
            # Prix de la seule 1re année : jamais de total ni de moyenne (revue des 20 fiches, 18/11).
            if tot is not None or num != p["premiere_annee"] or "1re année" not in (_txt(f, "ecole_prix") or ""):
                out.append(f"{id_} : prix de la 1re année {p['premiere_annee']} rendu {tot}/{num}")
        elif num is not None or tot is not None:
            out.append(f"{id_} : prix chiffré alors que la source donne « {p['statut']} »")
    return out


def t_places(con, t, fs) -> list[str]:
    """Chaque nombre cite sa ligne du PDF, la ligne porte le diplôme de la fiche, l'école de la ligne est celle du lieu
    de la fiche (D5 : jamais prêtée à un lieu partenaire), le nombre est celui de la table relue."""
    out = []
    for id_, f in fs.items():
        txt = _txt(f, "ecole_places_2026")
        if not txt:
            continue
        a = t["actions"].get(_txt(f, "ecole_cle") or "")
        for e in json.loads(txt):
            lignes, ec = t["places"].get(int(e.get("n", -1)), []), t["places_ecoles"].get(int(e.get("n", -1)))
            if e.get("incoherent") and lignes and lignes[0].get("incoherent"):
                continue
            if not lignes or ec is None or lignes[0]["statut"] != "lie" or lignes[0]["rncp"] != _txt(f, "ecole_rncp"):
                out.append(f"{id_} : ligne de places {e.get('n')} absente ou d'un autre diplôme")
                continue
            if a is None or not re.search(ec["motif_lieu"], a["lieu"]) or (
                    ec["motif_commune"] and not re.match(ec["motif_commune"], a["commune"])):
                out.append(f"{id_} : places de « {ec['ecole_programme'][:40]} » prêtées au lieu {a and a['lieu']!r}")
            if not any(str(x["nombre"]) == ("" if e.get("nombre") is None else str(e.get("nombre")))
                       and x["porte_colonne"] == e.get("colonne")
                       and x["page"] == str(e.get("page")) for x in lignes):
                out.append(f"{id_} : nombre {e.get('nombre')} ({e.get('colonne')}) absent de la ligne {e.get('n')}")
    return out


def meme_campus(campus: str, commune: str) -> bool:
    """Le campus nommé par une porte de places est-il la commune du lieu ? (« Clermont-Ferrand » / « Clermont-Ferrand »,
    « Paris » / « Paris » ; accents et casse ignorés.)"""
    def plat(x):
        return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower().strip()
    return plat(commune).startswith(plat(campus))


def t_campus(con, t, fs) -> list[str]:
    """B528 : chaque porte qui nomme un campus est sur une fiche dont le lieu est ce campus."""
    out = []
    for id_, f in fs.items():
        txt = _txt(f, "ecole_places_2026")
        a = t["actions"].get(_txt(f, "ecole_cle") or "")
        for e in json.loads(txt) if txt else []:
            for x in t["places"].get(int(e.get("n", -1)), []):
                if (x.get("campus") and x["porte_colonne"] == e.get("colonne") and x["porte_libelle"] == e.get("libelle")
                        and (a is None or not meme_campus(x["campus"], a["commune"]))):
                    out.append(f"{id_} : places du campus {x['campus']} (ligne {e.get('n')}) sur le lieu "
                               f"{a and a['commune']!r}")
    return out


def t_total(con, t, fs) -> list[str]:
    """Toute porte que la table relue marque « total » ou « partie » porte ce rôle sur la fiche."""
    out = []
    for id_, f in fs.items():
        txt = _txt(f, "ecole_places_2026")
        for e in json.loads(txt) if txt else []:
            for x in t["places"].get(int(e.get("n", -1)), []):
                if (x.get("role") and x["porte_colonne"] == e.get("colonne") and x["porte_libelle"] == e.get("libelle")
                        and str(x["nombre"]) == str(e.get("nombre")) and e.get("role") != x["role"]):
                    out.append(f"{id_} : {e.get('nombre')} ({e.get('libelle') or e.get('colonne')}, ligne {e.get('n')}) "
                               f"est un {x['role']} de la ligne, présenté comme une porte distincte")
    return out


def t_incoherent(con, t, fs) -> list[str]:
    """Aucun nombre d'une ligne de places marquée incohérente sur une fiche."""
    out = []
    for id_, f in fs.items():
        txt = _txt(f, "ecole_places_2026")
        for e in json.loads(txt) if txt else []:
            lignes = t["places"].get(int(e.get("n", -1)), [])
            if lignes and lignes[0].get("incoherent") and not e.get("incoherent"):
                out.append(f"{id_} : nombre {e.get('nombre')} de la ligne {e.get('n')}, que le document contredit")
    return out


def t_portee(con, t, fs) -> list[str]:
    """Une porte sans campus, sur une ligne de places que reçoivent plusieurs communes, porte `toute_ecole`."""
    from src.collect import ecoles_v3b as E
    e_ = E.EcolesV3b([], [], [], t)
    out = []
    for id_, f in fs.items():
        txt = _txt(f, "ecole_places_2026")
        for e in json.loads(txt) if txt else []:
            n = int(e.get("n", -1))
            ec = t["places_ecoles"].get(n)
            if ec is None or e.get("incoherent") or e.get("campus"):
                continue
            camp = {x["porte_libelle"] for x in t["places"].get(n, []) if x.get("campus")}
            if e.get("libelle") in camp:
                continue
            if len(e_.communes_de_ligne(n, ec)) > 1 and not e.get("toute_ecole"):
                out.append(f"{id_} : places de la ligne {n} données à plusieurs lieux, sans « toute l'école »")
    return out


def t_entree(con, t, fs) -> list[str]:
    """Chaque fiche de la couche 1 porte `ecole_entree`, avec la durée et le niveau de sortie de son action."""
    out = []
    for id_, f in fs.items():
        a = t["actions"].get(_txt(f, "ecole_cle") or "")
        if a is None:
            continue
        txt = _txt(f, "ecole_entree") or ""
        if f"pour {a['duree_ans']} an" not in txt or f"bac+{a['sortie_bac_plus']}" not in txt:
            out.append(f"{id_} : entrée et durée absentes ou fausses ({txt[:60]!r})")
    return out


def t_annee(con, t, fs) -> list[str]:
    """Relecture d'affichage du 18/11 (E-03) : une admission sur titres dont le libellé du document écrit « Bac+N » tombe
    sur début du programme + année - 1. Une preuve sur zéro libellé échoue (la donnée ne porterait plus le début)."""
    out, vus = [], 0
    for id_, f in fs.items():
        for x in json.loads(_txt(f, "ecole_places_2026") or "[]"):
            m = re.search(r"(?i)bac\s*\+\s*(\d)", x.get("libelle") or "")
            col = x.get("colonne") or ""
            if not (m and re.fullmatch(r"ast_\de_annee|ast_1re_annee", col)):
                continue
            vus += 1
            d = x.get("debut_programme")
            if d is None or d + int(col[4]) - 1 != int(m.group(1)):
                out.append(f"{id_} : « {x['libelle']} » en {col}, début du programme {d}")
    if fs and not vus:
        out.append("aucune admission sur titres « Bac+N » lue : le début du programme n'est plus vérifié")
    return out


def t_alias(con, t, fs) -> list[str]:
    """D (relecture d'affichage du 18/11) : chaque fiche de la couche 1 porte le nom de son lieu Onisep parmi ses noms de
    recherche. Lu dans `identifiant` ; une base sans cette table (bases témoins) n'est pas jugée ici."""
    try:
        alias = {(i, v) for i, v in con.execute(
            "SELECT noeud_id, valeur FROM identifiant WHERE systeme = 'alias_nom_ecole'")}
    except sqlite3.OperationalError:
        return []
    out = []
    for id_, f in fs.items():
        a = t["actions"].get(_txt(f, "ecole_cle") or "")
        if a is not None and (id_, a["lieu"]) not in alias:
            out.append(f"{id_} : nom du lieu « {a['lieu']} » absent des noms de recherche")
    return out


def t_concours(con, t, fs, cles: set | None = None) -> list[str]:
    """Chaque banque de l'annexe 1 a son nœud `concours:<clé>` (sur une vraie construction, `cles` None), et son contenu
    est celui que la règle de rattachement donne sur la table relue : écoles, places, portes non comptées."""
    from src.collect import concours_v3b as K
    table = [x for lignes in t["places"].values() for x in lignes]
    attendu = {f["id"]: f for f in K.construire(table, sabotage="")}
    try:
        lus = {i: json.loads(a) for i, a in con.execute("SELECT noeud_id, attributs_json FROM noeud WHERE noeud_id LIKE 'concours:%'")}
    except sqlite3.OperationalError:
        lus = {}
    out = []
    for i, f in attendu.items():
        x = lus.get(i)
        if x is None:
            if cles is None:
                out.append(f"{i} : fiche de concours absente")
            continue
        if (x.get("places"), [e["n"] for e in x.get("ecoles", [])]) != (f["places"], [e["n"] for e in f["ecoles"]]):
            out.append(f"{i} : {x.get('places')} places sur {len(x.get('ecoles', []))} lignes, attendu {f['places']} sur "
                       f"{len(f['ecoles'])} (règle de rattachement)")
        if sorted(e["n"] for e in x.get("non_comptees", [])) != sorted(e["n"] for e in f["non_comptees"]):
            out.append(f"{i} : portes non comptées différentes de la règle")
    return out


def t_tiers(con, t, fs) -> list[str]:
    """« Délivré par » seulement depuis la table relue, verdict `autre_ecole`."""
    out = []
    for id_, f in fs.items():
        cle, dit = _txt(f, "ecole_cle"), _txt(f, "ecole_delivre_par")
        v = t["tiers"].get(cle or "")
        if dit and (v is None or v["verdict"] != "autre_ecole" or v["delivre_par"] not in dit):
            out.append(f"{id_} : « délivré par » sans verdict relu autre_ecole")
        if not dit and v is not None and v["verdict"] == "autre_ecole" and not id_.startswith("psup"):
            out.append(f"{id_} : diplôme d'une autre école ({v['delivre_par']}) sans la phrase")
    return out


def t_emploi(con, t, fs) -> list[str]:
    """Trois parts qui font 100, jamais le taux brut seul ; aucun taux non salarié après la dernière base des
    non-salariés ; couple InserSup de la table relue ; B523 (option A) : l'UAI InserSup différent de celui du lieu
    exige la mention « tous campus confondus » ; jamais l'emploi d'une autre école sur un lieu partenaire (D6)."""
    out = []
    for id_, f in fs.items():
        txt = _txt(f, "ecole_devenir_12m")
        if not txt:
            continue
        d = json.loads(txt)
        cle = _txt(f, "ecole_cle")
        c, v = couple_insersup(t, cle or ""), t["tiers"].get(cle or "")
        if c is None and d.get("provenance"):
            # B647 : la ligne relue d'une sœur du même RNCP ; la provenance écrite doit être celle que la règle redonne.
            s = couple_soeur(t, cle or "")
            if s is None or d["provenance"] != {"rncp": t["actions"][cle]["rncp"], "cle": s[3]}:
                out.append(f"{id_} : provenance d'une sœur que couple_soeur ne redonne pas (B647)")
            c = s[:3] if s else None
        parts = [d.get("part_emploi_sal_fr"), d.get("part_poursuite"), d.get("part_autre")]
        if None in parts or abs(sum(parts) - 100) > 0.5:
            out.append(f"{id_} : les trois parts ne font pas 100 ({parts})")
        if "taux_brut_sortants" in d:
            out.append(f"{id_} : taux brut exposé")
        if d.get("taux_non_salarie") is not None and max(d.get("promo") or ["9999"]) > DERNIERE_PROMO_NON_SALARIES:
            out.append(f"{id_} : taux non salarié pour une promotion sans base des non-salariés")
        if c is None or (d.get("uai"), d.get("diplome")) != (c[1], c[2]):
            out.append(f"{id_} : couple InserSup hors des tables relues")
        elif d.get("uai") != c[0] and d.get("mention") != MENTION_TOUS_CAMPUS:
            out.append(f"{id_} : chiffres d'un autre UAI que le lieu sans « {MENTION_TOUS_CAMPUS} » (B523)")
        if v is not None and v["verdict"] == "autre_ecole":
            out.append(f"{id_} : emploi d'une autre école affiché sur un lieu partenaire (D6)")
    return out


# Leviers des contrôles GLOBAUX de la base sur les fiches de la couche 1 (refus du 18/11, arbitrage de Jarvis) : appliqués
# en SQL à la base écrite, avant ses contrôles (`base_etape_c.controles_globaux`) ; le contrôle nommé doit rougir.
SABOTAGES_CONTROLE = {
    "v3b_ecole_en_trop": "T-ECO-PERIMETRE : une fiche d'école en éco-gestion hors de v3b_eco_perimetre.csv",
    "v3b_ecole_absente": "T-ECO-PERIMETRE : une fiche d'école de v3b_eco_perimetre.csv absente de la base",
    "v3b_ecole_sans_cle": "T-UNIV-CLE : une fiche d'école sans sa clé cle_ecole_v3b",
    "v3b_ecole_sans_rangement": "T-PRINCIPAL : une fiche d'école sans rangement principal",
}
TEMOINS_CONTROLE = {"v3b_ecole_en_trop": "T-ECO-PERIMETRE", "v3b_ecole_absente": "T-ECO-PERIMETRE",
                    "v3b_ecole_sans_cle": "T-UNIV-CLE", "v3b_ecole_sans_rangement": "T-PRINCIPAL"}


def saboter(con: sqlite3.Connection, nom: str) -> None:
    un = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    fid = un("SELECT id FROM formation WHERE id LIKE 'univ:e%' AND domaine = 'eco_gestion' ORDER BY id")
    if nom == "v3b_ecole_en_trop":
        cols = [r[1] for r in con.execute("PRAGMA table_info(formation)")]
        sel = ", ".join("'univ:eSABOTAGE0'" if c == "id" else c for c in cols)
        con.execute(f"INSERT INTO formation ({', '.join(cols)}) SELECT {sel} FROM formation WHERE id = ?", (fid,))
    elif nom == "v3b_ecole_absente":
        con.execute("PRAGMA foreign_keys = OFF")
        con.execute("DELETE FROM formation WHERE id = ?", (fid,))
    elif nom == "v3b_ecole_sans_cle":
        con.execute("DELETE FROM identifiant WHERE noeud_id = ? AND systeme = 'cle_ecole_v3b'", (fid,))
    elif nom == "v3b_ecole_sans_rangement":
        con.execute("DELETE FROM lien WHERE de = ? AND nature = 'rangee_dans' AND role = 'principal'", (fid,))
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")


def canonique(avant: sqlite3.Connection, apres: sqlite3.Connection, sauf: tuple[str, ...] = ("meta",)) -> list[str]:
    """Témoin canonique : la base construite, privée des lignes de la couche 1 (fiches `univ:e…`, champs `ecole_*`,
    sources et champs déclarés par `ecoles_v3b`), est celle d'avant, table par table. Empreinte calculée au fil de la
    lecture (1,18 million de valeurs dans la base servie : rien n'est chargé en mémoire). À jouer sur une construction
    à blanc (levier `construction_a_blanc`) et sur la construction réelle. `meta` est hors comparaison par défaut, comme
    dans `base_etape_c.empreinte_canonique` : elle porte le levier, les comptes et le bilan de la construction elle-même,
    qui diffèrent par nature entre la construction à blanc et la réelle."""
    import hashlib
    from src.collect import ecoles_v3b as E
    sources = tuple(s["source_id"] for s in E.SOURCES)
    champs = tuple(c["champ"] for c in E.CHAMPS)
    out = []
    for (nom,) in avant.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
        if nom in sauf:
            continue
        cols = [c[1] for c in avant.execute(f"PRAGMA table_info({nom})")]
        conds = []
        if "id" in cols:
            conds.append("id NOT LIKE 'univ:e%'")
        if nom == "noeud":
            conds.append("noeud_id NOT LIKE 'univ:e%' AND noeud_id NOT LIKE 'concours:%'")
        if nom == "lien":
            conds.append("de NOT LIKE 'univ:e%'")       # rangement des fiches neuves (graphe_domaines.Rangement)
        if nom == "identifiant":
            conds.append("systeme NOT IN ('alias_recherche_ecole', 'alias_nom_ecole', 'alias_metier_ecole', "
                         "'alias_recherche_concours', 'cle_ecole_v3b')")
        if nom == "valeur" or nom == "champ":
            conds.append(f"champ NOT IN ({','.join('?' * len(champs))})")
        if nom == "source":
            conds.append(f"source_id NOT IN ({','.join('?' * len(sources))})")
        args = champs if nom in ("valeur", "champ") else sources if nom == "source" else ()
        q = f"SELECT * FROM {nom}" + (" WHERE " + " AND ".join(conds) if conds else "") + \
            f" ORDER BY {', '.join(str(i + 1) for i in range(len(cols)))}"
        empreintes, comptes = [], []
        for con in (avant, apres):
            h, n = hashlib.sha256(), 0
            try:
                for row in con.execute(q, args):
                    h.update(repr(row).encode())
                    n += 1
            except sqlite3.OperationalError as e:
                out.append(f"{nom} : {e}")
                break
            empreintes.append(h.hexdigest())
            comptes.append(n)
        if len(empreintes) == 2 and empreintes[0] != empreintes[1]:
            out.append(f"{nom} : {comptes[0]} lignes avant, {comptes[1]} après hors couche 1, contenus différents")
    return out


CONTROLES = {"T-V3B-RECO": t_reco, "T-V3B-ECHEANCE": t_echeance, "T-V3B-RATTACHE": t_rattache,
             "T-V3B-DOUBLON": t_doublon, "T-V3B-MOTS": t_mots, "T-V3B-PRIX": t_prix, "T-V3B-PLACES": t_places,
             "T-V3B-TIERS": t_tiers, "T-V3B-EMPLOI": t_emploi, "T-V3B-CAMPUS": t_campus,
             "T-V3B-TOTAL": t_total, "T-V3B-INCOHERENT": t_incoherent,
             "T-V3B-PORTEE": t_portee, "T-V3B-ENTREE": t_entree, "T-V3B-CONCOURS": t_concours,
             "T-V3B-ANNEE": t_annee, "T-V3B-ALIAS": t_alias}


def controler(con: sqlite3.Connection, t: dict | None = None, cles: set | None = None) -> dict[str, list]:
    """{contrôle : fautes} ; vide = vert. Sans aucune fiche de la couche 1, faute (une preuve sur zéro élément échoue).
    `cles` restreint le contrôle de présence à un sous-ensemble des lignes (bases témoins des tests) ; sur une vraie
    construction, il reste à None : toutes les lignes."""
    t = t or tables()
    fs = fiches(con)
    out = {}
    if not fs:
        out["T-V3B-PRESENCE"] = ["aucune fiche de la couche 1 dans la base (donnée absente)"]
    for nom, f in CONTROLES.items():
        fautes = f(con, t, fs, cles) if nom in ("T-V3B-RECO", "T-V3B-CONCOURS") else f(con, t, fs)
        if fautes:
            out[nom] = fautes
    return out
