"""Référence du lot PASS/LAS : ce que le cerveau v2 a répondu aux questions PASS, LAS ou MMOPK des bancs archivés.
Lecture seule, aucun modèle.

Population : les tours des bancs multiversion (`results/multiversion/**/*.jsonl`, une ligne par tour) et des bancs
récents (`results/**/*.json` avec `conversations[].tours[]`), dont la question nomme PASS, LAS, L.AS, MMOP(K), médecine,
maïeutique, sage-femme, odontologie, pharmacie ou kiné. Un tour distinct = (id, turn, version, empreinte de la réponse).
Pour chaque tour : version, outils appelés et leurs arguments, et sur la réponse des marqueurs (relevés, pas des
jugements ; relus à la main sur la dernière version de chaque question) :
- `reforme_2027` : la réponse parle de la réforme ou de 2027 ;
- `redoublement` : parle de redoublement ;
- `deux_chances` : « deux chances », « deux fois », « 2 candidatures » ;
- `chiffre_passage` : un pourcentage dans une phrase qui parle de passage, réussite ou admission en 2e année ;
- `capacites` : « places » avec médecine, pharmacie, MMOP ;
- `mineure` : parle de mineure ou majeure ; `las2` : LAS 2 ou L2 ; `kine` : kiné ou IFMK.

    python3 -I archives_pass_las.py <racine du dépôt> > archives_pass_las.json
"""
import collections, hashlib, json, pathlib, re, sys

racine = pathlib.Path(sys.argv[1])
Q = re.compile(r"\bPASS\b|\bL\.?AS\b|MMOP|m[ée]decin|ma[ïi]euti|sage-femme|odonto|dentaire|pharma|kin[ée]", re.I)
M = {
    "reforme_2027": r"r[ée]forme|2027",
    "redoublement": r"redoubl",
    "deux_chances": r"deux chances|deux fois|2 chances|deux candidatures|2 candidatures|deux tentatives",
    "chiffre_passage": r"(passage|r[ée]ussite|admis|admission|accèdent|accéder)[^.\n]{0,120}\d+(,\d+)? ?%|\d+(,\d+)? ?%[^.\n]{0,120}(passage|r[ée]ussite|admis|2e année|deuxième année)",
    "capacites": r"places[^.\n]{0,80}(m[ée]decine|pharmacie|MMOP|maïeutique|odontologie)|(m[ée]decine|pharmacie|MMOP)[^.\n]{0,80}places",
    "mineure": r"mineure|majeure",
    "las2": r"\bL\.?AS ?2\b|\bL2\b",
    "kine": r"kin[ée]|IFMK",
}


def marqueurs(rep):
    return {k: bool(re.search(v, rep, re.I)) for k, v in M.items()}


def appels_de(rec):
    # Bancs multiversion : les appels d'outils sont dans `trace.outils` (`appels` y porte les appels au modèle).
    out = []
    src = (rec.get("trace") or {}).get("outils") if isinstance(rec.get("trace"), dict) else None
    for a in src if src is not None else (rec.get("outils") or []):
        if isinstance(a, dict):
            out.append({"nom": a.get("nom") or a.get("name") or a.get("outil"),
                        "arguments": a.get("arguments") or a.get("args") or a.get("parametres"),
                        "texte": a.get("texte")})
    return out


tours, vus = [], set()
for f in sorted(racine.glob("results/multiversion/**/*.jsonl")):
    if "judge" in f.parts or "export" in str(f):
        continue
    for ligne in f.read_text(errors="replace").splitlines():
        try:
            r = json.loads(ligne)
        except Exception:
            continue
        q, rep = r.get("question") or "", r.get("answer") or ""
        if not isinstance(r, dict) or not Q.search(q) or not rep:
            continue
        cle = (r.get("id"), r.get("turn"), r.get("version"), hashlib.sha256(rep.encode()).hexdigest()[:12])
        if cle in vus:
            continue
        vus.add(cle)
        tours.append({"fichier": str(f.relative_to(racine)), "id": r.get("id"), "turn": r.get("turn"),
                      "version": r.get("version"), "question": q, "appels": appels_de(r),
                      "marqueurs": marqueurs(rep), "reponse": rep})
for f in sorted(racine.glob("results/**/*.json")):
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    if not isinstance(d, dict) or not isinstance(d.get("conversations"), list):
        continue
    for c in d["conversations"]:
        for i, t in enumerate(c.get("tours") or []):
            if not isinstance(t, dict):
                continue
            q, rep = t.get("question") or "", t.get("reponse_rendue") or t.get("reponse") or ""
            if not Q.search(q) or not rep:
                continue
            cle = (c.get("conversation_id"), t.get("message"), d.get("version"), hashlib.sha256(rep.encode()).hexdigest()[:12])
            if cle in vus:
                continue
            vus.add(cle)
            tours.append({"fichier": str(f.relative_to(racine)), "id": c.get("conversation_id"), "turn": i,
                          "version": d.get("version"), "question": q, "appels": appels_de(t),
                          "marqueurs": marqueurs(rep), "reponse": rep})

ORDRE = ["v2", "v2c", "v2e4", "v2e5", "v2e6", "v2f", "v2g", "v2h", "v2i"]
rang = lambda v: ORDRE.index(v) if v in ORDRE else -1
derniere = {}
for t in tours:
    k = t["question"]
    if k not in derniere or rang(t["version"]) > rang(derniere[k]["version"]):
        derniere[k] = t
par_version = collections.Counter(t["version"] for t in tours)
dern = list(derniere.values())
resume = {
    "tours": len(tours), "par_version": dict(par_version), "questions_distinctes": len(derniere),
    "derniere_version_par_question": collections.Counter(t["version"] for t in dern),
    "sur_la_derniere_version": {k: sum(t["marqueurs"][k] for t in dern) for k in M},
    "outils_derniere_version": collections.Counter(a["nom"] for t in dern for a in t["appels"]),
}
json.dump({"resume": resume, "derniere_par_question": sorted(dern, key=lambda t: t["question"]), "tours": tours},
          sys.stdout, ensure_ascii=False, indent=1, default=dict)
