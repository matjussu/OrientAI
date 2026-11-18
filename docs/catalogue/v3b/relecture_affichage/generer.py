"""V3b couche 1, recette étape 5 : dossier FERMÉ de la relecture indépendante de l'AFFICHAGE (CONCEPTION-couche-1.md,
section 10, point 5). Un relecteur qui n'a pas construit lit 30 sorties d'outils, contre la fiche type, les mots
interdits et les règles décidées par Matteo (`CONSIGNE.md`, recopiée dans le dossier).

PRÉPARÉ le 18/11, NON LANCÉ : il se lance sur une base de travail (ou la base construite après branchement), réseau coupé :
    unshare -rn .venv/bin/python docs/catalogue/v3b/relecture_affichage/generer.py <base.sqlite>

Tirage, graine 20261124 (écrite avant tout tirage), dans les fiches de la BASE (jamais une liste tapée) :
- 18 `lire_fiche` : 8 fiches Parcoursup enrichies, 6 fiches neuves `univ:e…`, 2 fiches de concours, et 2 fiches dont
  les places portent un rôle (total, égalité) ou un campus ;
- 12 recherches, construites depuis une fiche tirée : 4 `chercher_formations` sans types sur la commune d'une école
  neuve ; 3 `chercher_formations` types licence sur la commune d'une fiche à grade de licence ; 3 `chercher_masters`
  sur le département d'une école à grade de master (porte M1 ou M2) ; 2 `trouver_formation` sur le nom d'une école.
Chaque sortie est écrite EN ENTIER (aucune coupe ; le générateur échoue sur une sortie vide ou en erreur). Ordre mélangé.
Les identifiants tirés et les appels sont écrits hors du dossier (`<dossier>-tirage/TIRAGE.json`).
"""
from __future__ import annotations

import json
import random
import shutil
import sqlite3
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
SORTIE = Path.home() / "projets/_orientai-ref/v3b-relecture-affichage"
GRAINE = 20261124


def tirer(con: sqlite3.Connection, rng: random.Random) -> list[tuple[str, dict]]:
    val = {}
    for i, c, t in con.execute("SELECT id, champ, valeur_texte FROM valeur WHERE champ IN ('ecole_cle', 'ecole_rncp_type', "
                               "'ecole_porte', 'ecole_places_2026')"):
        val.setdefault(i, {})[c] = t
    lieu = {i: (c, d) for i, c, d in con.execute("SELECT id, commune, code_departement FROM lieu WHERE rang = 1")}
    etab = dict(con.execute("SELECT id, etablissement FROM formation"))
    enrichies = sorted(i for i in val if not i.startswith("univ:"))
    neuves = sorted(i for i in val if i.startswith("univ:e"))
    roles = sorted(i for i, v in val.items() if v.get("ecole_places_2026") and any(
        e.get("role") or e.get("campus") for e in json.loads(v["ecole_places_2026"])))
    concours = sorted(r[0] for r in con.execute("SELECT noeud_id FROM noeud WHERE noeud_id LIKE 'concours:%'"))
    lic = sorted(i for i, v in val.items() if "licence" in (v.get("ecole_rncp_type") or "").lower() and i in lieu)
    mas = sorted(i for i, v in val.items() if "master" in (v.get("ecole_rncp_type") or "").lower()
                 and v.get("ecole_porte") in ("M1", "M2") and i in lieu)
    if min(len(enrichies), len(neuves), len(roles), len(concours), len(lic), len(mas)) == 0:
        raise SystemExit("une population de tirage est vide : la base ne porte pas la couche 1")
    pris = rng.sample(enrichies, 8) + rng.sample(neuves, 6)
    pris += rng.sample(concours, 2) + rng.sample(sorted(set(roles) - set(pris)), 2)      # sans doublon
    appels = [("lire_fiche", {"id": i}) for i in pris]
    appels += [("chercher_formations", {"communes": [lieu[i][0]]}) for i in rng.sample([n for n in neuves if n in lieu], 4)]
    appels += [("chercher_formations", {"types": ["licence"], "communes": [lieu[i][0]]}) for i in rng.sample(lic, 3)]
    appels += [("chercher_masters", {"departements": [lieu[i][1]]}) for i in rng.sample(mas, 3)]
    appels += [("trouver_formation", {"texte": etab[i]}) for i in rng.sample(neuves, 2)]
    rng.shuffle(appels)
    return appels


def main() -> None:
    base = sys.argv[1]
    if SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    from src.eval.couverture.acces import outils_servis
    from src.v2.pipeline import EtatConversation
    con = sqlite3.connect(f"file:{base}?immutable=1", uri=True)
    appels = tirer(con, random.Random(GRAINE))
    if len(appels) != 30:
        raise SystemExit(f"{len(appels)} appels, 30 attendus")
    o = outils_servis(base)
    SORTIE.mkdir(parents=True, exist_ok=True)
    tirage = Path(str(SORTIE) + "-tirage")
    tirage.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name("CONSIGNE.md"), SORTIE / "CONSIGNE.md")
    index = ["# Relecture indépendante de l'affichage, V3b couche 1", "", "Lire `CONSIGNE.md` d'abord. Fichiers :", ""]
    for k, (nom, args) in enumerate(appels, 1):
        r = o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())
        if r.erreur or not r.texte.strip():
            raise SystemExit(f"S-{k:02d} : sortie vide ou en erreur ({nom} {args}) : {r.texte[:120]}")
        (SORTIE / f"S-{k:02d}.md").write_text(f"# S-{k:02d}\n\nOutil : `{nom}`\n\nArguments : `{json.dumps(args, ensure_ascii=False)}`"
                                             f"\n\n## Sortie (texte que lit le modèle, en entier)\n\n```\n{r.texte}\n```\n",
                                             encoding="utf-8")
        index.append(f"- `S-{k:02d}.md`")
    (SORTIE / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (tirage / "TIRAGE.json").write_text(json.dumps({"graine": GRAINE, "base": base, "appels": appels},
                                                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ecrits = sorted(SORTIE.glob("S-*.md"))
    if len(ecrits) != 30:
        raise SystemExit(f"dossier incomplet : {len(ecrits)} sorties sur 30")
    print(json.dumps({"sorties": len(ecrits), "dossier": str(SORTIE), "tirage": str(tirage)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
