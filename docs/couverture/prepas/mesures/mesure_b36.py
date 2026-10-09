"""B36 (ordre 2026-10-09-1335) : combien de réponses archivées placent un certificat de spécialisation (CS) APRÈS un
BTS ou un BUT. Lecture seule.

Instrument : tours distincts de `results/**/*.json` (conversation_id, message, empreinte de la réponse rendue) ; une
réponse est candidate si une même ligne (puce ou paragraphe) porte à la fois un CS (« certificat de spécialisation »,
« CS » en mot isolé), un BTS ou un BUT, et un marqueur d'ordre (après, poursui-, puis, ensuite, complément-, compléter,
enchaîner, prolonger, spécialiser). Critère en substance (co-occurrence sur la ligne), pas en chaîne contiguë. Les
candidates sont ensuite relues une à une (colonne `lecture` du rapport), parce qu'une co-occurrence n'est pas une
affirmation d'ordre.
Témoin : E2 p1 du grand rebanc du lot ménage (« courte formation complémentaire après un BTS ou un BUT ») doit sortir.

Usage : python3 -I docs/couverture/prepas/mesures/mesure_b36.py <racine du dépôt> > sortie.json
"""
import hashlib
import json
import pathlib
import re
import sys
from collections import Counter

racine = pathlib.Path(sys.argv[1])
CS = re.compile(r"certificats? de sp[ée]cialisation|\bCS\b")
DIPLOME = re.compile(r"\bBTS\b|\bBUT\b")
ORDRE = re.compile(r"\bapr[èe]s\b|poursui|\bpuis\b|ensuite|compl[ée]ment|compl[ée]ter|encha[iî]n|prolong|sp[ée]cialis",
                   re.I)

vus, candidates, avec_cs, total = set(), [], 0, Counter()
for f in sorted(racine.glob("results/**/*.json")):
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    if not isinstance(d, dict) or not isinstance(d.get("conversations"), list):
        continue
    for c in d["conversations"]:
        for t in c.get("tours") or []:
            if not isinstance(t, dict):
                continue
            rep = t.get("reponse_rendue") or t.get("reponse") or ""
            if not rep:
                continue
            cle = (c.get("conversation_id"), t.get("message"), hashlib.sha256(rep.encode()).hexdigest()[:12])
            if cle in vus:
                continue
            vus.add(cle)
            total[d.get("version")] += 1
            if not CS.search(rep):
                continue
            avec_cs += 1
            lignes = [x for x in rep.split("\n") if CS.search(x) and DIPLOME.search(x) and ORDRE.search(x)]
            if lignes:
                candidates.append({"fichier": str(f.relative_to(racine)), "version": d.get("version"),
                                   "conversation": c.get("id"), "conversation_id": c.get("conversation_id"),
                                   "message": t.get("message"), "question": t.get("question"), "lignes": lignes})
temoin = any(x["fichier"].endswith("reponses_rebanc_menage_v2i_passe1.json") and x["conversation"] == "E2"
             for x in candidates)
json.dump({"tours_distincts": dict(total), "tours_avec_cs": avec_cs, "candidates": len(candidates),
           "temoin_e2_p1_trouve": temoin, "detail": candidates}, sys.stdout, ensure_ascii=False, indent=1)
