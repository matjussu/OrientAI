"""B35 (ordre 2026-10-09-1335) : combien de 2es brouillons portent une faute F2/F7 absente du 1er, sur les archives.

Lecture seule. Parcourt tous les JSON de `results/` dont les tours portent `verifications` (une entrée par brouillon),
dédoublonne les tours (conversation_id, message, empreinte de la réponse) et compte, parmi les tours réécrits
(2 brouillons) :
- les tours dont le 2e brouillon porte un relevé F2_metier ou F7_voie (F06_REECRIT) ;
- parmi eux, ceux où la faute est INTRODUITE : phrase relevée au 2e brouillon et non relevée, pour la même clé, au 1er ;
- ceux où la faute reste dans la réponse rendue (`verification_finale`), donc `garantie_metiers` fausse ;
- en regard, les tours dont le 1er brouillon porte F2/F7, et combien la portent encore au 2e (la réécriture qui marche).
Témoin du même instrument : le tour p2.Q1.1 du grand rebanc du lot ménage doit sortir (B35 lui-même).

Usage : python3 -I docs/couverture/prepas/mesures/mesure_b35.py <racine du dépôt> > sortie.json
"""
import hashlib
import json
import pathlib
import sys
from collections import Counter

F = ("F2_metier", "F7_voie")
racine = pathlib.Path(sys.argv[1])


def phrases(v, k):
    out = set()
    for x in (v or {}).get(k) or []:
        out.add(x["phrase"] if isinstance(x, dict) else x)
    return out


vus, lignes, au_1er, au_1er_reste = set(), [], 0, 0
par_version, reecrits_par_version, fichiers = Counter(), Counter(), 0
for f in sorted(racine.glob("results/**/*.json")):
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    if not isinstance(d, dict) or not isinstance(d.get("conversations"), list):
        continue
    garde = False
    for c in d["conversations"]:
        for t in c.get("tours") or []:
            if not isinstance(t, dict) or "verifications" not in t:
                continue
            garde = True
            cle = (c.get("conversation_id"), t.get("message"),
                   hashlib.sha256((t.get("reponse") or "").encode()).hexdigest()[:12])
            if cle in vus:
                continue
            vus.add(cle)
            version = d.get("version")
            par_version[version] += 1
            verifs = t.get("verifications") or []
            if len(verifs) < 2:
                continue
            reecrits_par_version[version] += 1
            v1, v2, vfin = verifs[0], verifs[1], t.get("verification_finale") or {}
            if any(phrases(v1, k) for k in F):       # témoin : la réécriture corrige-t-elle une F2/F7 du 1er ?
                au_1er += 1
                au_1er_reste += any(phrases(v2, k) for k in F)
            for k in F:
                p2 = phrases(v2, k)
                if not p2:
                    continue
                introduites = sorted(p2 - phrases(v1, k))
                lignes.append({
                    "fichier": str(f.relative_to(racine)), "version": version, "conversation": c.get("id"),
                    "conversation_id": c.get("conversation_id"), "message": t.get("message"), "cle": k,
                    "au_1er": len(phrases(v1, k)), "au_2e": len(p2), "introduites": introduites,
                    "rendue": bool(phrases(vfin, k)), "garantie_metiers": t.get("garantie_metiers"),
                    "declencheurs_1er": sorted(x for x, y in v1.items() if y),
                })
    fichiers += garde

tours_f = {(x["conversation_id"], x["message"]) for x in lignes}
intro = {(x["conversation_id"], x["message"]) for x in lignes if x["introduites"]}
intro_rendue = {(x["conversation_id"], x["message"]) for x in lignes if x["introduites"] and x["rendue"]}
temoin = any(x["conversation_id"] == "metiers-v06-v2i-p2-q1-ffc226b1e04f" and x["cle"] == "F7_voie"
             and x["introduites"] for x in lignes)
json.dump({
    "fichiers_lus": fichiers, "tours_distincts": dict(par_version), "tours_reecrits": dict(reecrits_par_version),
    "tours_f2f7_au_2e": len(tours_f), "tours_f2f7_introduite": len(intro),
    "tours_f2f7_introduite_et_rendue": len(intro_rendue), "temoin_p2_q1_1_trouve": temoin,
    "tours_f2f7_au_1er": au_1er, "dont_encore_au_2e": au_1er_reste, "detail": lignes,
}, sys.stdout, ensure_ascii=False, indent=1)
