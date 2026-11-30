"""B763, temps 1 (ordre 2026-11-30-0816) : jeu de requêtes par nom de programme Parcoursup, ÉCRIT AVANT TOUTE RÈGLE.

    PYTHONPATH=. .venv/bin/python docs/couverture/b763/mesures/jeu.py docs/couverture/b763/mesures/jeu_programmes.json

Source des groupes : les 217 groupes homonymes « rien ici ne les distingue » hors masters de la base servie 6c6761484548
(code de Claire, `Outils._homonymes`, même clé que `ref/b733-construction-2026-11-29/comptes.py`). Un groupe est
« séparé » quand ses fiches portent au moins deux noms Parcoursup distincts dans la base neuve 9956b97769a3
(attendu : 194, soit 217 - 23 du rapport B733 ; le script le vérifie et s'arrête sinon).

Nom Parcoursup d'une fiche : `etablissement_parcoursup` puis `intitule_parcoursup`, coupés en segments sur un tiret
entouré d'au moins une espace (« Track- Campus » compris), après retrait de la parenthèse de lieu finale de
l'établissement (« (Lyon 7e Arrondissement - 69) », « (92) »).

Segment de programme : un segment autre que le premier de l'établissement (le nom de l'école) qui porte au moins un mot
(`normaliser`) absent des mots de recherche d'aujourd'hui de la fiche (`index[...]["mots"]` : intitulé,
établissement, filière, spécialité, type, communes). C'est ce que la recherche ne voit pas aujourd'hui.

Formes de requête (texte passé à `trouver_formation`, sans commune ni type) :
  A : le segment seul (« Global BBA ») ; cibles = les fiches de TOUTE la sélection dont le nom contient ce segment ;
  B : le nom de l'école (premier segment de l'établissement Parcoursup) suivi du segment ; cibles = les fiches du
      groupe dont le nom contient le segment ;
  fixe : les trois formes de l'ordre, telles qu'un élève les écrit (« emlyon Global BBA », « Global BBA »,
      « EDC International track »).

Critère de réussite, fixé ici avant toute mesure : au moins une cible dans les 5 premières lignes rendues (forme B et
fixe), dans les 10 premières (forme A, le segment seul pouvant appartenir à plusieurs écoles).

Classe d'un segment, fixée ici avant toute mesure : « programme » si sa phrase normalisée apparaît dans le nom
Parcoursup de 30 fiches au plus de toute la base neuve, « banal » au-delà (« Bac + 5 », « Campus de Paris »). Le
critère de réussite porte sur la classe « programme » ; la classe « banal » sert à voir les faux voisins.
"""
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from src.v2.outils import Outils, normaliser

SERVIE = Path.home() / "projets/clairiere/ref/v3b-construction-2026-11-19d/base_etape_c.sqlite"
NEUVE = Path.home() / "projets/clairiere/ref/b733-construction-2026-11-29/base_etape_c.sqlite"
SEUIL_BANAL = 30
LIEU = re.compile(r"\s*\((?:[^()]*-\s*)?(?:\d{2,3}|2A|2B)\)\s*$")
COUPE = re.compile(r"\s+-\s*|\s*-\s+")

FIXES = [("emlyon Global BBA", ["psup:26203", "psup:31992"], 5),
         ("Global BBA", ["psup:26203", "psup:31992"], 10),
         ("EDC International track", ["psup:31981"], 5)]


def segments(etab: str | None, intit: str | None) -> tuple[str, list[str]]:
    e = [s.strip() for s in COUPE.split(LIEU.sub("", etab or "")) if s.strip()]
    i = [s.strip() for s in COUPE.split(intit or "") if s.strip()]
    return (e[0] if e else ""), e[1:] + i


def main(sortie: str) -> None:
    x = Outils(chemin_base=str(SERVIE))
    h = x._homonymes
    groupes: dict = {}
    for i in h:
        f = x.par_id[i]
        groupes.setdefault((x._designation(i, f["intitule"]), f["etablissement"], f["commune"]), []).append(i)
    rien = [sorted(ids) for ids in groupes.values()
            if not h[ids[0]]["selectivite_differe"] and not h[ids[0]]["lieu_differe"]
            and x.par_id[ids[0]]["type"] != "master"]
    assert len(rien) == 217, len(rien)
    con = sqlite3.connect(f"file:{NEUVE}?mode=ro", uri=True)
    nom = {r[0]: (r[1], r[2]) for r in con.execute(
        "SELECT id, etablissement_parcoursup, intitule_parcoursup FROM formation")}
    separes = [ids for ids in rien if len({nom[i] for i in ids}) > 1]
    assert len(separes) == 194, len(separes)
    # fréquence de chaque phrase dans les noms Parcoursup de toute la base neuve
    noms_norm = [f" {normaliser(' '.join(filter(None, v)))} " for v in nom.values() if v[0] or v[1]]
    freq: dict[str, int] = {}

    def frequence(seg: str) -> int:
        n = normaliser(seg)
        if n not in freq:
            freq[n] = sum(1 for t in noms_norm if f" {n} " in t)
        return freq[n]

    def contient(i: str, seg: str) -> bool:
        return f" {normaliser(seg)} " in f" {normaliser(' '.join(filter(None, nom[i])))} "

    requetes: dict[tuple, dict] = {}
    for ids in separes:
        for i in ids:
            ecole, segs = segments(*nom[i])
            mots = x.par_id[i]["mots"]
            for s in segs:
                n = normaliser(s).split()
                if not n or not set(n) - mots:
                    continue
                c = "banal" if frequence(s) > SEUIL_BANAL else "programme"
                a = requetes.setdefault(("A", normaliser(s)), {"requete": s, "forme": "A", "cibles": set(),
                                                                "classe": c, "frequence": frequence(s),
                                                                "types": set(), "rang_max": 10})
                b = requetes.setdefault(("B", normaliser(f"{ecole} {s}")), {
                    "requete": f"{ecole} {s}", "forme": "B", "cibles": set(), "classe": c, "frequence": frequence(s),
                    "types": set(), "rang_max": 5})
                for q in (a, b):
                    q["types"].add(x.par_id[i]["type"])
                b["cibles"].update(j for j in ids if contient(j, s))
    for q in requetes.values():
        if q["forme"] == "A":
            q["cibles"] = {j for ids in separes for j in ids if contient(j, q["requete"])}
    jeu = [{**q, "cibles": sorted(q["cibles"]), "types": sorted(q["types"])} for q in requetes.values()]
    jeu += [{"requete": t, "forme": "fixe", "cibles": c, "classe": "programme", "frequence": None,
             "types": ["autre"], "rang_max": r} for t, c, r in FIXES]
    jeu.sort(key=lambda q: (q["forme"], q["classe"], q["requete"]))
    json.dump({"base_groupes": str(SERVIE), "base_noms": str(NEUVE), "groupes_separes": len(separes),
               "fiches_separees": sum(map(len, separes)),
               "types_des_groupes": dict(Counter(x.par_id[ids[0]]["type"] for ids in separes).most_common()),
               "seuil_banal": SEUIL_BANAL, "requetes": jeu}, open(sortie, "w"), ensure_ascii=False, indent=1)
    print(len(separes), "groupes séparés ;", len(jeu), "requêtes ;",
          dict(Counter((q["forme"], q["classe"]) for q in jeu)))


if __name__ == "__main__":
    main(sys.argv[1])
