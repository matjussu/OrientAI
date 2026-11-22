"""Lot A, demande a de Jarvis (21/11) : taille de la plus longue sortie de `suites` par voie, hors ligne, sur un code et
une base donnés : chaque fiche de la voie, la voie nommée, et la voie avec chaque banque de ses 2e années (ECG et ECT :
BCE, Ecricome). Jetons estimés au ratio de 3,24 caractères par jeton mesuré chez Scaleway le 26/10 (B473).
    python -I mesure_tailles.py <racine_code> <base.sqlite> <sortie.json>"""
import json, sqlite3, sys
racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402
from src.v2 import prepas as pp   # noqa: E402
o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_memoire(); o.activer_licence_pro(); o.activer_perimetre()
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
VOIES = ["MPSI", "MP2I", "PCSI", "PTSI", "TSI", "TPC", "BCPST", "TB", "ECG", "ECT"]
out = {}
for v in VOIES:
    fids = [r[0] for r in con.execute("select id from formation where type='cpge' and (filiere=? or filiere like ?)",
                                      (v, f"{v} - %"))]
    cas = [("fiche", {"id": f}) for f in fids] + [("voie", {"mention": v})]
    deux = (pp.CHAINE["arrete"]["voies"].get(v) or {}).get("deuxiemes_annees", [])
    banques = sorted({b["banque"] for f in deux for b in pp._banques(f)}) if deux else ["BCE", "Ecricome"]
    cas += [("concours", {"mention": v, "concours": b}) for b in banques]
    tailles = []
    for genre, a in cas:
        r = o.executer("suites", a)
        tailles.append((len(r.texte), genre, json.dumps(a, ensure_ascii=False), r.erreur))
    tailles.sort(reverse=True)
    out[v] = {"cas": len(cas), "fiches": len(fids), "max_car": tailles[0][0], "max_jetons_estimes": round(tailles[0][0] / 3.24),
              "max_cas": tailles[0][1:3], "max_fiche": max((t[0] for t in tailles if t[1] == "fiche"), default=None),
              "erreurs": sorted({t[3] for t in tailles if t[3]})}
    print(v, out[v])
json.dump(out, open(sortie, "w"), ensure_ascii=False, indent=1)
