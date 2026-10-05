"""Métiers, phase mesure : ce que la base prod et nos caches portent déjà pour le fil des maths (ordre 2026-10-05-1230).

    ORIENTIA_DONNEES=~/projets/OrientIA .venv/bin/python docs/metiers/mesures/fil_maths.py

Lecture seule, 0 appel modèle, 0 réseau. La base est ouverte en `mode=ro`. `ORIENTIA_DONNEES` désigne le dépôt qui
porte `data/` (hors git) ; par défaut, ce dépôt-ci. Écrit `docs/metiers/mesures/fil_maths.json`, que
`docs/metiers/MESURE-fil-maths.md` cite clé par clé.

Mesures :
- M0 empreinte : sha256 de la base lue, comparé à la base servie (a49826ee3c9f, `/health` du 05/10) ; arrêt si écart ;
- M1 inventaire : formations rangées en maths (principal, secondaire) par type, couverture de chaque identifiant ;
- M2 Onisep Idéo-Actions : colonnes du brut, champs qui pointent vers une formation Idéo, un code RNCP, des métiers ;
- M3 fiches publiques MonMaster et Parcoursup en cache : rubrique débouchés, métiers ou RNCP, présence sur le fil ;
- M4 textes « Poursuite d'études » et « Débouchés professionnels » du fil : combien citent un métier, et sous quelle
  forme ; instrument = répertoire des métiers Onisep du dépôt, témoins positif et négatif dans le même passage ;
- M5 InserSup : indicateurs d'emploi des masters du périmètre du fil, dans la base et dans le brut ;
- M6 caches métiers du dépôt (hors base) : chaînes formation -> métier déjà possibles, sans téléchargement.
"""
from __future__ import annotations

import csv
import glob
import hashlib
import html
import json
import os
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
DONNEES = Path(os.environ.get("ORIENTIA_DONNEES", RACINE)).expanduser()
BASE = DONNEES / "data/processed/base_etape_c.sqlite"
BASE_SERVIE = "a49826ee3c9f"   # /health du 05/10/2026, bloc v2, base_sha_fichier
SORTIE = Path(__file__).with_suffix(".json")
SECTIONS = ("Poursuite d'études", "Débouchés professionnels")
csv.field_size_limit(1 << 30)


