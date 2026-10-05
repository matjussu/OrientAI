"""Métiers, phase A : mesures qui portent le contrat (ordre 2026-10-05-1505).

    ORIENTIA_DONNEES=~/projets/OrientIA .venv/bin/python docs/metiers/mesures/contrat.py

Lecture seule, 0 appel modèle, 0 réseau. Écrit `docs/metiers/mesures/contrat.json`, cité [Cn] par
`docs/metiers/CONTRAT-metiers.md`. Réutilise les lecteurs de `fil_maths.py` (même garde d'empreinte de la base).

- C1 les mentions du fil (rangement principal « maths », `releve_de` vers un diplôme national) et ce que la jointure
  exacte au libellé Idéo leur donne aujourd'hui (formation Idéo, métiers du cache du 14/06, fiche RNCP) ;
- C2 les masters MEEF du second degré à parcours de maths dans l'open data MonMaster, et leurs parcours mixtes ;
- C3 les bruts Onisep présents sur le disque (le cache des fiches métiers a-t-il son brut ?) ;
- C4 les codes ROME des métiers atteints par C1 (version déclarée par la source) ;
- C5 l'identité des sorties : ce que la couche métiers ne doit pas changer (comptes de référence).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import fil_maths as F  # noqa: E402

SORTIE = Path(__file__).with_suffix(".json")


def index_ideo():
    _, rows = F.lire_ideo()
    for_mention, for_ref = defaultdict(set), defaultdict(set)
    for r in rows:
        fo = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0)
        m = re.fullmatch(r"(licence|master) mention (.+)", r["Formation (FOR) libellé"].strip())
        if m and r["FOR type"] == m.group(1):
            for_mention[(m.group(1), F.norme(m.group(2)))].add(fo)
        if r["FOR URL référentiel"]:
            for_ref[fo].add(r["FOR URL référentiel"])
    return for_mention, for_ref


def metiers_par_for():
    out = defaultdict(list)
    for x in json.loads((F.DONNEES / "data/processed/ideo_fiches_metiers.json").read_text(encoding="utf-8")):
        for fo in x.get("formations_min_requise") or []:
            out[fo["id"]].append(x)
    return out


def c1(c) -> dict:
    principal = {i for i, d in F.fil(c).items() if "principal" in d["roles"]}
    fiches = defaultdict(set)
    regles = defaultdict(Counter)
    libelle = {}
    for de, vers, lib, val, regle in c.execute(
            "SELECT l.de, l.vers, n.libelle, i.valeur, l.regle_id FROM lien l JOIN noeud n ON n.noeud_id = l.vers "
            "JOIN identifiant i ON i.noeud_id = l.vers AND i.systeme = 'mention_officielle_norme' "
            "WHERE l.nature = 'releve_de' AND l.statut IN ('exact_code', 'valide') AND n.type_noeud = 'diplome_national'"):
        if de in principal:
            fiches[vers].add(de)
            regles[vers][regle] += 1
            libelle[vers] = (lib, val)
    for_mention, for_ref = index_ideo()
    met = metiers_par_for()
    mentions = []
    for dn in sorted(fiches, key=lambda k: (k.split(":")[1], -len(fiches[k]))):
        niv = dn.split(":")[1]
        fos = sorted(for_mention.get((niv, F.norme(libelle[dn][1])), set()))
        m = met.get(fos[0], []) if len(fos) == 1 else []
        mentions.append({"noeud": dn, "niveau": niv, "libelle": libelle[dn][0], "fiches": len(fiches[dn]),
                         "regles": dict(regles[dn]),
                         "FOR": fos, "metiers": sorted(x["nom_metier"] for x in m),
                         "metiers_MET": sorted(x["identifiant"] for x in m),
                         "rncp": sorted({n for fo in fos for u in for_ref.get(fo, ()) for n in re.findall(r"rncp/(\d+)", u)})})
    par_niveau = Counter(x["niveau"] for x in mentions)
    propres = [x for x in mentions if set(x["regles"]) - {"seconde_mention_double_licence"}]
    return {"mentions": len(mentions), "par_niveau": dict(par_niveau),
            "mentions_propres": len(propres), "propres_par_niveau": dict(Counter(x["niveau"] for x in propres)),
            "seulement_seconde_mention": [x["libelle"] for x in mentions if x not in propres],
            "propres_avec_une_FOR_et_rncp": dict(Counter(x["niveau"] for x in propres if len(x["FOR"]) == 1 and x["rncp"])),
            "propres_avec_metiers": dict(Counter(x["niveau"] for x in propres if x["metiers"])),
            "fiches_couvertes": sum(x["fiches"] for x in mentions),
            "mentions_sans_FOR": [x["libelle"] for x in mentions if not x["FOR"]],
            "mentions_FOR_sans_metier": [x["libelle"] for x in mentions if x["FOR"] and not x["metiers"]],
            "metiers_distincts": len({m for x in mentions for m in x["metiers_MET"]}),
            "detail": mentions}


def c2() -> dict:
    od = json.loads((F.DONNEES / "data/raw/monmaster_2025.json").read_text(encoding="utf-8"))
    meef = [x for x in od if "meef" in F.norme(x.get("mention")) and "2" in F.norme(x.get("mention"))]
    maths = [x for x in meef if re.search(r"\bmath", F.norme(x.get("parcours")))]
    parcours = Counter(x.get("parcours") for x in maths)
    autres_disciplines = re.compile(r"physique|chimie|sciences|informatique|svt|technolog|lettres|economie", re.I)
    mixtes = {p: n for p, n in parcours.items() if autres_disciplines.search(F.norme(p))}
    return {"meef_lignes": len(meef), "mentions_meef": dict(Counter(x.get("mention") for x in meef).most_common(5)),
            "secteurs_meef": dict(Counter(x.get("secteur_disci_lib") for x in meef).most_common(5)),
            "maths_lignes": len(maths), "maths_etablissements": len({x.get("eta_uai") for x in maths}),
            "maths_ifc_distincts": len({x.get("ifc") for x in maths}),
            "parcours_distincts": len(parcours), "parcours": dict(parcours.most_common()),
            "parcours_mixtes": mixtes, "parcours_maths_seules_lignes": sum(n for p, n in parcours.items() if p not in mixtes),
            "sessions": dict(Counter(x.get("session") for x in maths))}


def c3() -> dict:
    d = F.DONNEES
    return {"brut_fiches_metiers_xml": (d / "data/raw/data-gouv/datagouv_onisep_ideo_fiches_metiers.xml").exists(),
            "dossier_data_gouv": (d / "data/raw/data-gouv").exists(),
            "brut_ideo_actions": (d / "data/raw/onisep/ideo_actions_es.csv").exists(),
            "ideo_actions_sha256": F.sha(d / "data/raw/onisep/ideo_actions_es.csv"),
            "lecteur_du_cache": "src/collect/ideo_fiches.py (RAW_PATH data/raw/data-gouv/datagouv_onisep_ideo_fiches_metiers.xml)"}


def c4(m1: dict) -> dict:
    met = {x["identifiant"]: x for x in json.loads(
        (F.DONNEES / "data/processed/ideo_fiches_metiers.json").read_text(encoding="utf-8"))}
    ids = {m for x in m1["detail"] for m in x["metiers_MET"]}
    codes = Counter(len(met[i].get("codes_rome_v3") or []) for i in ids)
    return {"metiers": len(ids), "metiers_par_nombre_de_codes_rome_v3": dict(sorted(codes.items())),
            "codes_distincts": len({c for i in ids for c in met[i].get("codes_rome_v3") or []}),
            "niveau_acces": dict(sorted(Counter((met[i].get("niveau_acces_min") or {}).get("libelle") for i in ids).items())),
            "cles_d_une_fiche": sorted(next(iter(met.values())).keys())}


def c5(c) -> dict:
    return {"noeuds": dict(c.execute("SELECT type_noeud, count(*) FROM noeud GROUP BY 1").fetchall()),
            "liens": dict(c.execute("SELECT nature, count(*) FROM lien GROUP BY 1").fetchall()),
            "sources": c.execute("SELECT count(*) FROM source").fetchone()[0],
            "formations": c.execute("SELECT count(*) FROM formation").fetchone()[0]}


def main() -> None:
    out = {"M0": F.m0()}
    with F.con() as c:
        out["C1"] = c1(c)
        out["C2"] = c2()
        out["C3"] = c3()
        out["C4"] = c4(out["C1"])
        out["C5"] = c5(c)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE.relative_to(F.RACINE)}")


if __name__ == "__main__":
    main()
