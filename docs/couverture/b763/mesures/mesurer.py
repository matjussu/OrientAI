"""B763, temps 1 : règles candidates appliquées EN MÉMOIRE sur l'index de Claire (aucun fichier de code touché), mesurées
sur le jeu de programmes (`jeu_programmes.json`, écrit avant elles) et sur le jeu témoin (`jeu_temoin.json`).

    PYTHONPATH=. .venv/bin/python docs/couverture/b763/mesures/mesurer.py <jeu_programmes|-> <jeu_temoin|-> <dossier> <R0,R1,...>

Outils ouverts comme la prod v2w (`ref/b733-construction-2026-11-29/relecture.py`), base neuve 9956b97769a3.
Lignes rendues : les `- [id]` du texte, dans l'ordre (pas `Resultat.ids`, qui porte aussi les blocs d'école, B722).
"""
import json
import re
import sys
from collections import Counter

from src.v2.outils import Outils, normaliser

LIGNE = re.compile(r"^- \[([^\]]+)\]", re.M)
LIEU = re.compile(r"\s*\((?:[^()]*-\s*)?(?:\d{2,3}|2A|2B)\)\s*$")

o = Outils(conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_licence_pro(); o.activer_perimetre()
ORIG = {f["id"]: (f["mots_trouver"], f["mots_enrichis"], f["enrichi_norm"]) for f in o.index}


def neufs(f: dict, lieu: bool, chiffres: bool, champs=("e", "i")) -> set[str]:
    e, i = f["nom_parcoursup"]
    if lieu:
        e = LIEU.sub("", e or "")
    t = " ".join(x for c, x in zip(("e", "i"), (e, i)) if c in champs and x)
    m = set(normaliser(t).split()) - f["mots"]
    return {w for w in m if not w.isdigit()} if chiffres else m


def regle(nom: str):
    """Rend {id: mots neufs} de la règle."""
    p = dict(lieu=False, chiffres=False, champs=("e", "i"))
    if "L" in nom:
        p.update(lieu=True, chiffres=True)
    if nom.startswith("R1i"):
        p["champs"] = ("i",)
    n = {f["id"]: neufs(f, **p) for f in o.index}
    if re.match(r"R1i?L?3", nom):            # ajoutée après le témoin des tests (« CS SNO » : « cs2i » -> « cs 2 i »)
        n = {k: {w for w in s if len(w) >= 3} for k, s in n.items()}
    m = re.search(r"f(\d+)", nom)
    if m:
        df = Counter(w for s in n.values() for w in s)
        n = {k: {w for w in s if df[w] <= int(m.group(1))} for k, s in n.items()}
    return n


def appliquer(nom: str) -> dict:
    for f in o.index:
        f["mots_trouver"], f["mots_enrichis"], f["enrichi_norm"] = ORIG[f["id"]]
    if nom == "R0":
        return {}
    n = regle(nom)
    for f in o.index:
        s = n.get(f["id"])
        if not s:
            continue
        f["mots_trouver"] = f["mots_trouver"] | s
        if nom.endswith("+filtre"):          # aussi le filtre intitule_contient (chemin B72, enrichi)
            f["mots_enrichis"] = f["mots_enrichis"] | s
            f["enrichi_norm"] = f"{f['enrichi_norm']} {' '.join(sorted(s))}".strip()
    return n


def lignes(outil: str, args: dict) -> tuple[list[str], str | None]:
    r = o.executer(outil, args)
    return LIGNE.findall(r.texte or ""), (r.texte or "")[:120] if r.erreur else None


def main(jp: str, jt: str, dossier: str, regles: str) -> None:
    """Rend, par règle, les lignes brutes (`<dossier>/<règle>.json`) ; le bilan est fait par `bilan.py`."""
    import os
    os.makedirs(dossier, exist_ok=True)
    prog = json.load(open(jp))["requetes"] if jp != "-" else []
    tem = json.load(open(jt))["appels"] if jt != "-" else []
    for nom in regles.split(","):
        n = appliquer(nom)
        res_p = []
        for k, q in enumerate(prog):
            ids, _ = lignes("trouver_formation", {"texte": q["requete"]})
            r = {"top10": ids[:10]}
            if (q["forme"] in ("A", "fixe")) and ("+filtre" in nom or nom == "R0"):
                cf, _ = lignes("chercher_formations", {"intitule_contient": q["requete"][:80], "limite": 50})
                r["filtre"] = cf
            res_p.append(r)
            if k % 200 == 199:
                print(nom, "programmes", k + 1, flush=True)
        res_t = []
        for a in tem:
            ids, err = lignes(a["outil"], a["args"])
            res_t.append({"top10": ids[:10], "erreur": err})
        json.dump({"regle": nom, "fiches_touchees": sum(1 for s in n.values() if s),
                   "mots_distincts": len({w for s in n.values() for w in s}),
                   "programmes": res_p, "temoin": res_t}, open(f"{dossier}/{nom}.json", "w"), ensure_ascii=False)
        print(nom, "fin", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
