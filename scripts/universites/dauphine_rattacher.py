"""Étape 3 : rattacher chaque formation de dauphine.psl.eu à la base C, puis comparer champ par champ.

Ordre 2026-10-22-1435. Lecture seule : la base est ouverte en mode=ro, les sources nationales sont lues sans écriture.
Usage :
    python scripts/universites/dauphine_rattacher.py --base <base_etape_c.sqlite> --raw <dossier data/raw>

Clés, les mêmes que le contrat éco-gestion (consigne de l'ordre) : Parcoursup cod_aff_form (= g_ta_cod), MonMaster ifc,
UAI. Voies, dans l'ordre :
1. RNCP lu sur l'onglet carrières contre les identifiants rncp de la base ;
2. licences : g_ta_cod lu sur le site -> ligne Parcoursup 2025 -> psup:<cod_aff_form> dans la base ;
3. masters : ligne MonMaster 2025 dont les lieux citent Dauphine, appariée sur l'intitulé normalisé (mention + parcours)
   -> mm:<ifc> dans la base. Un appariement par intitulé reste « supposé » tant qu'il n'est pas relu à la main
   (consigne Jarvis du 22/10) ; la relecture est consignée dans RELUS ci-dessous.

Statuts (définition du rapport, section 4) :
- presente : l'identifiant national est dans la base ;
- absente_domaine_hors_base : la formation existe dans la source nationale, mais sa discipline nationale est hors des
  domaines de la base. Les disciplines couvertes se MESURENT sur la base passée en --base (une discipline MonMaster est
  couverte si au moins une de ses lignes est dans la base) ; le 22/10, sur 8f1827b322de, l'éco, la gestion, le droit et
  les sciences sociales ne l'étaient pas, et la liste était écrite en dur ;
- absente_autre_raison : pas de ligne dans la source nationale (raison donnée : année sans entrée nationale, M2 recruté
  hors MonMaster, diplôme d'établissement...), ou ligne nationale dans un domaine de la base mais absente quand même.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")
UAI_DAUPHINE = "0750736T"
UAI_PSL = "0756036D"
# Trois UAI Parcoursup pour Dauphine : Paris, campus de Madrid, campus de Londres (contrat éco-gestion, section 5,
# mesure de Claudette 2 relayée par Jarvis le 22/10). Joindre par UAI, jamais par nom : « Dauphine » attrape aussi le
# Lycée du Dauphiné (0260023J).
UAI_PSUP_DAUPHINE = {"0750736T", "1340045W", "1320021F"}
SELON = "selon l'université"

# Les disciplines hors base ne sont plus écrites ici : elles se mesurent sur la base passée (disciplines_hors_base).
# Le 22/10, sur 8f1827b322de, la liste en dur était droit, éco-gestion-AES, SHS, lettres-langues-arts ; le 30/10, sur
# a54f69f9a042 (v2s), les 19 lignes MonMaster de Dauphine sont toutes dans la base.
# Domaine estimé d'une formation du site d'après les mots de son intitulé (jugement, pas une source) : sert seulement à
# dire si une absence tient au domaine. Les mots « base » l'emportent (une double licence IA + organisations est
# rangée data_ia par la base, mesuré : psup:35697).
MOTS_DOMAINE_BASE = r"informati|miage|math|donn[ée]es|data|intelligence artificielle|\bia\b|mido|d[ée]cision|statisti|actuariat|cyber"
MOTS_HORS_BASE = (r"droit|juri|[ée]conom|gestion|financ|management|marketing|comptab|audit|contr[ôo]le|ressources humaines|"
                  r"sociolog|sciences sociales|politique|organisation|affaires|strat[ée]gie|assurance|banque|patrimoine|"
                  r"fiscal|notari|sant[ée] publique|communication|m[ée]dias|mode|luxe|immobilier|logistique|achats|"
                  r"entrepreneu|innovation|travail|sport|culture|journalisme|relations internationales|peace|conflict|"
                  r"supply|commerce|industrie|[ée]nergie|environnement|d[ée]veloppement durable")


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\((m1|m2|m1 & m2|m1 / m2)\)", " ", t)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


MOTS_VIDES = {"de", "des", "du", "la", "le", "les", "et", "en", "a", "au", "aux", "l", "d", "pour", "master", "annee",
              "1re", "1ere", "2eme", "2e", "1er", "premiere", "deuxieme", "parcours", "majeure", "m1", "m2", "psl",
              "dauphine", "universite", "paris"}


def jetons(t: str) -> set[str]:
    # Pluriel retiré (« Economies et sociétés » contre « Economie et sociétés », faux négatif mesuré le 22/10).
    return {(w[:-1] if len(w) > 3 and w.endswith("s") else w) for w in norm(t).split()
            if w not in MOTS_VIDES and len(w) > 1}


def score_intitule(site: set[str], national: set[str]) -> float:
    """Le plus haut de deux mesures : recouvrement (Jaccard), et part des mots du site présents dans le libellé
    national. La seconde rattrape un intitulé court face à un libellé long (« MIAGE - 1re année » contre « Méthodes
    informatiques appliquées à la gestion des entreprises - MIAGE (M1) » : Jaccard 0,17, faux négatif du 22/10)."""
    couverture = len(site & national) / len(site) if site else 0.0
    return max(jaccard(site, national), couverture)


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def annee_de(url: str, intitule: str) -> str:
    t = norm(url.rsplit("/", 1)[1] + " " + intitule)
    for motif, a in ((r"\bl1\b|1re annee de licence|1ere annee de licence", "L1"),
                     (r"\bl2\b|2eme annee de licence|2e annee de licence", "L2"),
                     (r"\bl3\b|3eme annee de licence|3e annee de licence", "L3"),
                     (r"\bm1\b|1re annee de master|1ere annee de master", "M1"),
                     (r"\bm2\b|2eme annee de master|2e annee de master", "M2")):
        if re.search(motif, t):
            return a
    return "?"


def domaine_estime(texte: str) -> str:
    t = norm(texte)
    if re.search(MOTS_DOMAINE_BASE, t):
        return "domaine_de_la_base"
    if re.search(MOTS_HORS_BASE, t):
        return "hors_base"
    return "indetermine"


def disciplines_hors_base(mm_toutes: list[dict], formations: dict) -> set[str]:
    """Disciplines MonMaster dont AUCUNE ligne n'est dans la base : mesurées, pas déclarées."""
    couvertes = {m["disci_master"] for m in mm_toutes if f"mm:{m['ifc']}" in formations}
    return {m["disci_master"] for m in mm_toutes} - couvertes


