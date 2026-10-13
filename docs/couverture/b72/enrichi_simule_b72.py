"""B72 enrichissement, phase 1 : effet SIMULÉ EN MÉMOIRE (aucun fichier du dépôt modifié) d'un enrichissement des fiches
à l'indexation, consulté par la recherche par intitulé (pré-filtre de la base, garde `_garde_intitule`, mots de
`trouver_formation`). Variantes :
  A : tous les libellés Formacode du diplôme de la fiche (chaîne de chaine_b72.py) + développé du sigle IFSI ;
  B : seulement 6 Formacodes de discipline (liste blanche, chacun sourcé par la fiche RNCP du diplôme) + IFSI.
Mesures : tableau d'accès des 9 disciplines, sondes de faux voisins, rejeu exact de V-SAN-06.0, 435 appels archivés.
usage : python -I enrichi_simule_b72.py <racine_depot> <base.sqlite> <table_formacode.json> <appels.json> <sortie.json>"""
import json
import sqlite3
import sys

racine, base, f_table, f_appels, f_sortie = sys.argv[1:6]
sys.path.insert(0, racine)
import src.base_c.outils as bco  # noqa: E402
import src.v2.outils as ou  # noqa: E402

TABLE = json.load(open(f_table, encoding="utf-8"))
IFSI = "institut de formation en soins infirmiers"          # développé du sigle de filière Parcoursup « IFSI »
BLANCHE = {"43480", "43491", "43470", "43405", "43493", "43495"}
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
TYPE = dict(con.execute("SELECT id, type FROM formation"))


def enrichissement(variante: str) -> dict[str, str]:
    out = {}
    for fid in TYPE:
        mots = []
        for x in TABLE.get(fid, {}).get("formacode", []):
            code, lib = x.split(" ", 1)
            if variante == "A" or code in BLANCHE:
                mots.append(lib)
        if TYPE[fid] == "ifsi":
            mots.append(IFSI)
        if mots:
            out[fid] = " ".join(mots)
    return out


o = ou.Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
MOTS0 = {f["id"]: set(f["mots"]) for f in o.index}
orig_chercher, orig_garde = bco.chercher_formations, ou.Outils._garde_intitule
E: dict[str, str] = {}


def chercher_enrichi(b, *, intitule_contient=None, **kw):
    if not intitule_contient:
        return orig_chercher(b, **kw)
    r = orig_chercher(b, **kw)
    motif = bco.cle_nom(intitule_contient)
    r["resultats"] = [x for x in r["resultats"]
                      if motif in bco.cle_nom(f"{x.get('intitule') or ''} {E.get(x['id'], '')}")]
    r["filtres_appliques"]["intitule_contient"] = intitule_contient
    return r


def garde_enrichie(self, id_, ts):
    t = self.par_id[id_]["intitule_norm"] + " " + ou.normaliser(E.get(id_, ""))
    return all(any(ou._contient(t, " ".join(lec)) for lec in terme) for terme in ts)


def activer(variante):
    global E
    E = {} if variante == "main" else enrichissement(variante)
    for f in o.index:
        f["mots"] = MOTS0[f["id"]] | set(ou.normaliser(E.get(f["id"], "")).split())
    bco.chercher_formations = orig_chercher if variante == "main" else chercher_enrichi
    ou.Outils._garde_intitule = orig_garde if variante == "main" else garde_enrichie


def jouer(nom, args):
    r = o.executer(nom, args)
    assert r.erreur is None, (nom, args, r.erreur)
    return r


CAS = [("%Orthophoniste%", "orthophonie"), ("%Ergoth_rapeute%", "ergothérapie"), ("%Psychomotricien%", "psychomotricité"),
       ("%Orthoptiste%", "orthoptie"), ("%P_dicure-Podologue%", "podologie"), ("%Audioproth_siste%", "audioprothèse"),
       ("%lectroradiologie%", "radiologie"), ("%Infirmier%", "soins infirmiers"), ("%Infirmier%", "infirmiers")]
SONDES = ["psychologie", "psychologie cognitive", "santé", "prévention", "encadrement", "imagerie médicale",
          "analyse médicale", "licence santé", "mathématiques", "informatique"]
pres = json.dumps({"commune": "Montpellier", "rayon_km": 150})
appels = json.load(open(f_appels, encoding="utf-8"))
res = {}
for v in ("main", "A", "B"):
    activer(v)
    print(f"== variante {v} : {len(E)} fiches enrichies")
    for sql, mot in CAS:
        ids = {i for (i,) in con.execute("SELECT id FROM formation WHERE intitule LIKE ?", (sql,))}
        r, t = jouer("chercher_formations", {"intitule_contient": mot}), jouer("trouver_formation", {"texte": mot})
        print(f"  {mot:18s} ({len(ids):3d}) chercher {r.meta.get('nb_resultats'):4} trouvées dont {len(set(r.ids) & ids):2} "
              f"rendues du diplôme ; trouver {len(set(t.ids) & ids):2}")
    for s in SONDES:
        r = jouer("chercher_formations", {"intitule_contient": s})
        print(f"  sonde {s!r:24s} trouvées {r.meta.get('nb_resultats')}")
    print("  V-SAN-06.0 rejeu exact :", jouer("chercher_formations", {"intitule_contient": "orthophonie", "pres_de": pres}).ids)
    res[v] = {}
    for a in appels:
        r = o.executer(a["nom"], a["arguments"])
        res[v][json.dumps([a["nom"], a["arguments"]], sort_keys=True, ensure_ascii=False)] = \
            None if r.erreur else {"ids": list(r.ids), "nb": r.meta.get("nb_resultats", r.meta.get("nb_candidats"))}
activer("main")
nom = dict(con.execute("SELECT id, intitule FROM formation"))
bilan = {}
for v in ("A", "B"):
    chg = []
    for k, avant in res["main"].items():
        apres = res[v][k]
        if avant != apres:
            a0, a1 = set((avant or {}).get("ids", [])), set((apres or {}).get("ids", []))
            chg.append({"appel": json.loads(k), "gagnees": sorted(a1 - a0), "perdues": sorted(a0 - a1),
                        "nb_avant": (avant or {}).get("nb"), "nb_apres": (apres or {}).get("nb"),
                        "intitules_gagnes": sorted({nom[i] for i in a1 - a0}),
                        "intitules_perdus": sorted({nom[i] for i in a0 - a1})})
    bilan[v] = chg
    print(f"== {v} : appels archivés qui changent {len(chg)} sur {len(res['main'])} ; avec perte {sum(bool(c['perdues']) for c in chg)} ;"
          f" fiches gagnées {sum(len(c['gagnees']) for c in chg)} ; perdues {sum(len(c['perdues']) for c in chg)}")
json.dump(bilan, open(f_sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
