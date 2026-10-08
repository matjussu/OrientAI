"""B16 et B17 (ordre 2026-10-08-1350) : état de départ, mesuré sur une base (lecture seule) et les sources verrouillées.

B16, certificats de spécialisation d'informatique :
- fiches de la base dont la ligne Parcoursup porte `form_lib_voe_acc` = « Certificat de Spécialisation », par filière,
  apprentissage, type, `type_libelle`, rangement principal et métiers lus ;
- FOR Onisep de chaque filière, extraite par libellé (« CS » + filière, jamais tapée) dans les sources verrouillées ;
- ce que porte Idéo-Actions pour ces FOR (type, nature, niveau de sortie, durée), et les métiers qui les citent en
  formation minimale requise (Idéo-Fiches métiers), avec leur présence dans la base.

B17, insertion du BTS CIEL par le BTS SN :
- fiches CIEL par option et apprentissage, avec l'état de leur insertion dans la base ;
- lignes InserJeunes (jeu verrouillé `inserjeunes_bts`, période retenue par `insertion.py`) du CIEL et du SN, par
  option, et celles qui portent un taux ;
- rapprochement par UAI : fiches CIEL en voie scolaire dont le lycée a une ligne SN de la même option.

    PYTHONPATH=. python3 docs/couverture/b16_b17/mesures/etat_b16_b17.py <base.sqlite> [<sortie.json>]
"""
import csv
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict

from src.collect.graphe_metiers import Sources, fiches_brutes
from src.collect.insertion import INSERJEUNES_ANNEE
from src.collect.sources_officielles import SOURCES


def norme(t: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))


csv.field_size_limit(10**9)
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
out: dict = {"base": sys.argv[1]}

principal = defaultdict(set)
for fid, cle in con.execute("SELECT id, cle FROM rangement_lu WHERE role = 'principal'"):
    principal[fid].add(cle)
# Métiers atteints par la fiche : ceux de ses diplômes nationaux (`releve_de`), en un pas, comme l'outil `metiers`.
avec_metier = {r[0] for r in con.execute(
    "SELECT DISTINCT l.de FROM lien_lu l JOIN metier_lu m ON m.de = l.vers WHERE l.nature = 'releve_de'")}
releve = defaultdict(list)
for de, vers in con.execute("SELECT de, vers FROM lien_lu WHERE nature = 'releve_de'"):
    releve[de].append(vers)