def charger_base(chemin: Path):
    c = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
    formations = {r[0]: r for r in c.execute(
        "select id, espace, identifiant_source, intitule, etablissement, uai, type, domaine, lien_officiel from formation")}
    rncp = defaultdict(set)
    for noeud, val in c.execute("select noeud_id, valeur from identifiant where systeme='rncp'"):
        rncp[val].add(noeud)
    return c, formations, rncp


def valeurs(c, fid: str) -> dict[str, tuple]:
    out: dict[str, tuple] = {}
    for champ, session, vnum, vtxt, statut, source in c.execute(
            "select champ, session, valeur_num, valeur_texte, statut, source_id from valeur where id=? "
            "order by session", (fid,)):
        out[champ] = (session, vnum, vtxt, statut, source)  # la dernière session l'emporte
    return out


def liens_base(c, fid: str) -> dict:
    """Ce que la base relie à une formation : diplôme national, métiers (via le diplôme), poursuites."""
    dn = [v for (v,) in c.execute("select vers from lien where de=? and nature='releve_de' and vers like 'dn:%'", (fid,))]
    metiers = []
    poursuites = []
    for d in dn:
        metiers += [m for (m,) in c.execute(
            "select vers from lien where de=? and nature in ('accessible_avec','rncp_vise') and vers like 'met:%'", (d,))]
        poursuites += [p for (p,) in c.execute("select vers from lien where de=? and nature='poursuite_possible'", (d,))]
    national = [v for (v,) in c.execute("select vers from lien where de=? and nature='releve_de' and vers like 'nat:%'",
                                         (fid,))]
    return {"diplome_national": dn, "metiers": sorted(set(metiers)), "poursuites": sorted(set(poursuites)),
            "national": national}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, type=Path)
    ap.add_argument("--raw", required=True, type=Path)
    args = ap.parse_args()
    inv = json.loads((DOSSIER / "inventaire_pages.json").read_text(encoding="utf-8"))
    c, formations, rncp_base = charger_base(args.base)
    psup_csv = args.raw / "parcoursup_2025.csv"
    mm_json = args.raw / "monmaster_2025.json"
    psup = {r["cod_aff_form"]: r for r in csv.DictReader(psup_csv.open(encoding="utf-8-sig"), delimiter=";")
            if r["cod_uai"] in UAI_PSUP_DAUPHINE}
    mm_toutes = json.loads(mm_json.read_text(encoding="utf-8"))
    mm = [r for r in mm_toutes if "Dauphine" in (r.get("lieux") or "")]
    hors_base_mm = disciplines_hors_base(mm_toutes, formations)
    insersup_csv = args.raw / "insersup_diplomes_ensemble_2023_2024.csv"
    insersup = sorted({r["libelle_diplome"] for r in csv.DictReader(insersup_csv.open(encoding="utf-8-sig"),
                                                                     delimiter=";")
                       if r.get("etablissement") == UAI_DAUPHINE and not r["libelle_diplome"].startswith("Tout ")})

    def cle_insersup(f: dict, parent: dict | None) -> str | None:
        """Ligne InserSup de la mention (« ..., MENTION GESTION » ou master LMD « INFORMATIQUE ») : clé de diplôme,
        pas de fiche. Appariement : même ensemble de mots normalisés (pluriel retiré, « & » lu « et ») entre la
        mention InserSup (chaque alternative séparée par « / ») et le nom de la mention du site, pris dans le titre de
        la mention parente ou, à défaut, dans le segment d'URL de la mention (/formations/<rubrique>/<mention>/)."""
        candidats = []
        if parent:
            candidats.append(re.sub(r"^(Licence|Master|Magist[èe]re)\s*-\s*", "", parent["intitule"]))
        segs = [x for x in f["url"].split("/formations/", 1)[1].split("/") if x]
        if len(segs) >= 2:
            candidats.append(segs[1].replace("-", " "))
        if not parent:
            candidats.append(re.sub(r"^(Licence|Master|Magist[èe]re)\s*-\s*", "", f["intitule"]))
        cles = [frozenset(jetons(c.replace("&", " et "))) for c in candidats]
        licence = f["rubrique"] == "licences"
        for lib in insersup:
            if ("PREMIER CYCLE" in lib) != licence:  # niveau : « droit » est une mention de licence ET de master
                continue
            m = re.search(r"MENTION (.+)$", lib)
            for alt in (m.group(1) if m else lib).split("/"):
                if frozenset(jetons(alt.replace("&", " et "))) in cles:
                    return f"insersup:{UAI_DAUPHINE}:{lib}"
        return None

    fiches = {f["url"]: f for f in inv["fiches"]}
    # g_ta_cod -> fiche : sur la fiche elle-même, ou sur la page (liste, mention) qui porte le lien « Postuler ».
    gta_vers_fiche: dict[str, set[str]] = defaultdict(set)
    for u, gs in CORRESPONDANCE_PSUP.items():
        for g in gs:
            gta_vers_fiche[g].add(u)
    gta_sur_le_site = {x["g_ta_cod"] for x in inv["parcoursup_liens"]}
    for u in CORRESPONDANCE_PSUP:
        if u not in fiches:
            raise SystemExit(f"CORRESPONDANCE_PSUP : fiche absente de l'inventaire : {u}")
    for g in gta_vers_fiche:
        if g not in gta_sur_le_site:
            raise SystemExit(f"CORRESPONDANCE_PSUP : g_ta_cod {g} jamais lu sur le site")

    resultats = []
    voies = Counter()
    mm_utilises = defaultdict(list)
    for url, f in sorted(fiches.items()):
        intitule = f["intitule"]
        parent = fiches.get(f["parent"]) if f.get("parent") else None
        contexte = intitule + " " + (parent["intitule"] if parent else "")
        annee = annee_de(url, intitule)
        r = {"url": url, "intitule": intitule, "rubrique": f["rubrique"], "sorte": f["sorte"], "annee": annee,
             "domaine_estime": domaine_estime(contexte + " " + url), "voie": None, "identifiants": {},
             "diplome_national_base": [], "statut": None, "raison": None, "relu": None}
        # Voie 1 : RNCP. Le RNCP est celui du diplôme (mention), lu sur la mention ou l'onglet carrières ; dans la base,
        # les identifiants rncp sont portés par les nœuds diplome_national (mesuré le 22/10 : 39278 ->
        # dn:master:INFORMATIQUE). Il rattache donc au diplôme national, jamais à une formation.
        rn = list(f["champs"].get("rncp", {}).get("valeur", []))
        if not rn and parent:
            rn = list(parent["champs"].get("rncp", {}).get("valeur", []))
        for n in rn:
            r["identifiants"].setdefault("rncp", []).append(n)
            if n in rncp_base:
                r["diplome_national_base"] += sorted(rncp_base[n])
        if f["sorte"] == "mention":
            # Une page de mention regroupe des parcours : pas une formation à vœu, hors des trois statuts.
            r["statut"] = "regroupement"
            r["raison"] = "page de mention : regroupe " + str(len(f["champs"].get("parcours_enfants", {})
                                                                   .get("valeur", []))) + " fiches"
            r["identifiants"]["g_ta_cod_sur_la_page"] = f["champs"].get("parcoursup_g_ta_cod", {}).get("valeur", [])
            voies["regroupement"] += 1
            resultats.append(r)
            continue
        # Voie 2 : Parcoursup. Les g_ta_cod sont posés par vœu sur les pages de liste et de mention, pas sur les
        # fiches (mesuré le 22/10) : la fiche L1 de chaque vœu est donnée par CORRESPONDANCE_PSUP, relue à la main.
        gtas = sorted(set(CORRESPONDANCE_PSUP.get(url, [])))
        if gtas:
            r["identifiants"]["cod_aff_form"] = gtas
            r["identifiants"]["uai"] = sorted({psup[g]["cod_uai"] for g in gtas if g in psup})
            dans_base = [f"psup:{g}" for g in gtas if f"psup:{g}" in formations]
            nationaux = [g for g in gtas if g in psup]
            r["identifiants"]["psup_national"] = {g: psup[g]["lib_for_voe_ins"] for g in nationaux}
            if dans_base:
                r.update(voie=r["voie"] or "parcoursup_g_ta_cod", statut="presente")
                r["identifiants"]["base"] = dans_base
            elif nationaux:
                # Le domaine d'une ligne Parcoursup absente ne se mesure pas ici (pas de discipline dans le CSV) :
                # la raison de l'absence se lit dans les exclusions du manifeste de la base.
                r.update(voie="parcoursup_g_ta_cod", statut="absente_autre_raison",
                         raison="ligne Parcoursup 2025 présente (Dauphine, " + "; ".join(
                             psup[g]["lib_for_voe_ins"] for g in nationaux) + "), absente de la base")
        # Voie 3 : MonMaster par intitulé
        if f["rubrique"] == "masters" and r["statut"] is None:
            cand = []
            jf = jetons(contexte)
            for m in mm:
                score = score_intitule(jf, jetons(m["mention"] + " " + m["parcours"]))
                cand.append((score, m))
            cand.sort(key=lambda x: -x[0])
            if cand and cand[0][0] >= SEUIL_INTITULE and annee in ("M1", "?"):
                score, m = cand[0]
                egaux = [x[1]["ifc"] for x in cand if x[0] == score]
                r["voie"] = "monmaster_intitule"
                r["identifiants"].update(ifc=egaux, uai=m["eta_uai"], score_intitule=round(score, 2),
                                         monmaster=f'{m["mention"]} | {m["parcours"]}')
                r["relu"] = RELUS.get(url, "supposé, non relu")
                for i in egaux:
                    mm_utilises[i].append(url)
                dans_base = [f"mm:{i}" for i in egaux if f"mm:{i}" in formations]
                if dans_base:
                    r["statut"] = "presente"
                    r["identifiants"]["base"] = dans_base
                elif m["disci_master"] in hors_base_mm:
                    r["statut"] = "absente_domaine_hors_base"
                    r["raison"] = f"ligne MonMaster 2025 (discipline « {m['disci_master']} »), absente de la base"
                else:
                    r["statut"] = "absente_autre_raison"
                    r["raison"] = f"ligne MonMaster 2025 dans un domaine de la base ({m['disci_master']}), absente"
            elif cand:
                r["identifiants"]["meilleur_candidat_monmaster"] = {
                    "score": round(cand[0][0], 2), "ifc": cand[0][1]["ifc"],
                    "intitule": f'{cand[0][1]["mention"]} | {cand[0][1]["parcours"]}'}
        if r["statut"] is None:
            r["statut"] = "absente_autre_raison"
            if f["rubrique"] == "licences" and annee in ("L2", "L3"):
                r["raison"] = "année sans entrée nationale (Parcoursup ne recrute qu'en L1)"
            elif f["rubrique"] == "masters" and annee == "M2":
                r["raison"] = "M2 : pas de ligne MonMaster (MonMaster recrute en M1), candidature sur MyCandidature"
            elif f["rubrique"] == "masters" and f["sorte"] == "mention":
                r["raison"] = "page de mention (regroupe des parcours), pas une formation à vœu"
            elif f["rubrique"] == "masters":
                r["raison"] = f"aucune ligne MonMaster 2025 appariée (score < {SEUIL_INTITULE})"
            elif f["rubrique"] in ("magisteres", "certificats", "diplomes-universite", "programmes-gradues",
                                   "preparation-aux-concours"):
                r["raison"] = "diplôme d'établissement ou programme hors Parcoursup et MonMaster"
            else:
                r["raison"] = "aucun identifiant national trouvé"
        ci = cle_insersup(f, parent)
        if ci:
            r["identifiants"]["insersup"] = ci
        voies[r["voie"] or "aucune"] += 1
        resultats.append(r)

    # Comparaison champ par champ sur les présentes
    comparaisons = []
    for r in resultats:
        if r["statut"] != "presente":
            continue
        f = fiches[r["url"]]
        for fid in r["identifiants"].get("base", []):
            v = valeurs(c, fid)
            lb = liens_base(c, fid)
            ch = f["champs"]
            lignes = []

            def ligne(nom, site, base, note=""):
                lignes.append({"champ": nom, "site": site, "base": base, "note": note})

            cap_base = v.get("places_annee_en_cours") or v.get("capacite_accueil")
            ligne("capacite", ch.get("capacite", {}).get("valeur", {}).get("nombre"),
                  (cap_base[1], cap_base[0], cap_base[4]) if cap_base else None,
                  "site : année universitaire " + " ".join(ch.get("annee_universitaire", {}).get("valeur", [])))
            alt = v.get("alternance")
            ligne("alternance", ch.get("alternance", {}).get("valeur"), alt[1] if alt else None)
            cout = v.get("cout")
            ligne("frais", ch.get("frais", {}).get("valeur"), cout[3] if cout else None)
            nat = [{"portee": por, "indicateur": ind, "valeur": val, "millesime": mil, "source": src}
                   for por in lb["national"]
                   for ind, val, mil, src in c.execute(
                       "select indicateur, valeur_num, millesime, source_id from fait where portee=?", (por,))]
            ligne("insertion", ch.get("insertion_chiffres", {}).get("valeur"), nat or None,
                  f"site : {SELON} (enquête de l'université) ; base : chiffre NATIONAL de la mention (InserSup), "
                  "toutes universités confondues. Deux grandeurs différentes, jamais mêlées")
            ligne("debouches_metiers", ch.get("debouches_metiers", {}).get("valeur"), lb["metiers"])
            ligne("poursuite", [x["vers"] for x in ch.get("poursuite_liens_internes", {}).get("valeur", [])],
                  lb["poursuites"])
            ligne("programme_ue", ch.get("programme_ue", {}).get("valeur", {}).get("nombre"), None,
                  "la base n'a pas de champ programme")
            ligne("admission_prerequis", bool(ch.get("admission_prerequis")), None,
                  "la base n'a pas de champ prérequis")
            ligne("rncp", ch.get("rncp", {}).get("valeur"), None)
            ligne("type_diplome", ch.get("type_diplome", {}).get("valeur"), formations[fid][6])
            ligne("intitule", r["intitule"], formations[fid][3])
            comparaisons.append({"url": r["url"], "base_id": fid, "lignes": lignes})

    # Liste demandée par le contrat éco-gestion (section 5) : chaque formation absente de la base avec sa clé nationale,
    # ou « aucune clé nationale ». Une ligne InserSup est une clé de diplôme (mention), pas de fiche.
    absentes = []
    for r in resultats:
        if r["statut"] not in ("absente_domaine_hors_base", "absente_autre_raison"):
            continue
        ids = r["identifiants"]
        cles = [f"psup:{g}" for g in ids.get("cod_aff_form", [])]
        cles += [f"mm:{i} (UAI {ids.get('uai')})" for i in ids.get("ifc", [])]
        cle_fiche = bool(cles)
        if ids.get("insersup"):
            cles.append(ids["insersup"])
        absentes.append({"url": r["url"], "intitule": r["intitule"], "annee": r["annee"], "statut": r["statut"],
                         "raison": r["raison"], "domaine_estime": r["domaine_estime"],
                         "cles": cles or ["aucune clé nationale"], "cle_de_fiche": cle_fiche,
                         "cle_de_diplome_seulement": (not cle_fiche) and bool(ids.get("insersup")),
                         "relu": r["relu"]})

    mm_non_trouves = [{"ifc": m["ifc"], "intitule": f'{m["mention"]} | {m["parcours"]}',
                       "dans_base": f"mm:{m['ifc']}" in formations} for m in mm if m["ifc"] not in mm_utilises]
    psup_non_trouves = [{"cod_aff_form": g, "intitule": psup[g]["lib_for_voe_ins"],
                         "dans_base": f"psup:{g}" in formations} for g in psup if g not in gta_vers_fiche]
    sortie = {
        "reference": {
            "base": {"chemin": str(args.base), "sha256": sha(args.base)},
            "parcoursup_2025": {"chemin": str(psup_csv), "sha256": sha(psup_csv), "lignes_dauphine": len(psup)},
            "monmaster_2025": {"chemin": str(mm_json), "sha256": sha(mm_json), "lignes_lieu_dauphine": len(mm)},
            "disciplines_monmaster_hors_base": sorted(hors_base_mm),
        },
        "voies": dict(voies),
        "statuts": dict(Counter(r["statut"] for r in resultats)),
        "statuts_par_rubrique": {k: dict(v) for k, v in _par(resultats).items()},
        "formations": resultats,
        "comparaisons": comparaisons,
        "absentes_avec_cles": absentes,
        "absentes_resume": {
            "total": len(absentes),
            "avec_cle_de_fiche": sum(1 for a in absentes if a["cle_de_fiche"]),
            "cle_de_diplome_insersup_seulement": sum(1 for a in absentes if a["cle_de_diplome_seulement"]),
            "aucune_cle_nationale": sum(1 for a in absentes if a["cles"] == ["aucune clé nationale"]),
        },
        "insersup_dauphine_lignes": insersup,
        "monmaster_dauphine_non_apparies": mm_non_trouves,
        "parcoursup_dauphine_sans_fiche": psup_non_trouves,
        "rncp_site_dans_base": len({n for r in resultats for n in r["identifiants"].get("rncp", [])
                                    if n in rncp_base}),
        "rncp_vers_diplome_national": sorted({(n, d) for r in resultats for n in r["identifiants"].get("rncp", [])
                                              for d in rncp_base.get(n, [])}),
        "fiches_avec_diplome_national_par_rncp": sum(1 for r in resultats
                                                     if r["diplome_national_base"] and r["statut"] != "regroupement"),
        "rncp_site_total": len({n for r in resultats for n in r["identifiants"].get("rncp", [])}),
    }
    (DOSSIER / "rattachement.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: sortie[k] for k in ("voies", "statuts", "statuts_par_rubrique", "rncp_site_dans_base",
                                             "rncp_site_total", "absentes_resume")}, ensure_ascii=False, indent=1))
    for u, gs in sorted(CORRESPONDANCE_PSUP.items()):
        print("  psup", gs, "->", fiches[u]["intitule"], "|", [psup[g]["lib_for_voe_ins"] for g in gs if g in psup])
    print("MonMaster non appariés :", len(mm_non_trouves), "Parcoursup sans fiche :", len(psup_non_trouves))


