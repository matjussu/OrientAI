"""Critères K0 du lot insertion, lus sur une base CONSTRUITE (lecture seule, aucun réseau), contre la référence de prod.
K0-1 : les 62 fiches santé listées (perimetre_ids.json) ont une ligne du prédécesseur avec un taux, nommée prédécesseur ;
K0-2 : les 40 fiches en apprentissage listées ont une ligne CFA (10 avec un taux d'emploi, 30 la poursuite seule) ;
K0-3 : aucune fiche en apprentissage n'a de ligne de la voie scolaire ;
K0-4 : les licences simples des 3 mentions ont le chiffre national en portée nationale, le compte « sans taux » ne bouge pas ;
K0-7 : aucune double licence, aucun des 18 masters exclus par D8 n'a de national ;
neutralité : hors ces fiches, aucune fiche ne change d'état d'insertion (I) par rapport à la base de prod.
    python3 -I k0_base.py <base_lot> <base_prod> <perimetre_ids.json> <totaux_seuil5.json> <nationaux.json> > k0_<sha>.json"""
import hashlib, json, sqlite3, sys
from collections import Counter

LOT, PROD, PERIM, TOT, NAT = sys.argv[1:6]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
P = json.load(open(PERIM)); N = json.load(open(NAT))["detail"]

def lire(p):
    c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    cols = [d[0] for d in c.execute("select * from insertion_lue limit 1").description]
    ins = {}
    for r in c.execute("select * from insertion_lue"):
        ins.setdefault(r[0], []).append(dict(zip(cols, r)))
    nat = {}
    for i, ch, v, por in c.execute("select id, champ, valeur_num, portee from valeur_lue where champ like 'insertion_nationale_%'"):
        nat.setdefault(i, {})[ch] = (v, por)
    form = {r[0]: r[1:] for r in c.execute("select id, espace, type, intitule from formation")}
    return c, ins, nat, form

_, ins_p, nat_p, form = lire(PROD)
c, ins, nat, form_l = lire(LOT)
taux = lambda L: any(L2.get(k) is not None for L2 in L for k in L2 if k.startswith("taux_"))
emploi = lambda L: any(L2.get(k) is not None for L2 in L for k in ("taux_emploi_6m", "taux_emploi_12m"))
pred = lambda L: any(json.loads(x.get("perimetre_json") or "{}").get("predecesseur") for x in L)
res = {"base_lot": sha(LOT), "base_prod": sha(PROD)}
s62 = P["sante_62"]
res["K0-1"] = {"avec_taux_et_predecesseur": sum(taux(ins.get(i, [])) and pred(ins.get(i, [])) for i in s62), "attendu": 62}
a40 = P["app_40"]
res["K0-2"] = {"avec_ligne_CFA_taux": sum(taux(ins.get(i, [])) and all(x["source_id"] == "inserjeunes_cfa_bts" for x in ins.get(i, []))
                                          for i in a40),
               "dont_emploi": sum(emploi(ins.get(i, [])) for i in a40), "attendu": [40, 10]}
app = [i for i, f in form_l.items() if f[0] == "psup_app"]
res["K0-3"] = {"apprentissage_avec_ligne_scolaire": sum(any(x["source_id"] == "inserjeunes_bts" for x in ins.get(i, [])) for i in app),
               "apprentissage_avec_une_ligne": sum(bool(ins.get(i)) for i in app), "attendu": [0, 40]}
lic = [i for i in P["licences_163"]] + P["licences_I_17"]
res["K0-4"] = {"licences_simples_avec_national": sum(i in nat for i in lic),
               "portees": dict(Counter(p for i in lic for (_, p) in nat.get(i, {}).values())),
               "licences_163_toujours_sans_taux": sum(not taux(ins.get(i, [])) for i in P["licences_163"]), "attendu": [180, 163]}
doubles = [i for i, f in form_l.items() if f[1] == "licence" and "DOUBLE" in (f[2] or "").upper()]
d8 = [i for i, d in N.items() if d["cle"] in ("SCIENCE DES DONNEES", "CALCUL HAUTE PERFORMANCE SIMULATION") and form_l.get(i, ("",))[1] == "master"]
res["K0-7"] = {"doubles_avec_national": sum(i in nat for i in doubles), "doubles": len(doubles),
               "d8_avec_national": sum(i in nat for i in d8), "d8": len(d8), "attendu": [0, 0]}
attendus = set(s62) | set(a40)
change = [i for i in form if i in form_l and taux(ins_p.get(i, [])) != taux(ins.get(i, []))]
res["neutralite"] = {"fiches_dont_I_change": len(change), "hors_liste": sorted(set(change) - attendus)[:20],
                     "I_perdu": [i for i in change if taux(ins_p.get(i, []))][:20]}
res["national_par_type"] = dict(Counter(form_l[i][1] for i in nat))
res["fiches_avant_apres"] = [len(form), len(form_l)]
json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
