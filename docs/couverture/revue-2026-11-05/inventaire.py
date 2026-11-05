"""Assemble l'inventaire des deux backlogs à partir des sorties de vérification (inv/*.jsonl).

Une ligne de backlog = une entrée. Le compte de chaque statut est calculé ici, jamais tapé : les en-têtes qui annoncent un
compte sont générés depuis ce même calcul. Usage : python inventaire.py <dossier inv> <dossier de sortie>
"""
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path

INV, OUT = Path(sys.argv[1]), Path(sys.argv[2])
EN_TETES = {433}   # lignes d'en-tête de tableau du moteur, exclues de l'inventaire (contrôle : `| # | Sujet |`)
STATUTS = ("ouverte", "faite", "perimee", "doublon", "decision", "non_reverifiee")
LIB = {"ouverte": "ouverte", "faite": "faite", "perimee": "périmée", "doublon": "doublon", "decision": "attend une décision",
       "non_reverifiee": "non revérifiée"}


def charger(noms):
    rows = []
    for n in noms:
        for l in open(INV / f"{n}.jsonl"):
            r = json.loads(l)
            r["tranche"] = n
            assert r["statut"] in STATUTS, (n, r)
            if r["id"].strip() == "#":   # en-tête de tableau ramassé par le découpage (ligne 433 du moteur) : pas une entrée
                continue
            rows.append(r)
    return rows


def tranche_md(n):
    """Lignes attendues de la tranche (contrôle : chaque entrée a reçu un verdict)."""
    return [int(l.split()[2]) for l in open(INV / f"{n}.md") if l.startswith("## ligne ")]


def controle(noms, rows):
    attendu = [x for n in noms for x in tranche_md(n) if x not in EN_TETES]
    vu = [r["ligne"] for r in rows if r.get("ligne") is not None]
    assert sorted(attendu) == sorted(vu), f"lignes manquantes ou en trop : {set(attendu) ^ set(vu)}"
    return len(attendu)


def table(rows, titre, f):
    c = Counter(r["statut"] for r in rows)
    f.write(f"## {titre} : {len(rows)} entrées\n\n")
    f.write(" ; ".join(f"{LIB[s]} {c[s]}" for s in STATUTS) + "\n\n")
    f.write("| Ligne | Entrée | Statut | Preuve | Ce qu'elle est devenue | Catégorie | Thèmes du banc | Taille |\n|---|---|---|---|---|---|---|---|\n")
    esc = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")  # noqa: E731
    for r in rows:
        f.write(f"| {r.get('ligne') or ''} | {esc(r['id'])} | {LIB[r['statut']]} | {esc(r['preuve'])} | {esc(r['note'])} | "
                f"{r.get('categorie') or ''} | {', '.join(r.get('theme') or [])} | {r.get('taille') or ''} |\n")
    f.write("\n")
    return c


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mot = charger(["moteur_1", "moteur_2", "moteur_3", "moteur_4"])
    n_mot = controle(["moteur_1", "moteur_2", "moteur_3", "moteur_4"], mot)
    bra = charger(["moteur_branche"])
    sit = charger(["site_1", "site_2", "site_3"])
    n_sit = controle(["site_1", "site_2", "site_3"], sit)
    comptes = OrderedDict()
    tete = ("Ordre 2026-11-05-2020. Référence : `origin/main` (OrientIA 162c7251, OrientAI_Platform 851a009). Chaque statut "
            "porte sa preuve (commit ancêtre de `origin/main`, ligne lue, ou mesure). « Non revérifiée » : rien n'a pu établir "
            "l'état en lecture seule, ce n'est pas « ouverte ». Verdicts : `verdicts/*.jsonl` (un vérificateur par tranche, "
            "consigne `BRIEF.md`) ; comptes calculés par `inventaire.py`, jamais tapés.\n\n")
    with open(OUT / "INVENTAIRE-moteur.md", "w") as f:
        f.write("# Inventaire du backlog du moteur, revérifié le 05/11/2026\n\n" + tete)
        comptes["moteur"] = table(mot, "`docs/couverture/BACKLOG.md` sur origin/main", f)
        comptes["branche"] = table(bra, "Entrées B380 à B404 nées sur une branche non fusionnée", f)
    with open(OUT / "INVENTAIRE-site.md", "w") as f:
        f.write("# Inventaire du backlog du site, revérifié le 05/11/2026\n\n" + tete)
        comptes["site"] = table(sit, "`docs/refonte-clairiere/BACKLOG.md` sur origin/main (lignes de tableau)", f)
    json.dump({k: dict(v) for k, v in comptes.items()}, open(OUT / "comptes.json", "w"), ensure_ascii=False, indent=1)
    json.dump({"moteur": mot, "branche": bra, "site": sit}, open(OUT / "inventaire.json", "w"), ensure_ascii=False)
    print(f"moteur {n_mot} lignes contrôlées ; site {n_sit}")
    for k, v in comptes.items():
        print(k, sum(v.values()), dict(v))