def _par(resultats):
    out = defaultdict(Counter)
    for r in resultats:
        out[f'{r["rubrique"]}:{r["sorte"]}'][r["statut"]] += 1
    return out


# Calibré à la relecture du 22/10 : les 5 appariements à 0,5 étaient tous faux (Contrôle-audit-reporting financier ->
# CCA, Économie-finance -> SES, Gestion de patrimoine -> MIAGE, Management et organisations x2 -> Management de
# l'innovation) ; tous ceux à 0,67 et plus, relus un par un (RELUS), étaient justes. Calibré sur les données qu'il
# classe : à revalider sur une autre université avant de s'y fier.
SEUIL_INTITULE = 0.6

# Vœu Parcoursup -> fiche L1 du site. Table écrite à la main le 22/10 : le site pose les g_ta_cod sur ses pages de
# liste et de mention, groupés par campus (« Postuler sur Parcoursup - vœu MADRID »), jamais sur la fiche. Chaque ligne
# rapproche le libellé Parcoursup 2025 du titre de la fiche ; le contrôle est imprimé à chaque exécution.
_L = "https://dauphine.psl.eu/formations/licences/"
CORRESPONDANCE_PSUP: dict[str, list[str]] = {
    # « Sciences des Organisations - Paris - Classique » / « Sciences des organisations Paris - 1re année de Licence »
    _L + "l1-sciences-des-organisations": ["25813"],
    # La fiche « Talents - 1re année de Licence » couvre les deux voies Talents (texte de la fiche : « [...]
    # Mathématique-Informatique-Economie, est dédié aux [...] ») : Sciences des Organisations Talents et
    # Mathématique - Informatique Talents.
    _L + "dauphine-talents/l1": ["25817", "25822"],
    # « Sciences des Organisations - Madrid » (UAI 1340045W) / « Sciences des organisations Madrid - 1re année »
    _L + "1re-annee-de-licence-sciences-des-organisations-madrid": ["25818"],
    # « Sciences des Organisations - Programme franco-allemand » (lien « vœu FRANCFORT » sur le site)
    _L + "1re-annee-de-licence-sciences-des-organisations-double-diplome-franco-allemand": ["25820"],
    # « Mathématique - Informatique - Paris - Classique » / « Mathématiques-Informatique - 1re année de Licence »
    _L + "l1-mathematiques-informatique": ["25821"],
    # « Double licence Intelligence Artificielle et Sciences des Organisations » / même titre, 1re année
    _L + "double-licence-intelligence-artificielle-et-sciences-des-organisations": ["35697"],
    # 25819 « Sciences des Organisations - Londres » (UAI 1320021F) : lien « vœu LONDRES » sur les pages de liste, mais
    # aucune fiche L1 Londres dans /formations (sitemap du 22/10) : rendu dans parcoursup_dauphine_sans_fiche.
}

