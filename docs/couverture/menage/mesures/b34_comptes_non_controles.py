"""B34 : nombres de comptes (formations, lycées, prépas...) dans les réponses archivées, que le vérificateur ne
contrôle pas (familles contrôlées : pct, eur, places de numbers.py, et effectifs : candidats, vœux, propositions, admis,
inscrits, diplômés ; src/v2/verificateur.py, `chiffres`). Aucun modèle.

Pour chaque tour de results/demo/**/reponses_*.json : les nombres suivis à trois mots au plus d'un nom de compte, ou
précédés de « plus de », « au moins », « près de », « une cinquantaine » exclue. Un nombre est « présent » s'il figure
tel quel (mot entier) dans une sortie d'outil du tour. Le relevé des absents est lu à la main ensuite.

    python -I b34_comptes_non_controles.py <racine_code> <sortie.json>
"""
import glob, json, re, sys
sys.path.insert(0, sys.argv[1])
from src.v2.verificateur import chiffres
NOMS = (r"formations?|lyc[ée]es?|[ée]tablissements?|pr[ée]pas?|BTS|BUT|licences?|masters?|[ée]coles?|fiches?|CS|IFSI|"
        r"PASS|LAS|cursus|parcours|options?|sp[ée]cialit[ée]s?|villes?|r[ée]gions?|m[ée]tiers?|dipl[ôo]mes?|"
        r"certificats?|titres?")
COMPTE = re.compile(r"(?:(plus de|au moins|près de|environ|une? trentaine de)\s+)?(?<![\d.,%])(\d{1,3}(?:[  ]\d{3})*|\d+)"
                    rf"(?![.,]\d|\s?%|\s?€)((?:\s+[\w'’-]+){{0,3}}?\s+(?:{NOMS})\b)?", re.I)
lignes, vus = [], set()
for f in sorted(glob.glob("results/demo/**/reponses_*.json", recursive=True)):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        continue
    for c in d.get("conversations") or []:
        for t in c.get("tours") or []:
            rep = t.get("reponse") or ""
            if not rep or rep in vus:
                continue
            vus.add(rep)
            sorties = " ".join(o.get("texte") or "" for o in t.get("outils") or [])
            controles = {(round(x.value), x.line.strip()) for x in chiffres(rep)}
            for m in COMPTE.finditer(rep):
                if not (m.group(1) or m.group(3)):
                    continue
                n = int(re.sub(r"\D", "", m.group(2)))
                if n < 2 or 1900 < n < 2100:
                    continue
                ligne = next((l for l in rep.splitlines() if m.group(0) in l), "").strip()
                lignes.append({"fichier": f, "conversation": c.get("id"), "message": t.get("message"),
                               "nombre": m.group(0).strip(), "valeur": n,
                               "present_dans_outils": re.search(rf"(?<![\d,.]){n}(?![\d,]|\.\d)", sorties) is not None,
                               "controle": any(v == n and ligne == l for v, l in controles),
                               "contexte": rep[max(0, m.start() - 70):m.end() + 30].replace("\n", " ")})
absents = [l for l in lignes if not l["present_dans_outils"]]
v = {"tours_lus": len(vus), "comptes_relevés": len(lignes), "controles_par_le_verificateur": sum(l["controle"] for l in lignes),
     "absents_des_sorties": len(absents), "absents_non_controles": sum(1 for l in absents if not l["controle"]),
     "lignes": lignes}
json.dump(v, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: x for k, x in v.items() if k != "lignes"})
for l in absents:
    print(l["controle"], "|", l["nombre"], "|", l["contexte"])
