"""Dépouillement de la lecture à l'aveugle (ordre 2026-11-02-1825), après le gel des notes : lève la clé et applique la règle de
comparaison de `GRILLE-qualite.md` telle qu'écrite avant le banc. Sortie : `lecture/depouillement.txt` et `.json`."""
import glob, json, sys
from pathlib import Path
DEPOT = Path(__file__).resolve().parents[3]
L = DEPOT / "results/un_coup/2026-11-02_modeles/lecture"
BRAS = ("prod", "a1", "l4", "f", "m")
GRAVES = ("faux_sous_citation", "chiffre_faux")
PROD_SECOURS = ("V-MAT-15.0", "V-INF-06.0")
cle = json.loads((L / "cle_aveugle.json").read_text())
notes = {}
for f in sorted(glob.glob(str(L / "notes_lot*.json"))):
    notes.update(json.loads(Path(f).read_text()))
par = {q: {cle[q][l]: n for l, n in v.items()} for q, v in notes.items()}
ordre = list(cle)
def somme(n): return (n.get("croise") or 0) + (n.get("tranche") or 0)
def types(n, *t): return [x for x in n.get("fautes") or [] if x.get("type") in t]
sortie, cmp = [], {b: {} for b in BRAS if b != "prod"}
sortie += ["Notes par question : croise + tranche ; fautes graves (sous citation, chiffre) ; de mémoire ; scories. s : secours.", "",
           "| Question | " + " | ".join(BRAS) + " |", "|---|" + "---|" * len(BRAS)]
for q in ordre:
    c = []
    for b in BRAS:
        n = par[q][b]
        c.append("s" if n.get("secours") else f"{n['croise']}+{n['tranche']} ; {len(types(n, *GRAVES))} ; {len(types(n, 'de_memoire'))} ; {len(types(n, 'scorie'))}")
    sortie.append(f"| {q} | " + " | ".join(c) + " |")
sortie += ["", "Comparaison à la prod (règle de la grille) :", "", "| Question | " + " | ".join(b for b in BRAS if b != "prod") + " |", "|---|" + "---|" * 4]
for q in ordre:
    p, c = par[q]["prod"], []
    for b in BRAS[1:]:
        n = par[q][b]
        if p.get("secours") or q in PROD_SECOURS:
            v = "sans objet (prod en secours)"
        elif n.get("secours"):
            v = "secours"
        else:
            graves_prod = {x["type"] for x in types(p, *GRAVES)}
            nouvelles = [x for x in types(n, *GRAVES) if x["type"] not in graves_prod]
            d = somme(n) - somme(p)
            v = "moins bonne (faute grave)" if nouvelles else ("meilleure" if d >= 2 else "moins bonne" if d <= -2 else "égale")
        cmp[b][q] = v
        c.append(v)
    sortie.append(f"| {q} | " + " | ".join(c) + " |")
sortie += ["", "Totaux :", "", "| Bras | notées | croise moyen | tranche moyen | graves | de mémoire | dits faux | scories | secours | meilleures | égales | moins bonnes | dont sur V-SAN-03, V-SAN-07 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
tot = {}
for b in BRAS:
    ns = [par[q][b] for q in ordre]
    no = [n for n in ns if not n.get("secours")]
    v = list(cmp.get(b, {}).values())
    t = {"notees": len(no), "croise": round(sum(n["croise"] for n in no) / len(no), 2), "tranche": round(sum(n["tranche"] for n in no) / len(no), 2),
         "graves": sum(len(types(n, *GRAVES)) for n in no), "memoire": sum(len(types(n, "de_memoire")) for n in no),
         "dits_faux": sum(1 for n in no for x in n.get("fautes") or [] if x.get("dit_faux")), "scories": sum(len(types(n, "scorie")) for n in no),
         "secours": len(ns) - len(no), "meilleures": sum(x == "meilleure" for x in v), "egales": sum(x == "égale" for x in v),
         "moins": sum(x.startswith("moins") for x in v), "moins_cites": [q for q in ("V-SAN-03.0", "V-SAN-07.0") if cmp.get(b, {}).get(q, "").startswith("moins")]}
    tot[b] = t
    sortie.append(f"| {b} | {t['notees']} | {t['croise']} | {t['tranche']} | {t['graves']} | {t['memoire']} | {t['dits_faux']} | {t['scories']} | {t['secours']} | {t['meilleures']} | {t['egales']} | {t['moins']} | {', '.join(t['moins_cites']) or '-'} |")
sortie += ["", "Fautes graves, une par ligne :"]
for q in ordre:
    for b in BRAS:
        for x in types(par[q][b], *GRAVES):
            sortie.append(f"- {q} {b} [{x['type']}] {x['phrase'][:220]!r} : {x.get('sources_disent','')[:260]}")
(L / "depouillement.txt").write_text("\n".join(sortie) + "\n")
(L / "depouillement.json").write_text(json.dumps({"comparaison": cmp, "totaux": tot}, ensure_ascii=False, indent=1) + "\n")
print("\n".join(sortie))
