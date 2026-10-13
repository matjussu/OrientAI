"""B72, effet du correctif PROPOSÉ, simulé en mémoire (aucun fichier du dépôt modifié) : une table fermée discipline ->
métier ajoutée comme lecture alternative dans termes(). Tableau d'accès avant/après, rejeu exact de V-SAN-06.0, et
appels archivés dont le résultat change.
usage : python -I alias_simule_b72.py <racine_depot> <base.sqlite> <appels.json>"""
import json
import sqlite3
import sys

racine, base, f_appels = sys.argv[1:4]
sys.path.insert(0, racine)
import src.v2.outils as ou  # noqa: E402

ALIAS = {"orthophonie": "orthophoniste", "ergotherapie": "ergotherapeute", "psychomotricite": "psychomotricien",
         "orthoptie": "orthoptiste", "podologie": "podologue", "audioprothese": "audioprothesiste",
         "radiologie": "electroradiologie", "infirmiers": "infirmier"}
o = ou.Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
CAS = [("%Orthophoniste%", "orthophonie"), ("%Ergoth_rapeute%", "ergothérapie"), ("%Psychomotricien%", "psychomotricité"),
       ("%Orthoptiste%", "orthoptie"), ("%P_dicure-Podologue%", "podologie"), ("%Audioproth_siste%", "audioprothèse"),
       ("%lectroradiologie%", "radiologie"), ("%Infirmier%", "soins infirmiers"), ("%Infirmier%", "infirmiers")]
pres = json.dumps({"commune": "Montpellier", "rayon_km": 150})
appels = json.load(open(f_appels, encoding="utf-8"))


def jouer(nom, args):
    r = o.executer(nom, args)
    assert r.erreur is None, r.erreur
    return r


def etat(tag):
    print("==", tag)
    for sql, mot in CAS:
        ids = {i for (i,) in con.execute("select id from formation where intitule like ?", (sql,))}
        r = jouer("chercher_formations", {"intitule_contient": mot})
        t = jouer("trouver_formation", {"texte": mot})
        print(f"  {mot:18s} ({len(ids):3d}) chercher {r.meta.get('nb_resultats'):4} trouvées dont {len(set(r.ids) & ids):2} "
              f"du diplôme ; trouver {len(set(t.ids) & ids):2} du diplôme")
    print("  V-SAN-06.0 rejeu exact :", jouer("chercher_formations", {"intitule_contient": "orthophonie", "pres_de": pres}).ids)
    res = {}
    for a in appels:
        r = o.executer(a["nom"], a["arguments"])
        res[json.dumps([a["nom"], a["arguments"]], sort_keys=True, ensure_ascii=False)] = None if r.erreur else set(r.ids)
    return res


avant = etat("code de main")
orig = ou.termes


def termes_alias(texte):
    out = orig(texte)
    for t in out:
        for lec in list(t):
            if len(lec) == 1 and lec[0] in ALIAS and [ALIAS[lec[0]]] not in t:
                t.append([ALIAS[lec[0]]])
    return out


ou.termes = termes_alias
apres = etat("alias simulés en mémoire")
chg = [k for k in avant if avant[k] != apres[k]]
print("appels archivés dont le résultat change :", len(chg), "sur", len(avant))
for k in chg:
    n, a = json.loads(k)
    print("  ", n, json.dumps(a, ensure_ascii=False)[:110], "| perdus", len((avant[k] or set()) - (apres[k] or set())),
          "gagnés", len((apres[k] or set()) - (avant[k] or set())))
