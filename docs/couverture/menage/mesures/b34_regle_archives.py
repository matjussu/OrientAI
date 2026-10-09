"""B34, témoin d'archives du critère C10 : la règle étroite (`verificateur.comptes_non_adosses`) appliquée aux réponses
archivées (results/demo/**/reponses_*.json, réponses distinctes), avec les sorties d'outils de leur tour. Aucun modèle.
Attendu (mesure du 09/10, b34_comptes_40aa.json) : le seul « plus de 50 » de C9 M1 p1, rien d'autre.

    python -I b34_regle_archives.py <racine_code> <sortie.json>
"""
import glob, json, sys
sys.path.insert(0, sys.argv[1])
from src.v2 import verificateur as vf
assert vf.__file__.startswith(sys.argv[1])
releves, vus = [], set()
for f in sorted(glob.glob("results/demo/**/reponses_*.json", recursive=True)):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        continue
    for c in d.get("conversations") or []:
        for t in c.get("tours") or []:
            rep = t.get("reponse") or ""
            if not rep or rep in vus:
                continue
            vus.add(rep)
            for x in vf.comptes_non_adosses(rep, [o.get("texte") or "" for o in t.get("outils") or []]):
                releves.append({"fichier": f, "conversation": c.get("id"), "message": t.get("message"),
                                "nombre": x["texte"].split()[0] + " " + x["texte"].split()[1] + " " + str(x["valeur"])
                                if x["texte"].lower().startswith(("plus de", "près de", "au moins")) else x["texte"],
                                "texte": x["texte"], "phrase": x["phrase"]})
v = {"code": vf.__file__.replace(sys.argv[1], "<racine>"), "reponses_lues": len(vus), "releves": releves}
json.dump(v, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(v["reponses_lues"], [(r["texte"], r["fichier"].split("/")[2], r["conversation"], r["message"]) for r in releves])