# ── B16 ────────────────────────────────────────────────────────────────────────────────────────────────────────────
psup = {}
for chemin in (SOURCES["parcoursup_2025"].chemin, SOURCES["parcoursup_apprentissage_2025"].chemin):
    with open(chemin, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            psup.setdefault(r["cod_aff_form"], r)
fiches = {}
for fid, ident, typ, tl, fil, app, dom in con.execute(
        "SELECT id, identifiant_source, type, type_libelle, filiere, apprentissage, domaine FROM formation "
        "WHERE espace IN ('psup', 'psup_app')"):
    r = psup.get(ident)
    if r and norme(r.get("form_lib_voe_acc")) == "CERTIFICAT DE SPECIALISATION":
        fiches[fid] = {"filiere": fil, "type": typ, "type_libelle": tl, "apprentissage": app, "domaine": dom,
                       "principal": "+".join(sorted(principal.get(fid, ()))), "avec_metier": fid in avec_metier,
                       "releve_de": releve.get(fid, [])}
out["cs_toutes_filieres"] = sorted(([*k, n] for k, n in Counter(
    (f["principal"], f["filiere"]) for f in fiches.values()).items()), key=lambda r: (r[0], -r[2]))
info = {fid: f for fid, f in fiches.items() if "info" in f["principal"].split("+")}
out["cs_info"] = sorted([*k, n] for k, n in Counter(
    (f["filiere"], f["apprentissage"], f["type"], f["type_libelle"], f["domaine"], f["avec_metier"],
     "+".join(f["releve_de"]) or "aucun releve_de") for f in info.values()).items())
out["cs_info_total"] = len(info)

s = Sources.charger()
par_lib = defaultdict(list)
for fo, lib in s.for_libelle.items():
    par_lib[norme(lib)].append(fo)
for_cs = {fil: par_lib.get(norme("CS " + fil), []) for fil in sorted({f["filiere"] for f in info.values()})}
out["for_par_filiere"] = for_cs

actions = defaultdict(lambda: {"actions": 0, "type": set(), "nature": set(), "niveau_sortie": set(), "duree": set()})
with open(SOURCES["onisep_ideo_actions_es"].chemin, encoding="utf-8-sig", newline="") as fh:
    for r in csv.DictReader(fh, delimiter=";"):
        m = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"] or "")
        if m and any(m.group(0) in v for v in for_cs.values()):
            a = actions[m.group(0)]
            a["actions"] += 1
            a["type"].add(r["FOR type"])
            a["nature"].add(r["FOR nature du certificat"])
            a["niveau_sortie"].add(r["FOR niveau de sortie"])
            a["duree"].add(r["AF durée cycle standard"])
out["ideo_actions_par_for"] = {fo: {k: sorted(v) if isinstance(v, set) else v for k, v in a.items()}
                               for fo, a in sorted(actions.items())}

fb = fiches_brutes()
en_base = {r[0]: r[1] for r in con.execute("SELECT noeud_id, attributs_json FROM noeud WHERE type_noeud = 'metier'")}
lisibles = {r[0] for r in con.execute("SELECT DISTINCT metier FROM metier_lu")}
mets = {}
for fil, fos in for_cs.items():
    for fo in fos:
        for met, x in sorted(fb.items()):
            if any(f["id"] == fo for f in x["formations_min_requise"]):
                attrs = json.loads(en_base.get(f"met:{met}") or "null") or {}
                mets.setdefault(fo, []).append({
                    "metier": met, "nom": x["nom_metier"], "noeud_en_base": f"met:{met}" in en_base,
                    "lisible": f"met:{met}" in lisibles,
                    "niveau_acces": (attrs.get("niveau_acces") or x.get("niveau_acces_min") or {}).get("libelle")})
out["metiers_par_for"] = mets
decides = defaultdict(list)
with open("data/reference/metiers/liens_metiers_decides.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter=";"):
        decides[r["metier"]].append((r["mention_noeud"], r["statut"], r["message"]))
out["decisions_existantes_sur_ces_metiers"] = {
    m["metier"]: decides.get(f"met:{m['metier']}", []) for v in mets.values() for m in v}

# ── B17 ────────────────────────────────────────────────────────────────────────────────────────────────────────────
ciel = {}
for fid, fil, app, uai in con.execute(
        "SELECT id, filiere, apprentissage, uai FROM formation WHERE filiere LIKE 'Cybersécurité, Informatique et réseaux%'"):
    ciel[fid] = {"option": "A" if "Option A" in fil else "B", "apprentissage": app, "uai": uai}
ins = {}
for fid, dispositif, t6, t12, tp in con.execute(
        "SELECT id, dispositif, taux_emploi_6m, taux_emploi_12m, taux_poursuite_etudes FROM insertion_lue"):
    ins[fid] = f"{dispositif}, " + ("avec un taux" if any(v is not None for v in (t6, t12, tp)) else "sans taux")
out["ciel_fiches"] = sorted([*k, n] for k, n in Counter(
    (c["option"], c["apprentissage"], ins.get(fid)) for fid, c in ciel.items()).items())

lignes = defaultdict(list)
with open(SOURCES["inserjeunes_bts"].chemin, encoding="utf-8-sig", newline="") as fh:
    for r in csv.DictReader(fh, delimiter=";"):
        if r["annee"] != INSERJEUNES_ANNEE:
            continue
        lib = norme(r["libelle_formation"])
        for nom, pre in (("SN", "SYSTEMES NUMERIQUES OPTION "), ("CIEL", "CYBERSECURITE INFORMATIQUE ET RESEAUX")):
            if lib.startswith(pre):
                opt = re.search(r"OPTION ([AB])\b", lib)
                lignes[(nom, opt.group(1) if opt else "?")].append(r)
taux = ("taux_emploi_6_mois", "taux_emploi_12_mois", "taux_poursuite_etudes")
out["inserjeunes_lignes"] = {f"{k[0]} option {k[1]}": {
    "lignes": len(v), "avec_un_taux": sum(1 for r in v if any((r.get(t) or "").strip() for t in taux)),
    "avec_taux_emploi_6_mois": sum(1 for r in v if (r.get("taux_emploi_6_mois") or "").strip()),
    "libelles": sorted({r["libelle_formation"] for r in v})} for k, v in sorted(lignes.items())}
sn_par_uai = defaultdict(lambda: defaultdict(list))
for (nom, opt), v in lignes.items():
    if nom == "SN":
        for r in v:
            sn_par_uai[r["uai"]][opt].append(r)
rapproche = Counter()
for c in ciel.values():
    if c["apprentissage"]:
        rapproche[(c["option"], "apprentissage : jeu CFA absent de la base")] += 1
        continue
    meme = sn_par_uai.get(c["uai"], {}).get(c["option"], [])
    autre = sn_par_uai.get(c["uai"], {}).get("B" if c["option"] == "A" else "A", [])
    if meme and any(any((r.get(t) or "").strip() for t in taux) for r in meme):
        etat = "SN même option, avec un taux"
    elif meme:
        etat = "SN même option, aucun taux diffusé"
    elif autre:
        etat = "SN de l'autre option seulement"
    else:
        etat = "aucune ligne SN dans ce lycée"
    rapproche[(c["option"], etat)] += 1
out["ciel_rapprochement_sn"] = sorted([*k, n] for k, n in rapproche.items())

txt = json.dumps(out, ensure_ascii=False, indent=1)
if len(sys.argv) > 2:
    open(sys.argv[2], "w", encoding="utf-8").write(txt + "\n")
print(txt)
