"""Référence du lot prépas : ce que le cerveau répond AUJOURD'HUI à la seule question de prépa des bancs archivés
(« Quels métiers avec une prépa MPSI ? », Q8). Lecture seule, aucun modèle.

Pour chaque tour distinct (conversation_id, message, empreinte de la réponse rendue) : outils appelés, et sur la réponse
rendue : 2e année nommée (MP, MPI, PSI), banques ou concours, métiers nommés (champ `metiers_nommes` de la trace, v2i),
métiers hors de la voie (« vétérinaire » : concours agro-véto, voie BCPST, pas MPSI), école nommée comme destination.

    python3 -I reference_q8.py <racine du dépôt> > reference_q8.json
"""
import hashlib, json, pathlib, re, sys

racine = pathlib.Path(sys.argv[1])
Q = re.compile(r"pr[ée]pa|MPSI|MP2I|CPGE|CUPGE|classe pr[ée]paratoire", re.I)
vus, rows = set(), []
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
            q, rep = t.get("question") or "", t.get("reponse_rendue") or t.get("reponse") or ""
            if not Q.search(q) or not rep:
                continue
            cle = (c.get("conversation_id"), t.get("message"), hashlib.sha256(rep.encode()).hexdigest()[:12])
            if cle in vus:
                continue
            vus.add(cle)
            outils = [o.get("nom") for o in t.get("outils") or []]
            rows.append({"fichier": str(f.relative_to(racine)), "version": d.get("version"), "question": q,
                         "outils": outils, "connaissance": "chercher_connaissance" in outils,
                         "deuxieme_annee": bool(re.search(r"\b(MP|MPI|PSI)\b", rep)),
                         "banques": bool(re.search(r"concours|banque", rep, re.I)),
                         "metiers_nommes": t.get("metiers_nommes"),
                         "veterinaire": bool(re.search(r"v[ée]t[ée]rinaire", rep, re.I)),
                         "garantie_metiers": t.get("garantie_metiers")})
v2i = [r for r in rows if r["version"] == "v2i"]
json.dump({"tours": len(rows), "questions": sorted({r["question"] for r in rows}),
           "v2i": {"tours": len(v2i), "connaissance": sum(r["connaissance"] for r in v2i),
                   "deuxieme_annee": sum(r["deuxieme_annee"] for r in v2i),
                   "banques": sum(r["banques"] for r in v2i),
                   "au_moins_un_metier": sum(bool(r["metiers_nommes"]) for r in v2i),
                   "veterinaire": sum(r["veterinaire"] for r in v2i),
                   "garantie_metiers_fausse": sum(r["garantie_metiers"] is False for r in v2i)},
           "detail": rows}, sys.stdout, ensure_ascii=False, indent=1)
