"""B33 : comment la ligne T2 de trouver_formation (« N candidats ont le même score que le 10e, dont K non montrés »)
est reprise dans les réponses archivées. Aucun modèle.

Parcourt results/demo/**/reponses_*.json (tours avec `outils` et `reponse`). Pour chaque tour dont une sortie de
trouver_formation porte la ligne T2 : N et K, puis les nombres de la réponse qui égalent N ou K, ou qui suivent « plus
de », avec 60 caractères de contexte, et le mot d'unité qui les suit. Relevé brut, lu à la main ensuite.

    python -I b33_ligne_t2.py <sortie.json>
"""
import glob, json, re, sys
T2 = re.compile(r"(\d+) candidats ont le même score que le 10e, dont (\d+) non montrés")
lignes = []
for f in sorted(glob.glob("results/demo/**/reponses_*.json", recursive=True)):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        continue
    for c in d.get("conversations") or []:
        for t in c.get("tours") or []:
            n_k = [tuple(map(int, m.groups())) for o in t.get("outils") or [] if o.get("nom") == "trouver_formation"
                   for m in [T2.search(o.get("texte") or "")] if m]
            if not n_k:
                continue
            rep = t.get("reponse") or ""
            vus = {x for nk in n_k for x in nk}
            reprises = []
            for m in re.finditer(r"(plus de\s+)?(\d+)(\s+\w+)?", rep):
                v = int(m.group(2))
                if v in vus or m.group(1):
                    reprises.append({"nombre": m.group(0).strip(), "contexte": rep[max(0, m.start() - 60):m.end() + 40]})
            lignes.append({"fichier": f, "conversation": c.get("id"), "message": t.get("message"),
                           "question": t.get("question"), "t2": n_k, "reprises": reprises})
v = {"tours_avec_t2": len(lignes), "tours_qui_reprennent": sum(1 for l in lignes if l["reprises"]), "lignes": lignes}
json.dump(v, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: x for k, x in v.items() if k != "lignes"})
for l in lignes:
    for r in l["reprises"]:
        print(l["t2"], "|", r["nombre"], "|", r["contexte"].replace("\n", " "))