# Relecture à la main des appariements par intitulé (url de la fiche -> verdict), remplie après lecture des deux
# intitulés côte à côte. Un appariement absent d'ici reste « supposé, non relu ».
M = "https://dauphine.psl.eu/formations/masters/"
RELUS: dict[str, str] = {
    M + "comptabilite-controle-audit/m1-comptabilite-controle-audit": "juste : CCA M1, deux ifc (initiale et alternance)",
    M + "droit-des-affaires/1re-annee-de-master-droit-des-affaires-et-fiscalite": "juste",
    M + "droit/1re-annee-de-master-majeure-droit-des-affaires-et-fiscalite": "juste : même formation que droit-des-affaires/1re-annee-de-master-droit-des-affaires-et-fiscalite (deux pages du site pour un ifc)",
    M + "droit-des-affaires/1re-annee-de-master-droit-europeen-et-international-des-affaires": "juste : « Droit des affaires européen et international » côté MonMaster",
    M + "droit-entreprise/m1-droit-entreprise": "juste",
    M + "droit-notarial/1re-annee-de-master-droit-notarial": "juste",
    M + "droit-public/1re-annee-de-master-droit-public": "juste : deux ifc (initiale et alternance)",
    M + "economie-et-gestion-de-la-sante/m1": "juste",
    M + "informatique/m1-informatique-decisions-donnees": "juste : IDD",
    M + "management-de-innovation": "juste : page du master sans enfant, même formation que management-innovation/m1",
    M + "management-innovation/m1": "juste",
    M + "mathematiques-et-applications/1re-annee-de-master-majeure-actuariat-et-statistiques": "juste au niveau du parcours national : la majeure est une subdivision du parcours MonMaster « Mathématiques appliquées (M1) »",
    M + "mathematiques-et-applications/1re-annee-de-master-majeure-mathematiques-approfondies": "juste au niveau du parcours national (majeure)",
    M + "mathematiques-et-applications/1re-annee-de-master-majeure-methode-mathematiques-en-economie": "juste au niveau du parcours national (majeure)",
    M + "mathematiques-et-applications/1re-annee-de-master-majeure-statistiques": "juste au niveau du parcours national (majeure)",
    M + "mathematiques-et-applications/m1-mathematiques-appliquees": "juste",
    M + "mathematiques-et-applications/m1-mathematiques-approfondies": "juste au niveau du parcours national (majeure)",
    M + "miage/m1-miage": "juste : deux ifc (initiale et alternance), tous deux dans la base",
    M + "politiques-publiques/m1-politiques-publiques": "juste sur la mention ; ambigu entre 4 ifc au même libellé « Politiques publiques (M1) », non départagés",
    M + "sciences-economiques-et-sociales/economie-et-societes/m1": "juste : parcours porté par l'EHESS (UAI 0753742K), enseigné à Dauphine",
}

if __name__ == "__main__":
    main()
