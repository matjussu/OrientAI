"""Lecture de l'éclaireur P2 : par tour, les outils (et leurs erreurs), les garanties, les phrases retirées, la réponse
rendue. Lecture seule ; sortie dans lecture.txt de ce dossier."""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
d = json.loads((ICI / "reponses_eclaireur_p2_v2s.json").read_text(encoding="utf-8"))
out = [f"empreinte : {d['empreinte']}", f"coût facturé : {d['cout_total_usd']}"]
for c in d["conversations"]:
    for t in c["tours"]:
        out.append(f"\n===== {c['id']} | {t['question']}")
        out.append(f"erreur={t['erreur']} cout={t['cout_facture_usd']} latence={t['latence_s']} plafond={t['plafond_atteint']} "
                   f"garanties: adosses={t['garantie_adosses']} citations={t['garantie_citations']} suites={t['garantie_suites']} "
                   f"metiers={t['garantie_metiers']} c4={t['c4_declenche']} f06={t['f06_declenche']} "
                   f"retirees={len(t['phrases_retirees'] or [])}")
        for o in t["outils"] or []:
            err = o.get("erreur")
            out.append(f"  outil {o.get('nom')} {json.dumps(o.get('arguments'), ensure_ascii=False)[:160]}"
                       + (f" ERREUR={err}" if err else ""))
        for p in t["phrases_retirees"] or []:
            out.append(f"  RETIRÉE : {str(p)[:200]}")
        out.append("--- réponse rendue :")
        out.append(t["reponse_rendue"] or "")
(ICI / "lecture.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print(len("\n".join(out)))
