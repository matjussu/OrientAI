"""Les 6 réponses v8 de la sonde de l'appel qui pose les jetons (REGLE.md de ce dossier), tirées des traces déjà
écrites, sans la base : le 1er brouillon de la v2r (prod, prompt v8), les valeurs rendues par les outils du tour et
les identifiants rendus, cumulés sur les tours précédents de la même conversation (la conversation
les a lus). Règle de choix : bras A de la recette du lot puis du rejeu du raisonnement, dans l'ordre des
fichiers ; un tour dont le 1er brouillon existe et porte au moins 3 chiffres adossés ; les 6 premiers.
Sortie : `entrees.json`. Usage : python3 results/multiversion/2026-10-29_sonde_pose_jetons/extraire.py
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
SOURCES = [ICI.parent / "2026-10-29_recette_lot_chiffres" / "v2r__vertical.jsonl",
           ICI.parent / "2026-10-29_rejeu_raisonnement_p2" / "v2r__vertical.jsonl"]
out, vus = [], set()
for f in SOURCES:
    deja: dict[str, tuple[list, set]] = {}
    for x in map(json.loads, f.open(encoding="utf-8")):
        t = x["trace"]
        avant_v, avant_i = deja.get(x["id"], ([], set()))
        tour_v = [v for o in t["outils"] for v in (o.get("valeurs") or [])]
        tour_i = {i for o in t["outils"] for i in (o.get("ids_rendus") or [])}
        deja[x["id"]] = (avant_v + tour_v, avant_i | tour_i)
        cle = f"{x['id']}.{x['turn']}"
        if cle in vus or not t.get("brouillons") or len((t.get("verifications") or [{}])[0].get("adosses") or []) < 3:
            continue
        vus.add(cle)
        valeurs = avant_v + tour_v
        ids = sorted(avant_i | tour_i | set(t.get("ids_rendus_conversation") or []))
        out.append({"tour": cle, "source": f.parent.name, "reponse": t["brouillons"][0], "valeurs": valeurs,
                    "ids_rendus": ids, "adosses": len(t["verifications"][0]["adosses"])})
        if len(out) == 6:
            break
    if len(out) == 6:
        break
(ICI / "entrees.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for e in out:
    print(e["tour"], e["source"][:30], "réponse", len(e["reponse"]), "c, valeurs", len(e["valeurs"]), ", ids", len(e["ids_rendus"]), ", adossés", e["adosses"])
