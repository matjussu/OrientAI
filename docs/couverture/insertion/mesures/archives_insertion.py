"""Référence du lot insertion : ce que le cerveau v2 a répondu sur le périmètre (BTS BM / DN, BTS info en apprentissage,
licences maths / info / MIASHS). Dérivé de docs/couverture/pass_las/mesures/archives_pass_las.py. Lecture seule, aucun modèle.
Retient un tour si (a) la question nomme le périmètre, ou (b) un appel d'outil porte un id du périmètre.
    python3 -I archives_insertion.py <racine du dépôt> <perimetre_ids.json> > archives_insertion.json"""
import collections, hashlib, json, pathlib, re, sys

racine = pathlib.Path(sys.argv[1])
IDS = {i: k for k, v in json.load(open(sys.argv[2])).items() for i in v}
Q = re.compile(r"di[ée]t[ée]ti|biologie m[ée]dicale|analyses? de biologie|\bSIO\b|\bCIEL\b|services informatiques aux organisations|"
               r"(alternance|apprentissage|apprenti).{0,60}(BTS|informatique|r[ée]seau|cyber)|(BTS|informatique|cyber).{0,60}(alternance|apprentissage)|"
               r"licence (de |en )?(maths?|math[ée]matiques|info|informatique|MIASHS)|\bMIASHS\b", re.I)
M = {
    "pourcentage_emploi": r"(emploi|insertion|travail|embauch)[^.\n]{0,100}\d+(,\d+)? ?%|\d+(,\d+)? ?%[^.\n]{0,100}(emploi|insertion|embauch)",
    "poursuite": r"poursui",
    "pas_de_chiffre": r"pas (de|d'un) (chiffre|taux|donn[ée]e)|non (disponible|publi|diffus)|n'est pas (publi|mesur|diffus)|ne (publie|diffuse) pas",
    "national": r"national|en France",
    "inserjeunes_insersup": r"inser ?jeunes|inser ?sup",
    "ancien_nom": r"analyses de biologie|BTS di[ée]t[ée]tique\b(?! et)|ancien",
}

def marqueurs(rep): return {k: bool(re.search(v, rep, re.I)) for k, v in M.items()}

def appels_de(rec):
    out = []
    src = (rec.get("trace") or {}).get("outils") if isinstance(rec.get("trace"), dict) else None
    for a in src if src is not None else (rec.get("outils") or []):
        if isinstance(a, dict):
            out.append({"nom": a.get("nom") or a.get("name") or a.get("outil"),
                        "arguments": a.get("arguments") or a.get("args") or a.get("parametres")})
    return out

def touche(appels):
    s = json.dumps([a["arguments"] for a in appels], ensure_ascii=False)
    return sorted({IDS[i] for i in re.findall(r"psup(?:_app)?:\d+", s) if i in IDS})

tours, vus = [], set()
def ajoute(f, ident, turn, version, q, rep, appels):
    t = touche(appels)
    if not rep or not (Q.search(q) or t): return
    cle = (ident, turn, version, hashlib.sha256(rep.encode()).hexdigest()[:12])
    if cle in vus: return
    vus.add(cle)
    tours.append({"fichier": str(f.relative_to(racine)), "id": ident, "turn": turn, "version": version, "question": q,
                  "groupes_touches": t, "question_nomme": bool(Q.search(q)), "appels": appels,
                  "marqueurs": marqueurs(rep), "reponse": rep})

for f in sorted(racine.glob("results/multiversion/**/*.jsonl")):
    if "judge" in f.parts or "export" in str(f): continue
    for ligne in f.read_text(errors="replace").splitlines():
        try: r = json.loads(ligne)
        except Exception: continue
        if isinstance(r, dict):
            ajoute(f, r.get("id"), r.get("turn"), r.get("version"), r.get("question") or "", r.get("answer") or "", appels_de(r))
for f in sorted(racine.glob("results/**/*.json")) + sorted(racine.glob("docs/couverture/**/*.json")):
    try: d = json.loads(f.read_text())
    except Exception: continue
    if not isinstance(d, dict) or not isinstance(d.get("conversations"), list): continue
    for c in d["conversations"]:
        for i, t in enumerate(c.get("tours") or []):
            if isinstance(t, dict):
                ajoute(f, c.get("conversation_id"), i, d.get("version"), t.get("question") or "",
                       t.get("reponse_rendue") or t.get("reponse") or "", appels_de(t))

ORDRE = ["v2", "v2c", "v2e4", "v2e5", "v2e6", "v2f", "v2g", "v2h", "v2i"]
rang = lambda v: ORDRE.index(v) if v in ORDRE else -1
derniere = {}
for t in tours:
    if t["question"] not in derniere or rang(t["version"]) > rang(derniere[t["question"]]["version"]): derniere[t["question"]] = t
dern = list(derniere.values())
resume = {"tours": len(tours), "par_version": dict(collections.Counter(t["version"] for t in tours)),
          "questions_distinctes": len(dern),
          "derniere_version_par_question": collections.Counter(t["version"] for t in dern),
          "groupes_touches_derniere": collections.Counter(g for t in dern for g in t["groupes_touches"]),
          "sur_la_derniere_version": {k: sum(t["marqueurs"][k] for t in dern) for k in M},
          "outils_derniere_version": collections.Counter(a["nom"] for t in dern for a in t["appels"])}
json.dump({"resume": resume, "derniere_par_question": sorted(dern, key=lambda t: t["question"]), "tours": tours},
          sys.stdout, ensure_ascii=False, indent=1, default=dict)
