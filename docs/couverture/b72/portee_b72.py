"""B72, portée, lecture seule : chaque appel archivé rejoué tel quel sur la base 9b47 et le code de main, puis rejoué en
remplaçant un mot du motif par une variante de même racine présente dans les intitulés. Une fiche rendue par la seule
variante est une fiche présente que le motif d'origine rate. Aucun modèle, aucun réseau.
usage : python -I portee_b72.py <racine_depot> <base.sqlite> <appels.json> <sortie.json>"""
import json
import sys
from collections import defaultdict

racine, base, f_appels, f_sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2.outils import Outils, normaliser  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
vocab = sorted({m for f in o.index for m in f["intitule_norm"].split()})


def variantes(w: str) -> list[str]:
    """Mots des intitulés de même racine que w, que la règle « le mot du motif commence un mot » ne relie pas."""
    if len(w) < 6:
        return []
    out = []
    for v in vocab:
        if v.startswith(w):
            continue
        k = 0
        while k < min(len(v), len(w)) and v[k] == w[k]:
            k += 1
        if k >= max(6, len(w) - 3):
            out.append(v)
    return out


def rejouer(nom, args):
    r = o.executer(nom, args)
    return None if r.erreur else list(r.ids)


appels = json.load(open(f_appels, encoding="utf-8"))
res, erreurs, temoin = [], 0, None
for a in appels:
    champ = "intitule_contient" if a["nom"] == "chercher_formations" else "texte"
    motif = a["arguments"].get(champ)
    if not isinstance(motif, str) or not motif.strip():
        continue
    ids0 = rejouer(a["nom"], a["arguments"])
    if ids0 is None:
        erreurs += 1
        continue
    gains = defaultdict(list)
    mots = normaliser(motif).split()
    for i, w in enumerate(mots):
        for v in variantes(w):
            texte = " ".join(mots[:i] + [v] + mots[i + 1:])
            ids = rejouer(a["nom"], {**a["arguments"], champ: texte})
            if ids:
                nouv = [x for x in ids if x not in ids0]
                if nouv:
                    gains[f"{w} -> {v}"] = nouv
    lieu = bool(a["arguments"].get("pres_de") or a["arguments"].get("commune"))
    ligne = {"nom": a["nom"], "motif": motif, "lieu": lieu, "occurrences": a["occurrences"], "exemple": a["exemple"],
             "rendus": len(ids0), "gains": dict(gains)}
    res.append(ligne)
    if a["nom"] == "chercher_formations" and motif == "orthophonie" and lieu:
        temoin = ligne
json.dump(res, open(f_sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
avec = [r for r in res if r["gains"]]
print(f"appels rejoués : {len(res)}, en erreur au rejeu : {erreurs}, avec au moins une fiche gagnée par variante : "
      f"{len(avec)} (dont avec un lieu : {sum(r['lieu'] for r in avec)}), à 0 résultat : "
      f"{sum(r['rendus'] == 0 for r in res)}")
print("témoin V-SAN-06.0 :", json.dumps(temoin, ensure_ascii=False) if temoin else "ABSENT")
