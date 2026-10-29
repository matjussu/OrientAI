"""B298 : en voie (b), le nom écrit une fois par bloc au lieu de chaque proposition laisserait-il passer des paires
fausses ? B292 (29/10) : en v9, « un nom par bloc » en acceptait 11,0 % en silence. En (b), une paire fausse (le jeton de
X posé sur le nombre de Y) ne passe en silence que si la valeur de X concorde avec le nombre écrit pour Y.
Mesure, sur les tours réels de l'éclaireur du 29/10 : pour chaque paire posée et concordante (formation X, notion, année,
nombre écrit), chaque autre formation Y rendue dans la conversation qui a une valeur de la même notion et de la même année
est un échange possible ; il est SILENCIEUX si cette valeur concorde aussi avec le nombre écrit (tolérance de
`pose_jetons`). 0 USD, sans la base.
Usage : .venv/bin/python docs/chiffres/mesures/rejeu_voie_b/falsification_nom_par_bloc.py
"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import pose_jetons as pj  # noqa: E402

D = RACINE / "results/multiversion/2026-10-29_eclaireur_voie_b"
rows = [json.loads(l) for l in (D / "v2rb__vertical.jsonl").open(encoding="utf-8")]
cumul: dict[str, list] = {}
paires = echanges = silencieux = paires_a_risque = 0
exemples = []
for x in rows:
    cumul.setdefault(x["id"], []).extend(v for o in x["trace"]["outils"] for v in (o.get("valeurs") or []))
    p = x["trace"].get("pose_jetons") or {}
    if not p.get("texte_v8"):
        continue
    valeurs = cumul[x["id"]]
    ids = x["trace"].get("ids_rendus_conversation") or []
    c = pj.controler(p["texte_v8"], p["sortie_modele"], valeurs, ids)
    for q in c["paires"]:
        if not q["concorde"]:
            continue
        m = ch.VALEUR.fullmatch(q["jeton"])
        id_x, d = m.group(1), ch.analyser(m.group(2))[0]
        vx, _, _ = ch.resoudre(id_x, d, valeurs)
        paires += 1
        risque = False
        for id_y in sorted({v["id"] for v in valeurs if v.get("id") != id_x and v.get("id") in ids}):
            cands = [v for v in valeurs if v.get("id") == id_y and v["cle"] == vx["cle"]]
            if not cands:
                continue
            vy = cands[0]
            echanges += 1
            tol = pj._tolerance(vy, q["dit"] != round(q["dit"]) or "sur" in q["ecrit"], q["ecrit"])
            if abs(q["dit"] - vy["valeur"]) <= tol:
                silencieux += 1
                risque = True
                if len(exemples) < 8:
                    exemples.append(f"{x['id']}.{x['turn']} {q['ecrit']!r} : {id_x} {vx['valeur']} / {id_y} {vy['valeur']} ({vx['cle']})")
        paires_a_risque += risque
out = {"paires_concordantes": paires, "echanges_possibles": echanges, "echanges_silencieux": silencieux,
       "part_echanges_silencieux": round(silencieux / echanges, 3) if echanges else None,
       "paires_avec_un_echange_silencieux": paires_a_risque,
       "part_paires_a_risque": round(paires_a_risque / paires, 3) if paires else None, "exemples": exemples}
(Path(__file__).parent / "resultat_nom_par_bloc.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False, indent=1))