def con() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norme(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def texte(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def pct(n: int, d: int) -> float | None:
    return round(100 * n / d, 1) if d else None


def fil(c) -> dict[str, dict]:
    """Formations rangées en maths : id -> {type, roles, intitule, espace, source}."""
    out: dict[str, dict] = {}
    for i, role, t, intit, esp, src in c.execute(
            "SELECT r.id, r.role, f.type, f.intitule, f.espace, f.identifiant_source FROM rangement_lu r "
            "JOIN formation f ON f.id = r.id WHERE r.cle = 'maths'"):
        d = out.setdefault(i, {"type": t, "roles": set(), "intitule": intit, "espace": esp, "source": src})
        d["roles"].add(role)
    return out


def role(d: dict) -> str:
    return "principal" if "principal" in d["roles"] else "secondaire"


def perimetre_f1(c) -> list[str]:
    return json.loads(dict(c.execute("SELECT cle, valeur FROM meta").fetchall())["fil_maths"])["perimetre"]


# ---------------------------------------------------------------- M0

def m0() -> dict:
    s = sha(BASE)
    if s[:12] != BASE_SERVIE:
        raise SystemExit(f"base lue {s[:12]} != base servie {BASE_SERVIE} : on ne mesurerait pas la prod")
    return {"base": str(BASE.relative_to(DONNEES)), "sha256": s, "base_servie": BASE_SERVIE}


# ---------------------------------------------------------------- M1

def identifiants(c, ids) -> dict[str, set]:
    """Systèmes d'identifiant joignables pour chaque formation : sur son noeud, puis par `releve_de` (exact_code ou
    valide) vers un diplôme d'établissement ou un diplôme national, puis l'action Onisep portée par ses valeurs."""
    out: dict[str, set] = defaultdict(set)
    for n, s in c.execute("SELECT noeud_id, systeme FROM identifiant"):
        if n in ids:
            out[n].add(s)
    for de, t, s in c.execute(
            "SELECT l.de, v.type_noeud, i.systeme FROM lien l JOIN noeud v ON v.noeud_id = l.vers "
            "JOIN identifiant i ON i.noeud_id = l.vers WHERE l.nature = 'releve_de' "
            "AND l.statut IN ('exact_code', 'valide') AND v.type_noeud IN ('diplome_etablissement', 'diplome_national')"):
        if de in ids:
            out[de].add(f"{s} (via {t})")
    for i, in c.execute("SELECT DISTINCT id FROM valeur WHERE identifiant_source LIKE 'onisep_action=AF.%'"):
        if i in ids:
            out[i].add("onisep_action (via valeur de coût)")
    return out


def m1(c) -> dict:
    f = fil(c)
    ids = set(f)
    idt = identifiants(c, ids)
    systemes = sorted({s for v in idt.values() for s in v})
    groupes: dict[tuple, list] = defaultdict(list)
    for i, d in f.items():
        groupes[(d["type"], role(d))].append(i)
    par_type = {}
    for (t, r), xs in sorted(groupes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        par_type[f"{t} | {r}"] = {"formations": len(xs),
                                  "couverture": {s: {"n": sum(1 for i in xs if s in idt[i]),
                                                     "pct": pct(sum(1 for i in xs if s in idt[i]), len(xs))}
                                                 for s in systemes if any(s in idt[i] for i in xs)}}
    per = perimetre_f1(c)
    return {"formations": len(f), "par_role": dict(Counter(role(d) for d in f.values())),
            "les_deux_roles": sum(1 for d in f.values() if len(d["roles"]) > 1),
            "par_type_role": par_type, "systemes_vus": systemes,
            "perimetre_f1": {"total": len(per), "dans_le_rangement": sum(1 for i in per if i in ids),
                             "par_type": dict(Counter(f[i]["type"] for i in per if i in f))},
            "rome_ou_rncp_dans_la_base": c.execute(
                "SELECT count(*) FROM identifiant WHERE lower(systeme) LIKE '%rome%' OR lower(systeme) LIKE '%rncp%' "
                "OR lower(valeur) LIKE 'rncp%'").fetchone()[0]}


# ---------------------------------------------------------------- M2

def lire_ideo() -> tuple[list[str], list[dict]]:
    with (DONNEES / "data/raw/onisep/ideo_actions_es.csv").open(encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        return list(r.fieldnames or []), list(r)


def af_du_fil(c, ids) -> dict[str, tuple[str, str]]:
    """Formation -> (action Onisep, rattachement) lus dans les valeurs de coût de la base."""
    out = {}
    for i, src, rat in c.execute("SELECT id, identifiant_source, rattachement FROM valeur "
                                 "WHERE identifiant_source LIKE 'onisep_action=AF.%' ORDER BY id, champ"):
        if i in ids and i not in out:
            out[i] = (src.split("=", 1)[1], rat)
    return out


def m2(c) -> dict:
    cols, rows = lire_ideo()
    motif = re.compile(r"metier|rome|rncp|certif|debouch|referentiel", re.I)
    par_af = {r["Action de Formation (AF) identifiant Onisep"]: r for r in rows}
    ref = Counter()
    for r in rows:
        u = r["FOR URL référentiel"]
        ref["vide" if not u else "francecompetences_rncp" if "rncp" in u.lower() else
            "autre:" + re.sub(r"^https?://([^/]+).*$", r"\1", u)] += 1
    f = fil(c)
    af = af_du_fil(c, set(f))
    chaine = defaultdict(Counter)
    for i, d in f.items():
        k = f"{d['type']} | {role(d)}"
        chaine[k]["formations"] += 1
        if i in af:
            chaine[k]["action_onisep"] += 1
            chaine[k]["rattachement:" + str(af[i][1])] += 1
            r = par_af.get(af[i][0])
            if r is None:
                chaine[k]["action_absente_du_brut"] += 1
                continue
            chaine[k]["formation_ideo_FOR"] += 1
            if "rncp" in r["FOR URL référentiel"].lower():
                chaine[k]["code_rncp_par_FOR_URL_referentiel"] += 1
    return {"lignes": len(rows), "colonnes": cols,
            "colonnes_qui_parlent_de_metier_rncp_ou_referentiel": [x for x in cols if motif.search(norme(x))],
            "pointe_vers_formation_ideo": "FOR URL et ID Onisep (FOR.n)",
            "FOR_URL_referentiel": dict(ref.most_common(8)),
            "actions_FOR_distinctes": len({r["FOR URL et ID Onisep"] for r in rows}),
            "fil_par_type": {k: dict(v) for k, v in sorted(chaine.items(), key=lambda kv: -kv[1]["formations"])}}


# ---------------------------------------------------------------- M3 et M4

def page_psup(ident: str) -> str | None:
    p = DONNEES / f"data/raw/pages_publiques/psup/{ident}.html"
    return p.read_text(encoding="utf-8", errors="ignore") if p.exists() else None


def section(s: str, h: str) -> str | None:
    # Titre en <h3> ou en <h4> selon le gabarit (mesure du 02/10, docs/debouches/mesures/etat_base.py, M7).
    m = re.search(r"<h([34])[^>]*>\s*" + re.escape(h) + r"\s*</h\1>(.*?)</div>\s*</div>", s, re.S)
    return m.group(2) if m else None


def lien_onisep(s: str) -> tuple[str, str | None]:
    """Lien « lien-onisep » de la page Parcoursup : vers une formation Idéo (FOR.n), une recherche, ou un article."""
    m = re.search(r'id="lien-onisep"[^>]*href="([^"]*)"', s) or re.search(r'href="([^"]*)"[^>]*id="lien-onisep"', s)
    if not m:
        return "absent", None
    u = html.unescape(m.group(1))
    f = re.search(r"FOR\.\d+", u)
    if f:
        return "formation_ideo_FOR", f.group(0)
    return ("recherche" if "/recherche" in u else "article"), None


def cles(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield p + k
            yield from cles(v, p + k + ".")
    elif isinstance(o, list) and o:
        for x in o:
            yield from cles(x, p + "[].")


def m3(c) -> dict:
    f = fil(c)
    motif = re.compile(r"debouch|metier|rncp|insertion|emploi|rome|competence|onisep|carriere", re.I)
    # MonMaster : cache de l'API de liste (une réponse par établissement), et open data.
    ifc_fil = {d["source"]: i for i, d in f.items() if d["espace"] == "mm"}
    per_m = [i for i in perimetre_f1(c) if i.startswith("mm:")]
    vus, cles_mm, libres = set(), set(), []
    for p in sorted(glob.glob(str(DONNEES / "data/raw/pages_publiques/mm/*.json"))):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        cles_mm |= set(cles(d))
        for x in d.get("content") or []:
            if x.get("ifc") in ifc_fil:
                vus.add(ifc_fil[x["ifc"]])
                for k in ("commentaire", "motifsLibres"):
                    if x.get(k):
                        libres.append({"id": ifc_fil[x["ifc"]], "cle": k, "texte": texte(str(x[k]))[:300]})
    od = json.loads((DONNEES / "data/raw/monmaster_2025.json").read_text(encoding="utf-8"))
    cles_od = sorted({k for x in od for k in cles(x)})
    libres_metier = [x for x in libres if motif.search(norme(x["texte"]))]
    # Parcoursup : pages publiques en cache.
    psup = {i: d for i, d in f.items() if d["espace"] in ("psup", "psup_app")}
    par_type = defaultdict(Counter)
    exemples = []
    for i, d in sorted(psup.items()):
        k = f"{d['type']} | {role(d)}"
        par_type[k]["formations"] += 1
        s = page_psup(d["source"])
        if s is None:
            par_type[k]["page_absente"] += 1
            continue
        par_type[k]["page"] += 1
        sec = section(s, "Débouchés professionnels")
        if sec and len(texte(sec)) >= 20:
            par_type[k]["rubrique_debouches"] += 1
            if len(exemples) < 5 and d["type"] in ("licence", "cpge", "but") and \
                    d["type"] not in {e["type"] for e in exemples[:3]}:
                exemples.append({"id": i, "type": d["type"], "brut": sec.strip()[:900]})
        if "RNCP" in s or "francecompetences" in s:
            par_type[k]["page_cite_rncp_ou_francecompetences"] += 1
        par_type[k]["lien_onisep:" + lien_onisep(s)[0]] += 1
    while len(exemples) < 5:
        i, d = next((i, d) for i, d in sorted(psup.items())
                    if i not in {e["id"] for e in exemples} and page_psup(d["source"])
                    and section(page_psup(d["source"]), "Débouchés professionnels"))
        exemples.append({"id": i, "type": d["type"], "brut": section(page_psup(d["source"]),
                                                                      "Débouchés professionnels").strip()[:900]})
    return {"monmaster": {"cache_api_liste": {"fichiers": len(glob.glob(str(DONNEES / "data/raw/pages_publiques/mm/*.json"))),
                                              "cles": len(cles_mm),
                                              "cles_debouches_metier_rncp": sorted(k for k in cles_mm if motif.search(k)),
                                              "masters_du_fil_retrouves": len(vus), "masters_du_fil": len(ifc_fil),
                                              "perimetre_f1_retrouves": sum(1 for i in per_m if i in vus),
                                              "textes_libres_du_fil": len(libres),
                                              "textes_libres_qui_parlent_metier_ou_emploi": len(libres_metier),
                                              "exemples_textes_libres": libres_metier[:3] or libres[:3]},
                          "open_data": {"lignes": len(od), "cles": len(cles_od),
                                        "cles_debouches_metier_rncp": [k for k in cles_od if motif.search(k)]}},
            "parcoursup": {"par_type": {k: dict(v) for k, v in sorted(par_type.items(),
                                                                       key=lambda kv: -kv[1]["formations"])},
                           "exemples_bruts": exemples}}


def repertoire_metiers() -> dict[str, str]:
    """Libellés normés -> libellé Onisep, extraits par script des deux caches de fiches métiers du dépôt."""
    rep: dict[str, str] = {}
    for x in json.loads((DONNEES / "data/processed/onisep_metiers.json").read_text(encoding="utf-8")):
        # « ingénieur / ingénieure chimiste » : la première moitié n'est pas un libellé, c'est le début du masculin.
        # Lue seule, elle faisait de chaque « ingénieur » un ingénieur chimiste (189 fiches, 1er passage du 05/10).
        # On rend au masculin la fin du féminin quand il est plus court en mots.
        # Symétrique pour « architecte naval / navale » : « navale » seul n'est pas un métier (2e passage du 05/10).
        formes = re.split(r"\s+/\s+", x["libelle"], maxsplit=1)
        if len(formes) == 2:
            a, b = formes[0].split(), formes[1].split()
            if len(a) < len(b):
                formes[0] = " ".join(a + b[len(a):])
            elif len(b) < len(a):
                formes[1] = " ".join(a[:len(a) - len(b)] + b)
        for v in formes:
            rep.setdefault(norme(v), x["libelle"])
    for x in json.loads((DONNEES / "data/processed/ideo_fiches_metiers.json").read_text(encoding="utf-8")):
        # Libellés seulement, pas les synonymes : « analyste » y est un synonyme de psychanalyste (2e passage du 05/10).
        for v in [x.get("libelle_masculin"), x.get("libelle_feminin")]:
            if v and "/" not in v:
                rep.setdefault(norme(v), x["nom_metier"])
    return {k: v for k, v in rep.items() if len(k) >= 4}


def metiers_cites(t: str, rep: dict[str, str], motif: re.Pattern) -> list[str]:
    return sorted({rep[m.group(1)] for m in motif.finditer(" " + norme(t) + " ")})


def forme(h: str) -> str:
    if "<li" in h:
        return "liste à puces"
    if re.search(r"<h2[^>]*>", h):
        return "paragraphes avec intertitres"
    return "paragraphes"


def m4(c) -> dict:
    rep = repertoire_metiers()
    motif = re.compile(r"(?<= )(" + "|".join(re.escape(k) for k in sorted(rep, key=len, reverse=True)) + r")(?= )")
    # Témoins du même passage : l'instrument doit voir un métier connu, et rien dans une phrase sans métier.
    # Le témoin négatif est fait de phrases RÉELLES du fil qui nomment des familles et pas des métiers (psup:10204,
    # psup:10021, psup:10043) : c'est le mode de faute du 1er passage (« ingénieur » lu comme un métier précis).
    temoins = {"positif": metiers_cites("Débouchés : actuaire, statisticien ou professeur des écoles.", rep, motif),
               "negatif": metiers_cites(
                   "Tous les métiers de niveau BAC + 3 en relation avec les mathématiques. De nombreux débouchés "
                   "offerts : carrières d'ingénieur, recherche, enseignement secondaire et supérieur. Cette formation "
                   "débouche essentiellement, par le biais des concours, à des études préparant aux métiers de "
                   "l'ingénierie, de la recherche et de l'enseignement.", rep, motif)}
    if not temoins["positif"] or temoins["negatif"]:
        raise SystemExit(f"instrument du répertoire non discriminant : {temoins}")
    f = fil(c)
    par_type = defaultdict(Counter)
    intertitres = Counter()
    formes = Counter()
    exemples, cites = [], Counter()
    for i, d in sorted(f.items()):
        if d["espace"] not in ("psup", "psup_app"):
            continue
        s = page_psup(d["source"])
        k = f"{d['type']} | {role(d)}"
        par_type[k]["formations"] += 1
        if s is None:
            continue
        brut = {h: section(s, h) for h in SECTIONS}
        tx = {h: texte(v) for h, v in brut.items() if v and len(texte(v)) >= 20}
        for h in tx:
            par_type[k]["texte:" + h] += 1
        if "Débouchés professionnels" in tx:
            formes[forme(brut["Débouchés professionnels"])] += 1
            for t in re.findall(r"<h2[^>]*>(.*?)</h2>", brut["Débouchés professionnels"], re.S):
                intertitres[texte(t)] += 1
        m = metiers_cites(" ".join(tx.values()), rep, motif)
        md = metiers_cites(tx.get("Débouchés professionnels", ""), rep, motif)
        if m:
            par_type[k]["cite_au_moins_un_metier"] += 1
            cites.update(m)
        if md:
            par_type[k]["cite_un_metier_dans_debouches"] += 1
        if tx and len(exemples) < 10 and (m or len(exemples) >= 7):
            exemples.append({"id": i, "type": d["type"], "metiers_reperes": m,
                             "debouches": tx.get("Débouchés professionnels", "")[:600],
                             "poursuite": tx.get("Poursuite d'études", "")[:300]})
    # Calibrage : relecture humaine d'un tirage fixe de 30 textes (echantillon_m4.py, relecture_m4.csv).
    rel = list(csv.DictReader(Path(__file__).with_name("relecture_m4.csv").open(encoding="utf-8")))
    vp = sum(1 for r in rel if r["instrument"] == r["lecture"] == "oui")
    calibrage = {"textes": len(rel), "lecture_oui": sum(1 for r in rel if r["lecture"] == "oui"),
                 "instrument_oui": sum(1 for r in rel if r["instrument"] == "oui"), "vrais_positifs": vp,
                 "faux_positifs": sum(1 for r in rel if r["instrument"] == "oui" and r["lecture"] == "non"),
                 "faux_negatifs": sum(1 for r in rel if r["instrument"] == "non" and r["lecture"] == "oui"),
                 "limites": sum(1 for r in rel if r["metiers_lus"].startswith("limite"))}
    return {"calibrage_relecture": calibrage,
            "repertoire": {"libelles": len(rep), "sources": ["data/processed/onisep_metiers.json",
                                                             "data/processed/ideo_fiches_metiers.json"]},
            "temoins": temoins, "par_type": {k: dict(v) for k, v in sorted(par_type.items(),
                                                                           key=lambda kv: -kv[1]["formations"])},
            "forme_debouches": dict(formes), "intertitres_debouches": dict(intertitres.most_common(12)),
            "metiers_les_plus_cites": dict(cites.most_common(25)), "exemples_bruts": exemples}


# ---------------------------------------------------------------- M5

def m5(c) -> dict:
    per = [i for i in perimetre_f1(c) if i.startswith("mm:")]
    lus = {r[0]: r for r in c.execute("SELECT * FROM insertion_lue")}
    noms = [x[0] for x in c.execute("SELECT * FROM insertion_lue").description]
    base = Counter()
    for i in per:
        r = lus.get(i)
        if r is None:
            continue
        base["masters_avec_ligne"] += 1
        for n, v in zip(noms, r):
            if n.startswith(("taux_", "salaire_", "effectif_")) and v is not None:
                base[n] += 1
    # Brut : lignes InserSup des couples (diplôme SISE, établissement Paysage) rattachés aux masters du périmètre.
    couples = defaultdict(set)
    for de, sise, pay in c.execute(
            "SELECT l.de, s.valeur, p.valeur FROM lien l JOIN identifiant s ON s.noeud_id = l.vers AND s.systeme = "
            "'sise_diplome' JOIN identifiant p ON p.noeud_id = l.vers AND p.systeme = 'paysage' "
            "WHERE l.nature = 'releve_de' AND l.statut IN ('exact_code', 'valide')"):
        if de in per:
            couples[de].add((sise, pay))
    with (DONNEES / "data/raw/insersup_diplomes_ensemble_2023_2024.csv").open(encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        cols = list(r.fieldnames or [])
        brut = [x for x in r]
    filtres = Counter((x["obtention_diplome"], x["genre"], x["nationalite"], x["regime_inscription"]) for x in brut)
    index = defaultdict(list)
    for x in brut:
        for p in {x["id_paysage"], x["id_paysage_actuel"]}:
            index[(x["diplome"], p)].append(x)
    remplis, non_diffuses = Counter(), Counter()
    rattaches = 0
    for i in per:
        lignes = [x for k in couples.get(i, ()) for x in index.get(k, [])]
        if not lignes:
            continue
        rattaches += 1
        for col in cols:
            # « nd » (non diffusé) n'est pas une valeur : seul un nombre compte (1er passage du 05/10 : nd compté).
            if col.startswith(("tx_", "salaire_", "nb_")):
                if any(re.fullmatch(r"\d+(\.\d+)?", x[col] or "") for x in lignes):
                    remplis[col] += 1
                elif any(x[col] == "nd" for x in lignes):
                    non_diffuses[col] += 1
    motif = re.compile(r"cadre|pcs|csp|secteur|naf|metier|rome|profession|temps_partiel|quotite", re.I)
    return {"masters_perimetre": len(per), "base": dict(base),
            "brut": {"colonnes": len(cols), "colonnes_type_emploi_cadre_secteur_metier": [x for x in cols if motif.search(x)],
                     "filtres_vus": {" | ".join(k): n for k, n in filtres.most_common(6)},
                     "masters_rattaches_au_brut": rattaches,
                     "masters_avec_valeur_numerique": {k: v for k, v in sorted(remplis.items())},
                     "masters_seulement_nd": {k: v for k, v in sorted(non_diffuses.items())}}}


# ---------------------------------------------------------------- M6

def m6(c) -> dict:
    f = fil(c)
    _, rows = lire_ideo()
    par_af = {r["Action de Formation (AF) identifiant Onisep"]: r for r in rows}
    af = af_du_fil(c, set(f))
    met_par_for = defaultdict(set)
    fiches_metiers = json.loads((DONNEES / "data/processed/ideo_fiches_metiers.json").read_text(encoding="utf-8"))
    for x in fiches_metiers:
        for fo in x.get("formations_min_requise") or []:
            met_par_for[fo["id"]].add(x["nom_metier"])
    rncp = {x["numero_fiche"]: x for x in json.loads(
        (DONNEES / "data/processed/rncp_certifications.json").read_text(encoding="utf-8"))}
    # Formation Idéo (FOR) -> libellé et référentiel, lus dans Idéo-Actions (toutes les actions de la même FOR).
    for_lib, for_ref = {}, defaultdict(set)
    for r in rows:
        fo = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0)
        for_lib[fo] = r["Formation (FOR) libellé"]
        if r["FOR URL référentiel"]:
            for_ref[fo].add(r["FOR URL référentiel"])
    ch = defaultdict(Counter)
    for_absentes = Counter()
    ex_ideo, ex_rncp = [], []
    for i, d in sorted(f.items()):
        k = f"{d['type']} | {role(d)}"
        ch[k]["formations"] += 1
        # Deux portes vers la FOR : le lien « lien-onisep » de la page Parcoursup, l'action Onisep du coût.
        s = page_psup(d["source"]) if d["espace"] in ("psup", "psup_app") else None
        fo_page = lien_onisep(s)[1] if s else None
        r = par_af.get(af.get(i, ("",))[0])
        fo_af = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0) if r else None
        fo = fo_page or fo_af
        if not fo:
            continue
        ch[k]["FOR_par_la_page" if fo_page else "FOR_par_l_action_seule"] += 1
        if fo_page and fo_af:
            ch[k]["FOR_page_et_action_" + ("concordent" if fo_page == fo_af else "divergent")] += 1
        if fo not in for_lib:
            ch[k]["FOR_absente_d_ideo_actions"] += 1
            for_absentes[fo] += 1
        if met_par_for.get(fo):
            ch[k]["metiers_ideo_par_formations_min_requise"] += 1
            if len(ex_ideo) < 5:
                ex_ideo.append({"id": i, "intitule": d["intitule"], "FOR": fo, "formation_ideo": for_lib.get(fo),
                                "metiers": sorted(met_par_for[fo])[:8], "nb_metiers": len(met_par_for[fo])})
        nums = {f"RNCP{n}" for u in for_ref.get(fo, ()) for n in re.findall(r"rncp/(\d+)", u.lower())}
        if nums:
            ch[k]["code_rncp_par_ideo_actions"] += 1
            fiches = [rncp[n] for n in sorted(nums) if n in rncp]
            if fiches:
                ch[k]["fiche_rncp_dans_le_cache"] += 1
                if any(x.get("codes_rome") for x in fiches):
                    ch[k]["codes_rome_par_la_fiche_rncp"] += 1
                    if len(ex_rncp) < 5:
                        x = fiches[0]
                        ex_rncp.append({"id": i, "intitule": d["intitule"], "rncp": x["numero_fiche"],
                                        "fiche": x["intitule"][:120], "actif": x.get("actif"),
                                        "fin": x.get("date_fin_enregistrement"),
                                        "codes_rome": x["codes_rome"] if isinstance(x["codes_rome"], list)
                                        else str(x["codes_rome"])[:300]})
    # Troisième porte, au grain de la MENTION nationale (pas de la formation) : mention officielle de la base
    # (`releve_de` vers un diplôme national) == libellé Idéo « <licence|master> mention <x> », normés, sans variante.
    for_mention = defaultdict(set)
    for r in rows:
        m = re.fullmatch(r"(licence|master) mention (.+)", r["Formation (FOR) libellé"].strip())
        if m and r["FOR type"] == m.group(1):
            for_mention[(m.group(1), norme(m.group(2)))].add(re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0))
    mention = {}
    for de, vers, val in c.execute(
            "SELECT l.de, l.vers, i.valeur FROM lien l JOIN identifiant i ON i.noeud_id = l.vers AND i.systeme = "
            "'mention_officielle_norme' WHERE l.nature = 'releve_de' AND l.statut IN ('exact_code', 'valide')"):
        if de in f:
            mention[de] = (vers.split(":")[1], norme(val))
    mt = defaultdict(Counter)
    mentions_sans_for, ex_mention = Counter(), []
    for i, d in sorted(f.items()):
        if i not in mention:
            continue
        k = f"{d['type']} | {role(d)}"
        mt[k]["avec_mention_nationale"] += 1
        fos = for_mention.get(mention[i], set())
        if len(fos) == 1:
            mt[k]["une_FOR_par_la_mention"] += 1
            (fo,) = fos
            if met_par_for.get(fo):
                mt[k]["metiers_ideo"] += 1
            if any(re.search(r"rncp/\d+", u.lower()) for u in for_ref.get(fo, ())):
                mt[k]["code_rncp"] += 1
        else:
            mt[k]["FOR_" + ("aucune" if not fos else "plusieurs")] += 1
            if not fos:
                mentions_sans_for[" ".join(mention[i])] += 1
    for (niv, men), fos in sorted(for_mention.items()):
        if niv == "master" and len(fos) == 1 and any(mention.get(i) == (niv, men) for i in f) and len(ex_mention) < 6:
            (fo,) = fos
            ex_mention.append({"mention": f"{niv} {men}", "FOR": fo,
                               "formations_du_fil": sum(1 for i in f if mention.get(i) == (niv, men)),
                               "metiers": sorted(met_par_for.get(fo, ())),
                               "rncp": sorted({n for u in for_ref.get(fo, ()) for n in re.findall(r"rncp/(\d+)", u)})})
    # Corpus de l'étape B-2 : champ `debouches` (ROME) des fiches Parcoursup, joint par cod_aff_form (comme M8 du 02/10).
    corpus = json.loads((DONNEES / "data/processed/formations_etape_b2.json").read_text(encoding="utf-8"))
    par_caf = {str(x.get("cod_aff_form")): x for x in corpus if x.get("source") == "parcoursup"}
    b2 = defaultdict(Counter)
    for i, d in f.items():
        if d["espace"] != "psup":
            continue
        k = f"{d['type']} | {role(d)}"
        b2[k]["formations"] += 1
        x = par_caf.get(d["source"])
        if x is None:
            continue
        b2[k]["fiche_b2"] += 1
        if x.get("debouches"):
            b2[k]["debouches_rome"] += 1
            b2[k]["provenance:" + str((x.get("provenance") or {}).get("debouches"))] += 1
        if x.get("rncp"):
            b2[k]["rncp"] += 1
    caches = {}
    for n in ("onisep_metiers", "ideo_fiches_metiers", "metiers_corpus", "rncp_certifications", "dares_metiers_2030",
              "formations_etape_b2"):
        p = DONNEES / f"data/processed/{n}.json"
        caches[n] = {"modifie_le": date.fromtimestamp(p.stat().st_mtime).isoformat(), "sha256_12": sha(p)[:12],
                     "lignes": len(json.loads(p.read_text(encoding="utf-8")))}
    return {"caches": caches, "fiches_ideo_metiers": len(fiches_metiers),
            "par_la_mention": {k: dict(v) for k, v in sorted(mt.items(), key=lambda kv: -kv[1]["avec_mention_nationale"])},
            "FOR_de_page_absentes_d_ideo_actions": dict(for_absentes.most_common(8)),
            "mentions_sans_FOR": dict(mentions_sans_for.most_common(15)), "exemples_mention": ex_mention,
            "FOR_distinctes_citees_par_les_fiches_metiers": len(met_par_for),
            "fiches_rncp_en_cache": len(rncp),
            "rncp_actives_en_cache": sum(1 for x in rncp.values() if x.get("actif")),
            "chaine_formation_AF_FOR": {k: dict(v) for k, v in sorted(ch.items(), key=lambda kv: -kv[1]["formations"])},
            "exemples_ideo": ex_ideo, "exemples_rncp": ex_rncp,
            "corpus_b2": {k: dict(v) for k, v in sorted(b2.items(), key=lambda kv: -kv[1]["formations"])}}


def main() -> None:
    out = {"M0": m0()}
    with con() as c:
        for nom, fn in (("M1", m1), ("M2", m2), ("M3", m3), ("M4", m4), ("M5", m5), ("M6", m6)):
            out[nom] = fn(c)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=sorted) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
