"""M3 (B26) : la ligne « Certificats de spécialisation : N fiche(s) de la filière ... » a-t-elle un effet sur les
réponses ? Aucun modèle. Parcourt results/demo/**/reponses_*.json : pour chaque tour dont une sortie d'outil porte la
ligne, la réponse nomme-t-elle un certificat de spécialisation (« certificat de spécialisation », « CS »), et le tour
suivant de l'outil cherche-t-il en `cs` ?

    python -I m3_effet.py <sortie.json>
"""
import glob, json, re, sys
LIGNE = "Certificats de spécialisation :"
CS = re.compile(r"certificats? de sp[ée]cialisation|\bCS\b", re.I)
lignes, vus = [], set()
for f in sorted(glob.glob("results/demo/**/reponses_*.json", recursive=True)):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        continue
    for c in d.get("conversations") or []:
        for t in c.get("tours") or []:
            outils = t.get("outils") or []
            i = next((k for k, o in enumerate(outils) if LIGNE in (o.get("texte") or "")), None)
            if i is None or (t.get("reponse") or "") in vus:
                continue
            vus.add(t.get("reponse") or "")
            apres = [o for o in outils[i + 1:] if "cs" in ((o.get("arguments") or {}).get("types") or [])]
            lignes.append({"fichier": f, "conversation": c.get("id"), "message": t.get("message"),
                           "question": t.get("question"), "appel": outils[i].get("arguments"),
                           "reponse_nomme_cs": bool(CS.search(t.get("reponse") or "")),
                           "question_nomme_cs": bool(CS.search(t.get("question") or "")),
                           "appel_cs_ensuite": bool(apres)})
v = {"tours_avec_ligne_m3": len(lignes), "reponse_nomme_cs": sum(l["reponse_nomme_cs"] for l in lignes),
     "dont_question_ne_nomme_pas_cs": sum(l["reponse_nomme_cs"] and not l["question_nomme_cs"] for l in lignes),
     "appel_cs_ensuite": sum(l["appel_cs_ensuite"] for l in lignes), "lignes": lignes}
json.dump(v, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: x for k, x in v.items() if k != "lignes"})
for l in lignes:
    print(l["fichier"].split("/")[2], l["conversation"], l["message"], l["question_nomme_cs"], l["reponse_nomme_cs"],
          l["appel_cs_ensuite"], "|", (l["question"] or "")[:70])
