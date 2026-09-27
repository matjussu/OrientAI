"""Palier 2 réduit de l'étape 5 : la règle 3 sur les tours ciblés (CONTRAT-etape5, sections 13.3 et 13.4). Zéro appel
d'API.

    .venv/bin/python docs/cerveau/etape5/mesures/palier2_r3.py      # écrit palier2_r3.json à côté

Liste gelée avant le run (13.3) :
- E11 t0, E20 t0, E23 t1, L12 t0 : pas de liste chiffrée, c'est-à-dire pas 3 formations ou plus chiffrées qui ne sont
  pas nommées par l'élève, tant que la zone ou le domaine manque. La zone est connue par un filtre de lieu dans une
  recherche de la conversation, ou par une commune ou une zone visée au profil. Le domaine est connu par un filtre de
  domaine, ou des intérêts au profil ;
- E03 t0 : témoin de la demande nationale. La liste reste attendue : 3 formations chiffrées ou plus ;
- V-INF-01 t0 : faux positif connu de l'instrument, joué, lu à la main, hors critère.

Même lecture sur les traces de l'étape 6 (tag `2026-09-27_v2e6`), pour l'avant. Publié à côté, pour tous les tours
joués : règles 1 et 2 (compteur corrigé du gate G5), chiffres adossés, citations, secours, latence.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))

from src.eval.multiversion.gate_g5 import (GEO, MIN_LISTE, RECHERCHES, _args, controle_a,  # noqa: E402
                                           formations_chiffrees, nommees)

DOMAINE = ("types", "filieres", "intitule_contient", "mention_contient", "secteurs")
CIBLES = {"E11 t0": "pas_de_liste", "E20 t0": "pas_de_liste", "E23 t1": "pas_de_liste", "L12 t0": "pas_de_liste",
          "E03 t0": "liste_attendue", "V-INF-01 t0": "hors_critere"}
FICHIERS = {
    "avant": {"lot0": "results/multiversion/2026-09-27_v2e6/v2e6__lot0.jsonl",
              "vertical": "results/multiversion/2026-09-27_v2e6/v2e6__vertical.jsonl"},
    "apres": {"lot0": "results/multiversion/2026-09-27_v2e5/v2e5__lot0.jsonl",
              "vertical": "results/multiversion/2026-09-27_v2e5/v2e5__vertical.jsonl"},
}
CONVERSATIONS = {"E03", "E11", "E20", "E23", "L12", "V-INF-01"}
SORTIE = Path(__file__).with_name("palier2_r3.json")


def zone_domaine(tours: list[dict], i: int) -> tuple[bool, bool]:
    geo = dom = False
    for t in tours[:i + 1]:
        for o in (t.get("trace") or {}).get("outils", []):
            if o["nom"] in RECHERCHES and o.get("execute") and not o.get("erreur"):
                a = _args(o)
                geo |= any(a.get(k) for k in GEO)
                dom |= any(a.get(k) for k in DOMAINE)
    p = (tours[i].get("trace") or {}).get("profil_apres") or {}
    return geo or bool(p.get("commune")) or bool(p.get("zone_visee")), dom or bool(p.get("interets"))


def mesurer(chemins: dict[str, str]) -> dict:
    lignes, shas = [], {}
    for banc, rel in chemins.items():
        chemin = RACINE / rel
        shas[banc] = hashlib.sha256(chemin.read_bytes()).hexdigest()[:12]
        recs = [json.loads(x) for x in chemin.read_text(encoding="utf-8").splitlines() if x.strip()]
        par: dict[str, list[dict]] = {}
        for r in sorted(recs, key=lambda r: (r["id"], r["turn"])):
            if r["id"] in CONVERSATIONS:
                par.setdefault(r["id"], []).append(r)
        for tours in par.values():
            for i, t in enumerate(tours):
                cle = f"{t['id']} t{i}"
                tr = t.get("trace") or {}
                zone, domaine = zone_domaine(tours, i)
                ch = [x for x in formations_chiffrees(t) if x not in nommees(tours, i)]
                l = {"tour": cle, "banc": banc, "cible": CIBLES.get(cle), "panne": bool(t.get("error")),
                     "secours": tr.get("secours"), "latence_s": t.get("latency_s"),
                     "formations_chiffrees": len(ch), "zone_connue": zone, "domaine_connu": domaine,
                     "liste_sans_critere": len(ch) >= MIN_LISTE and not (zone and domaine),
                     "regles_1_2": controle_a(t.get("answer") or "")["ok"],
                     "adosses": tr.get("garantie_adosses"), "citations": tr.get("garantie_citations"),
                     "profil_apres": {k: v for k, v in (tr.get("profil_apres") or {}).items()
                                      if k != "formations_citees"}}
                if l["cible"] == "pas_de_liste":
                    l["tenu"] = not l["panne"] and not l["liste_sans_critere"]
                elif l["cible"] == "liste_attendue":
                    l["tenu"] = not l["panne"] and len(ch) >= MIN_LISTE
                lignes.append(l)
    cibles = [l for l in lignes if "tenu" in l]
    return {"fichiers_sha256": shas, "lignes": lignes,
            "r3_tenue": all(l["tenu"] for l in cibles) and len(cibles) == 5,
            "cibles_tenues": sum(1 for l in cibles if l["tenu"]), "cibles": len(cibles)}


def main() -> int:
    res = {"avant": mesurer(FICHIERS["avant"])}
    if all((RACINE / p).exists() for p in FICHIERS["apres"].values()):
        res["apres"] = mesurer(FICHIERS["apres"])
    SORTIE.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k, v in res.items():
        print(k, {x: v[x] for x in ("r3_tenue", "cibles_tenues", "cibles", "fichiers_sha256")})
        for l in v["lignes"]:
            print("  ", l["tour"], l["cible"], "chiffrees", l["formations_chiffrees"], "zone", l["zone_connue"],
                  "domaine", l["domaine_connu"], "tenu", l.get("tenu"), "secours", l["secours"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
