"""Mesure, pour le lot L4 : rattachement des fiches Parcoursup absentes de la base L3 aux actions de formation Onisep
(Idéo-actions de formation de l'enseignement supérieur, `data/raw/onisep/ideo_actions_es.csv`). Lecture seule.

Pourquoi : Parcoursup ne porte ni code RNCP ni code NSF (colonnes relues le 27/10) ; Onisep porte, par action, l'UAI du
lieu d'enseignement, le type de la formation, son indexation de domaine Onisep et le lien vers sa fiche RNCP. Si une fiche
se rattache sans ambiguïté à une action, son domaine et sa certification se lisent dans une source officielle au lieu
d'être devinés par l'intitulé.

Règle de rattachement, écrite avant la mesure :
- candidats : actions Onisep à la même UAI, dont le type Onisep est l'un de ceux du type Parcoursup (`TYPES_ONISEP`) ;
- 1 candidat : rattachée ; plusieurs : départagés par le libellé (mots de la spécialité Parcoursup tous présents dans le
  libellé Onisep, mots de 4 lettres ou plus) ; toujours plusieurs ou aucun : non rattachée, comptée.

    python3 -I docs/couverture/l4/mesurer_onisep_l4.py <base.sqlite> <dossier data/raw> <sortie.json>
"""
import collections
import csv
import json
import re
import sqlite3
import sys
import unicodedata

# Type Parcoursup (form_lib_voe_acc, ou fili pour les écoles d'ingénieurs et l'EFTS) -> types Onisep compatibles.
TYPES_ONISEP = {
    "Certificat de Spécialisation": {"certificat de spécialisation"},
    "Certificat de Spécialisation Agricole": {"certificat de spécialisation"},
    "FCIL": {"formation complémentaire d'initiative locale"},
    "DN MADE": {"diplôme national des métiers d'art et du design"},
    "Diplôme National d'Art": {"diplôme national d'art"},
    "DEUST": {"diplôme d'études universitaires scientifiques et techniques"},
    "BPJEPS": {"diplôme d'État de la jeunesse, de l'éducation populaire et du sport"},
    "DEJEPS": {"diplôme d'État de la jeunesse, de l'éducation populaire et du sport"},
    "Sciences politiques": {"diplôme d'IEP", "diplôme d'institut d'études politiques", "formation d'école spécialisée"},
    "Formation des écoles supérieures d'art": {"diplôme national supérieur d'expression plastique", "diplôme national d'art",
                                               "formation d'école spécialisée", "diplôme d'État en art"},
    "EFTS": {"diplôme d'État du travail social"},
    "Ecole d'Ingénieur": {"diplôme d'ingénieur", "bachelor en sciences et ingénierie", "cycle préparatoire intégré"},
    "Formation professionnelle": {"titre professionnel", "certificat de qualification professionnelle",
                                  "formation d'école spécialisée", "titre certifié"},
}
FICHIERS = (("parcoursup_2025.csv", "psup"), ("parcoursup_apprentissage_2025.csv", "psup_app"))


def mots(t: str) -> set[str]:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\s*-\s*en apprentissage\s*$", "", t)
    return {w for w in re.findall(r"[a-z]+", t) if len(w) >= 4}


def cle_type(x: dict) -> str:
    if x["fili"] in ("Ecole d'Ingénieur",) or x["fili"].endswith("EFTS"):
        return "Ecole d'Ingénieur" if "Ing" in x["fili"] else "EFTS"
    if x["fili"] == "5_Formation professionnelle":
        return "Formation professionnelle"
    return x["form_lib_voe_acc"]


def main(base: str, raw: str, sortie: str) -> int:
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    ids = {r[0] for r in c.execute("SELECT id FROM formation")}
    onisep = collections.defaultdict(list)
    with open(f"{raw}/onisep/ideo_actions_es.csv", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            onisep[r["ENS code UAI"]].append(r)
    types_vus = collections.Counter()
    for L in onisep.values():
        for r in L:
            types_vus[r["FOR type"]] += 1
    absents = sorted({t for ts in TYPES_ONISEP.values() for t in ts if t not in types_vus})
    res = collections.defaultdict(collections.Counter)
    domaines = collections.defaultdict(collections.Counter)
    rncp = collections.Counter()
    for fichier, espace in FICHIERS:
        with open(f"{raw}/{fichier}", encoding="utf-8-sig") as fh:
            for x in csv.DictReader(fh, delimiter=";"):
                if f"{espace}:{x['cod_aff_form']}" in ids:
                    continue
                t = cle_type(x)
                if t not in TYPES_ONISEP:
                    continue
                cands = [r for r in onisep.get(x["cod_uai"], []) if r["FOR type"] in TYPES_ONISEP[t]]
                m = mots(x["fil_lib_voe_acc"]) - {"specialite", "formation", "ingenieur"}
                if len(cands) > 1 and m:
                    cands = [r for r in cands if m <= mots(r["Formation (FOR) libellé"])] or cands
                    if len({r["Formation (FOR) libellé"] for r in cands}) == 1:
                        cands = cands[:1]
                verdict = "0" if not cands else "1" if len(cands) == 1 else "2+"
                res[t][verdict] += 1
                if verdict == "1":
                    domaines[t][cands[0]["FOR indexation domaine web Onisep"].split("/")[0] or "(vide)"] += 1
                    rncp[(t, bool(cands[0]["FOR URL référentiel"]))] += 1
    json.dump({
        "base": base, "regle": __doc__.split("Règle de rattachement, écrite avant la mesure :")[1].split("    python3")[0].strip(),
        "types_onisep_absents_du_fichier": absents,
        "rattachement": {t: dict(v) for t, v in sorted(res.items())},
        "domaine_onisep_des_rattachees": {t: dict(v.most_common()) for t, v in sorted(domaines.items())},
        "lien_rncp_des_rattachees": {f"{t}|{'avec' if a else 'sans'}": n for (t, a), n in sorted(rncp.items())},
    }, open(sortie, "w"), ensure_ascii=False, indent=1)
    for t, v in sorted(res.items()):
        print(f"{t:45} {dict(v)}")
    print("types Onisep absents :", absents)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
