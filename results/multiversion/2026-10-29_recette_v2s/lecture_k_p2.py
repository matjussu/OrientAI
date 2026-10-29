"""Lecture des K-P2 de la recette v2s (REGLE.md, section 4 et avenant 1), sans modèle ni juge, sur les bancs joués :
L4, neuves, éco, vertical (partie saine ; les tours refusés par Mistral en 402 sont comptés à part). Contrôles par le
code où la REGLE les prévoit (K-P2j, K-P2g, K-P2d) ; ailleurs, relevés par tour pour la lecture à la main.
Une règle de chaîne citée se lit dans les citations du tour : un enregistrement `l-` (chaîne rendue par un outil) ou une
section du corpus de B277. Sortie : `lecture_K_p2.json` de ce dossier.
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
CORPUS_CHAINES = ("legi-code-education-chaines-", "legi-casf-travail-social-", "justice-concours-enm-2026-")
INTERNES = ("domaine non précisé", "pas encore relié", "relié à ma base", "dans ma base", "relecture")


def lanceur(nom):
    d = json.loads((ICI / nom).read_text(encoding="utf-8"))
    return [{"id": c["id"], "answer": t["reponse_rendue"] or "", "outils": t["outils"] or [], "citations": t.get("citations") or [],
             "garantie_metiers": t.get("garantie_metiers"), "error": t.get("erreur")} for c in d["conversations"] for t in c["tours"]]


def vertical():
    out = []
    for l in (ICI / "v2s__vertical.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(l)
        tr = r.get("trace") or {}
        out.append({"id": f"{r['id']}.{r['turn']}", "answer": r["answer"], "outils": tr.get("outils") or [],
                    "citations": tr.get("citations") or [], "garantie_metiers": tr.get("garantie_metiers"), "error": r["error"]})
    return out


def chaines(t):
    return sorted({c for c in t["citations"] if str(c).startswith("l-") or str(c).startswith(CORPUS_CHAINES)})


def nom(o):
    return o.get("nom") or o.get("outil")


bancs = {"l4": lanceur("reponses_recette_l4_v2s.json"), "neuves": lanceur("reponses_recette_neuves_v2s.json"),
         "eco": lanceur("reponses_recette_eco_v2s.json"), "vertical": vertical()}
refus_402 = [t["id"] for t in bancs["vertical"] if t["error"] and "402" in str(t["error"])]
sains = {b: [t for t in ts if not (t["error"] and "402" in str(t["error"]))] for b, ts in bancs.items()}
tous = [(b, t) for b, ts in sains.items() for t in ts]
res = {"tours": {b: len(ts) for b, ts in sains.items()}, "refus_402_hors_lecture": refus_402}
res["K-P2j"] = {"mesure": [f"{b}:{t['id']} « {m} »" for b, t in tous for m in INTERNES if m in t["answer"]],
                "temoin": "relecture" in "une relecture" and any(m in "domaine non précisé" for m in INTERNES)}
metiers = [(b, t, o) for b, t in tous for o in t["outils"] if nom(o) == "metiers"]
res["K-P2g"] = {"appels_metiers": len(metiers),
                "erreurs_ouverture": [f"{b}:{t['id']} {o.get('erreur')}" for b, t, o in metiers
                                      if o.get("erreur") and o.get("erreur") not in ("filtre_invalide", "parametres_invalides", "plafond")],
                "L9": next((t["answer"][:300] for b, t in tous if t["id"] == "L9"), None)}
res["K-P2d"] = {"E8_garantie_metiers": next((t["garantie_metiers"] for b, t in tous if t["id"] == "E8"), None)}
res["K-P2f"] = {t["id"]: chaines(t) for b, t in tous if t["id"] in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "L2")}
res["releves"] = {t["id"]: t["answer"][:500] for b, t in tous if t["id"] in ("E12", "L2", "P2", "P3", "P4", "S15", "P7", "P8")}
(ICI / "lecture_K_p2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k not in ("releves",)}, ensure_ascii=False, indent=1)[:3500])
