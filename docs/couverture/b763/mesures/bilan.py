"""B763, temps 1 : bilan des règles à partir des lignes brutes de `mesurer.py`.

    .venv/bin/python docs/couverture/b763/mesures/bilan.py <jeu_programmes> <jeu_temoin_bancs> <brut_bancs> \
        <jeu_temoin_tests> <brut_tests> <sortie.json>

Réussite d'une requête du jeu : critère fixé dans `jeu.py` (première cible au rang `rang_max` au plus).
Filtre : au moins une cible dans les lignes de `chercher_formations(intitule_contient=...)` (formes A et fixes).
Intrus : fiches hors cibles entrées dans les 5 premières lignes par rapport à R0.
Témoin : un appel « bouge » quand ses 5 (ou 10) premières lignes diffèrent de R0, ordre compris.
"""
import json
import sys
from collections import Counter
from pathlib import Path


def charger(d: str) -> dict:
    return {p.stem: json.load(open(p)) for p in Path(d).glob("*.json")}


def main(jp, jtb, bb, jtt, bt, sortie):
    prog = json.load(open(jp))["requetes"]
    tem = json.load(open(jtb))["appels"] + (json.load(open(jtt))["appels"] if jtt != "-" else [])
    brut_b, brut_t = charger(bb), (charger(bt) if bt != "-" else {})
    r0 = brut_b["R0"]
    t0 = r0["temoin"] + (brut_t["R0"]["temoin"] if brut_t else [])
    out = {}
    for nom, b in sorted(brut_b.items()):
        t = b["temoin"] + (brut_t[nom]["temoin"] if brut_t else [])
        par, intrus_ex = Counter(), []
        for q, r, a in zip(prog, b["programmes"], r0["programmes"]):
            k = f"{q['forme']}/{q['classe']}"
            rang = next((i + 1 for i, x in enumerate(r["top10"]) if x in q["cibles"]), None)
            par[f"{k}/n"] += 1
            par[f"{k}/ok"] += rang is not None and rang <= q["rang_max"]
            filtre = r.get("filtre", a.get("filtre"))
            if filtre is not None:
                par[f"{k}/filtre_ok"] += any(x in q["cibles"] for x in filtre)
            intrus = [x for x in r["top10"][:5] if x not in a["top10"][:5] and x not in q["cibles"]]
            par[f"{k}/intrus"] += len(intrus)
            if intrus and len(intrus_ex) < 40:
                intrus_ex.append({"requete": q["requete"], "forme": q["forme"], "intrus": intrus})
        bouge5 = [i for i, (x, y) in enumerate(zip(t, t0)) if x["top10"][:5] != y["top10"][:5]]
        bouge10 = [i for i, (x, y) in enumerate(zip(t, t0)) if x["top10"] != y["top10"]]
        out[nom] = {
            "fiches_touchees": b["fiches_touchees"], "mots_distincts": b["mots_distincts"],
            "programmes": dict(sorted(par.items())),
            "fixes": {q["requete"]: next((i + 1 for i, x in enumerate(r["top10"]) if x in q["cibles"]), None)
                      for q, r in zip(prog, b["programmes"]) if q["forme"] == "fixe"},
            "temoin_n": len(t), "temoin_bouge_top5": len(bouge5), "temoin_bouge_top10": len(bouge10),
            "temoin_detail": [{"appel": tem[i], "avant": t0[i]["top10"][:5], "apres": t[i]["top10"][:5]}
                              for i in bouge10],
            "intrus_exemples": intrus_ex,
        }
        p = out[nom]["programmes"]
        print(f"{nom:16} fiches {b['fiches_touchees']:6} | B prog {p.get('B/programme/ok', 0)}/{p.get('B/programme/n')}"
              f" | A prog {p.get('A/programme/ok', 0)}/{p.get('A/programme/n')}"
              f" filtre {p.get('A/programme/filtre_ok', '-')} | fixes {list(out[nom]['fixes'].values())}"
              f" | intrus B {p.get('B/programme/intrus', 0)} banal {p.get('A/banal/intrus', 0) + p.get('B/banal/intrus', 0)}"
              f" | témoin top5 {len(bouge5)}/{len(t)} top10 {len(bouge10)}")
    json.dump(out, open(sortie, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
