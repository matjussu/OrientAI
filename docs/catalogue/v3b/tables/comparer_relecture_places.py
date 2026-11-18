"""V3b couche 1, B528 : comparaison par script, porte par porte, entre la relecture indépendante des places (dossier
fermé du 18/11, `REPONSES-A.md` et `REPONSES-B.md`, deux relecteurs, pages en image) et la table refaite
(`data/reference/v3b_places_2026.csv`).

Une porte = (colonne, nombre ou « NC », campus). Le libellé n'est pas comparé (le relecteur le recopie avec sa
ponctuation) ; il est rendu à côté de chaque écart. Colonne du relecteur : l'en-tête qu'il cite, ramené à la colonne de la
table (« Concours classes préparatoires » -> prepa ; « Nb de places en 2ème année » -> ast_2e_annee ; « Admissions
principales » ou « Nb de places » seul -> principale). Une case qui couvre plusieurs années (« Nb de places en 1ère, 2ème,
3ème, 4ème année ») est acceptée sur l'une d'elles et SIGNALÉE (la fiche dirait une seule année).

Appariement glouton : nombre et campus égaux, colonne dans l'ensemble du relecteur. Ce qui reste des deux côtés est un
écart. Falsification (`--falsifier`) : trois défauts injectés dans une copie de la table (un nombre changé, une porte
retirée, un campus changé) doivent sortir comme écarts ; sinon le comparateur ne prouve rien et le script échoue.
Lecture seule. Sortie : `comparaison_relecture_places.json`.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
DOSSIER = Path.home() / "projets/_orientai-ref/v3b-relecture-places-2026-11-18"
VALEURS = Path.home() / "projets/_orientai-ref/v3b-relecture-places-2026-11-18-valeurs-claudette2/VALEURS-claudette2.md"
ANNEES = {"1": "ast_1re_annee", "2": "ast_2e_annee", "3": "ast_3e_annee", "4": "ast_4e_annee"}


def colonnes(entete: str) -> frozenset[str]:
    e = re.sub(r"^Sous-rangée « [^»]* » : ", "", entete.strip())
    if "préparatoires" in e:
        return frozenset({"prepa"})
    ans = re.findall(r"([1-4])(?:ère|ème)", e)
    if ans:
        return frozenset(ANNEES[a] for a in ans)
    return frozenset({"principale"})


def lire_reponses() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = defaultdict(list)
    for f in ("REPONSES-A.md", "REPONSES-B.md"):
        courant = None
        for l in (DOSSIER / f).read_text(encoding="utf-8").splitlines():
            m = re.match(r"## (P-\d\d)\s*$", l)
            if m:
                courant = m.group(1)
                continue
            if courant and l.startswith("- ") and not l.startswith("- Remarque"):
                champs = [c.strip() for c in l[2:].split("|")]
                if len(champs) != 5:
                    continue
                col, lib, nb, campus, rem = champs
                nb_ = "NC" if nb.upper().startswith("NC") else re.sub(r"\s", "", nb)
                if nb == "-" or re.match(r"\(?(aucun|pas de nombre)", nb, re.I):
                    continue              # case vide, banque sans nombre ou « - » : pas une porte (la table non plus)
                if not re.fullmatch(r"NC|\d+", nb_):
                    raise SystemExit(f"{courant} : nombre illisible {nb!r}")
                out[courant].append({"colonnes": colonnes(col), "entete": col, "libelle": lib, "nombre": nb_,
                                     "campus": "" if campus.lower() in ("aucun", "") else campus, "remarque": rem})
    return out


def lire_correspondance() -> dict[str, int]:
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"^## (P-\d\d) = ligne (\d+)",
                                                             VALEURS.read_text(encoding="utf-8"), re.M)}


def table(rows: list[dict]) -> dict[int, list[dict]]:
    out = defaultdict(list)
    for r in rows:
        if not r["porte_colonne"]:
            continue
        nb = "NC" if r["porte_libelle"].startswith("non communiqué") else r["nombre"]
        if nb == "":
            continue
        out[int(r["n"])].append({"colonne": r["porte_colonne"], "nombre": nb, "campus": r.get("campus", ""),
                                 "libelle": r["porte_libelle"]})
    return out


def meme(a: str, b: str) -> bool:
    """Campus égaux à la règle de la construction (« Clermont » écrit par le relecteur, « Clermont-Ferrand » en table)."""
    import sys as _s
    _s.path.insert(0, str(DEPOT))
    from src.collect.controles_v3b import meme_campus
    return a == b or (bool(a) and bool(b) and (meme_campus(a, b) or meme_campus(b, a)))


def comparer(rep: dict, corr: dict, tab: dict) -> list[dict]:
    ecarts = []
    for p, n in sorted(corr.items()):
        reste_t = list(tab.get(n, []))
        for x in rep.get(p, []):
            j = next((i for i, t in enumerate(reste_t) if t["nombre"] == x["nombre"]
                      and meme(t["campus"], x["campus"]) and t["colonne"] in x["colonnes"]), None)
            if j is None:
                ecarts.append({"P": p, "n": n, "sens": "relecteur_seul", "colonnes": sorted(x["colonnes"]),
                               "nombre": x["nombre"], "campus": x["campus"], "libelle": x["libelle"],
                               "remarque": x["remarque"]})
                continue
            t = reste_t.pop(j)
            if len(x["colonnes"]) > 1:
                ecarts.append({"P": p, "n": n, "sens": "plusieurs_annees", "colonnes": sorted(x["colonnes"]),
                               "colonne_table": t["colonne"], "nombre": x["nombre"], "libelle": x["libelle"]})
        for t in reste_t:
            ecarts.append({"P": p, "n": n, "sens": "table_seule", "colonnes": [t["colonne"]], "nombre": t["nombre"],
                           "campus": t["campus"], "libelle": t["libelle"]})
    return ecarts


def main() -> None:
    rep, corr = lire_reponses(), lire_correspondance()
    if sorted(corr) != [f"P-{i:02d}" for i in range(1, 61)] or sorted(rep) != sorted(corr):
        raise SystemExit(f"réponses {len(rep)}, correspondances {len(corr)} : 60 attendues des deux côtés")
    with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter=";"))
    tab = table(rows)
    ecarts = comparer(rep, corr, tab)
    if True:
        # Témoin du comparateur (règle 9) : trois défauts injectés sur des lignes de l'échantillon que la relecture
        # confirme, chacun doit sortir.
        propres = [n for p, n in sorted(corr.items()) if not any(e["n"] == n for e in ecarts) and len(tab[n]) >= 2]
        faux = {n: [dict(t) for t in tab[n]] for n in tab}
        a, b, c = propres[0], propres[1], next(n for n in propres[2:] if tab[n])
        faux[a][0]["nombre"] = str(int(faux[a][0]["nombre"]) + 1) if faux[a][0]["nombre"] != "NC" else "1"
        faux[b].pop()
        faux[c][0]["campus"] = "Ailleurs"
        sorties = {e["n"] for e in comparer(rep, corr, faux)}
        if not {a, b, c} <= sorties:
            raise SystemExit(f"comparateur aveugle : défauts injectés sur {a, b, c}, écarts sortis sur {sorted(sorties)}")
    portes_relecteur = sum(len(v) for v in rep.values())
    (ICI / "comparaison_relecture_places.json").write_text(json.dumps(
        {"lignes": 60, "portes_relecteur": portes_relecteur, "portes_table": sum(len(tab[n]) for n in corr.values()),
         "ecarts": ecarts, "temoin": "trois défauts injectés, trois sortis"}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps({"portes_relecteur": portes_relecteur, "ecarts": dict(Counter(e["sens"] for e in ecarts)),
                      "lignes_en_ecart": sorted({e["P"] for e in ecarts if e["sens"] != "plusieurs_annees"})},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
