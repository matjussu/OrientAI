"""Preuve du socle : les sorties lues par l'élève sont identiques à l'octet entre l'ancienne base et la nouvelle.

Ordre 2026-10-02-2125, livrable 4 ; contrat débouchés v1.1, section 13. 0 appel modèle, lecture seule.

Deux temps :
1. `dump` : dans un arbre de code donné (`--racine`, l'ancien code tiré par `git archive` dans une copie jetable,
   ou le nouveau), sur une base donnée, écrit une ligne JSON par sortie : {"k": clé, "h": sha256, "v": sortie}.
2. `comparer` : compare deux dumps clé par clé et écrit la liste des écarts.

Sorties prises, pour chacune des fiches de la base (3 945) :
- `bc_lire_fiche` : le dict de `src.base_c.outils.lire_fiche` (couche interne) ;
- `v2_lire_fiche` essentiel et détail : le Resultat complet de l'outil du cerveau (texte, valeurs, ids, meta) ;
- `comparer` et `comparer_debouches` : l'outil comparer sur la paire (fiche, fiche suivante dans l'ordre des
  identifiants), avec ses champs par défaut puis avec les champs des débouchés migrés ;
- `trame` et `trame_paire` : la trame `formations` (forme.formations) construite depuis les valeurs de l'outil ;
- `fiches` : la route /v2/fiches (fonction `src.api.fiches.lire`), par lots de 50 ;
- `chercher` : 12 recherches de l'outil du cerveau ; `bc_chercher` : 8 recherches de la couche base qui demandent
  des champs migrés (l'outil du cerveau n'accepte pas `champs`).

Usage :
    python docs/debouches/socle/preuve_socle.py dump --racine <arbre> --base <sqlite> --sortie <f.jsonl>
    python docs/debouches/socle/preuve_socle.py comparer <ancien.jsonl> <nouveau.jsonl> --sortie <ecarts.json>
    python docs/debouches/socle/preuve_socle.py resumer <dossier> --base <sqlite> --ancienne-base <sqlite> --sortie docs/debouches/socle/mesures/preuve.json

Témoins positifs (sinon la comparaison ne prouve rien, contrat 13) : `dump --modifier "<SQL>"` copie la base à côté
du dump, y applique le SQL, et lit la copie. Un fait modifié doit faire différer la sortie des fiches qui le lisent.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import time
from pathlib import Path

CHAMPS_DEBOUCHES = ["insertion", "passage_mmopk_medecine_national", "passage_mmopk_1_ou_2_ans_national",
                    "effectif_cohorte_national", "capacites_mmopk_medecine_pass", "capacites_mmopk_total",
                    "sante.passage_national", "sante.capacites_universite", "sante.reforme_2027"]
# Recherches de l'outil du cerveau : il n'accepte pas `champs` (schéma ChercherFormations) ; les champs migrés ne
# sont donc demandés qu'à la couche `src.base_c.outils` (RECHERCHES_BC), qui les lit par la même vue.
RECHERCHES = [
    ("chercher_formations", {"types": ["pass"], "limite": 50}),
    ("chercher_formations", {"types": ["las"], "limite": 50, "tri": {"champ": "taux_acces", "sens": "asc"}}),
    ("chercher_formations", {"types": ["las"], "regions": ["Île-de-France"], "limite": 50}),
    ("chercher_formations", {"types": ["bts"], "limite": 50}),
    ("chercher_formations", {"types": ["but"], "limite": 50}),
    ("chercher_formations", {"types": ["licence"], "limite": 50}),
    ("chercher_formations", {"types": ["ecole_ingenieur"], "limite": 50}),
    ("chercher_formations", {"types": ["bts"], "apprentissage": True, "limite": 50}),
    ("chercher_formations", {"intitule_contient": "informatique", "limite": 50, "tri": {"champ": "places", "sens": "desc"}}),
    ("chercher_formations", {"types": ["licence"], "taux_acces_min": 50, "limite": 50}),
    ("chercher_masters", {"limite": 50}),
    ("chercher_masters", {"mention_contient": "informatique", "limite": 50}),
]
RECHERCHES_BC = [
    ("chercher_formations", {"types": ["pass"], "champs": ["passage_mmopk_medecine_national", "capacites_mmopk_medecine_pass"], "limite": 50}),
    ("chercher_formations", {"types": ["las"], "champs": ["passage_mmopk_1_ou_2_ans_national", "capacites_mmopk_medecine_las"], "limite": 50}),
    ("chercher_formations", {"types": ["pass"], "champs": ["sante.capacites_universite", "sante.reforme_2027"], "limite": 50, "tri": {"champ": "taux_acces", "sens": "asc"}}),
    ("chercher_formations", {"types": ["las"], "champs": ["effectif_cohorte_national", "capacites_mmopk_total"], "limite": 50}),
    ("chercher_formations", {"types": ["bts"], "champs": ["insertion"], "limite": 50}),
    ("chercher_formations", {"types": ["but"], "champs": ["insertion"], "limite": 50}),
    ("chercher_formations", {"types": ["licence"], "champs": ["insertion"], "limite": 50}),
    ("chercher_formations", {"types": ["ecole_ingenieur"], "champs": ["insertion"], "limite": 50}),
]


def _json(obj) -> str:
    if dataclasses.is_dataclass(obj):
        obj = dataclasses.asdict(obj)
    return json.dumps(obj, ensure_ascii=False, default=repr)


def dump(racine: Path, base: Path, sortie: Path, modifier: str | None = None, fil: bool = False) -> int:
    if modifier:
        copie = sortie.with_suffix(".sqlite")
        shutil.copyfile(base, copie)
        with sqlite3.connect(copie) as c:
            n = c.execute(modifier).rowcount
        print(f"témoin : {n} ligne(s) modifiée(s) par {modifier!r}")
        if n < 1:
            raise SystemExit("témoin sans effet : il ne prouverait rien")
        base = copie
    sys.path.insert(0, str(racine))
    os.chdir(racine)
    from src.api import fiches, forme
    from src.base_c import outils as bc
    from src.v2.outils import Outils

    o = Outils(base, fil=fil)    # --fil : outils de la v2g (fil des maths, ordre 2026-10-04-1902)
    con = o.base.con
    ids = [r[0] for r in con.execute("SELECT id FROM formation ORDER BY id")]
    n = 0
    t0 = time.time()
    with sortie.open("w", encoding="utf-8") as fh:
        def ecrire(cle: str, obj) -> None:
            nonlocal n
            v = _json(obj)
            fh.write(json.dumps({"k": cle, "h": hashlib.sha256(v.encode()).hexdigest(), "v": v}, ensure_ascii=False) + "\n")
            n += 1

        for k, i in enumerate(ids):
            ecrire(f"bc_lire_fiche|{i}", bc.lire_fiche(o.base, i))
            ess = o.executer("lire_fiche", {"id": i})
            det = o.executer("lire_fiche", {"id": i, "detail": True})
            ecrire(f"v2_lire_fiche|{i}|essentiel", ess)
            ecrire(f"v2_lire_fiche|{i}|detail", det)
            ecrire(f"trame|{i}", forme.formations({"designees": [i], "valeurs_designees": det.valeurs}, con))
            if k + 1 < len(ids):
                j = ids[k + 1]
                ecrire(f"comparer|{i}|{j}", o.executer("comparer", {"ids": [i, j]}))
                ecrire(f"comparer_debouches|{i}|{j}", o.executer("comparer", {"ids": [i, j], "champs": CHAMPS_DEBOUCHES}))
                det_j = o.executer("lire_fiche", {"id": j, "detail": True})
                ecrire(f"trame_paire|{i}|{j}", forme.formations(
                    {"designees": [i, j], "valeurs_designees": det.valeurs + det_j.valeurs}, con))
        for lot in range(0, len(ids), 50):
            ecrire(f"fiches|{lot:05d}", fiches.lire(con, ids[lot:lot + 50]))
        for k, (nom, args) in enumerate(RECHERCHES):
            r = o.executer(nom, args)
            if r.erreur:
                raise SystemExit(f"recherche {k} en erreur ({r.texte[:120]}) : une sortie en erreur ne prouve rien")
            ecrire(f"chercher|{k:02d}|{nom}", r)
        for k, (nom, args) in enumerate(RECHERCHES_BC):
            ecrire(f"bc_chercher|{k:02d}|{nom}", getattr(bc, nom)(o.base, **args))
    print(f"{sortie} : {n} sorties, {len(ids)} fiches, {time.time() - t0:.0f} s")
    return 0


def comparer(ancien: Path, nouveau: Path, sortie: Path) -> int:
    def lire(p: Path) -> dict:
        return {d["k"]: d for d in map(json.loads, p.open(encoding="utf-8"))}

    a, b = lire(ancien), lire(nouveau)
    seules_a, seules_b = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    ecarts = [k for k in sorted(set(a) & set(b)) if a[k]["h"] != b[k]["h"]]
    par_type: dict[str, int] = {}
    for k in ecarts:
        par_type[k.split("|")[0]] = par_type.get(k.split("|")[0], 0) + 1
    fiches_touchees = sorted({p for k in ecarts for p in k.split("|")[1:] if ":" in p})
    doc = {"ancien": str(ancien), "nouveau": str(nouveau), "sorties_comparees": len(set(a) & set(b)),
           "identiques": len(set(a) & set(b)) - len(ecarts), "ecarts": len(ecarts), "ecarts_par_sortie": par_type,
           "cles_seulement_ancien": seules_a, "cles_seulement_nouveau": seules_b,
           "fiches_dans_un_ecart": fiches_touchees,
           "detail": {k: {"ancien": a[k]["v"], "nouveau": b[k]["v"]} for k in ecarts}}
    sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: doc[k] for k in ("sorties_comparees", "identiques", "ecarts", "ecarts_par_sortie")},
                     ensure_ascii=False))
    print(f"fiches dans un écart ({len(fiches_touchees)}) : {fiches_touchees[:40]}")
    return 0


NEUVES_SOURCE = ("niveau", "licence_statut", "licence_etablie", "licence_motif")


def resumer(dossier: Path, base: Path, sortie: Path, ancienne: Path) -> int:
    """Résumé versionné de la preuve (les dumps restent hors dépôt) : comptes, fiches en écart, témoins, et contrôle
    que les écarts côté élève portent exactement sur les fiches dont l'insertion est désormais cachée (aucun lien
    rendu, au moins un lien propose ou rejete) ET qui en avaient une dans l'ancienne base ; et que les fiches à lien
    relu « valide » ne changent pas."""
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    avant = {r[0] for r in sqlite3.connect(f"file:{ancienne}?mode=ro", uri=True).execute(
        "SELECT DISTINCT id FROM insertion_ligne")}
    caches = {r[0] for r in con.execute(
        "SELECT DISTINCT de FROM lien WHERE vers LIKE 'de:%' AND statut IN ('propose', 'rejete') AND de NOT IN "
        "(SELECT de FROM lien WHERE vers LIKE 'de:%' AND statut IN ('exact_code', 'valide'))")}
    propose = sorted(caches & avant)
    valides = sorted(r[0] for r in con.execute("SELECT DISTINCT de FROM lien WHERE statut = 'valide'"))

    def res(nom: str) -> dict:
        d = json.loads((dossier / nom).read_text(encoding="utf-8"))
        par: dict[str, set] = {}
        for k in d["detail"]:
            par.setdefault(k.split("|")[0], set()).update(p for p in k.split("|")[1:] if ":" in p)
        return {**{k: d[k] for k in ("sorties_comparees", "identiques", "ecarts", "ecarts_par_sortie")},
                "fiches_par_sortie": {t: len(v) for t, v in sorted(par.items())}, "_par": par, "_d": d}

    p = res("ecarts.json")
    # bc_lire_fiche : retirer les colonnes neuves de la table source, puis compter ce qui diffère encore.
    bc_reste = set()
    for k, x in p["_d"]["detail"].items():
        if k.startswith("bc_lire_fiche|"):
            a, b = json.loads(x["ancien"]), json.loads(x["nouveau"])
            for s in b["sources"].values():
                for n in NEUVES_SOURCE:
                    s.pop(n, None)
            if _json(a) != _json(b):
                bc_reste.add(k.split("|")[1])
    une = {t: sorted(v) for t, v in p["_par"].items() if t in ("v2_lire_fiche", "trame")}
    paires = [k for k in p["_d"]["detail"] if k.startswith(("comparer", "bc_chercher"))]
    verdict = {
        "bc_lire_fiche_hors_colonnes_neuves_egal_fiches_cachees": sorted(bc_reste) == propose,
        "v2_lire_fiche_et_trame_egal_fiches_cachees": all(v == propose for v in une.values()),
        "chaque_paire_ou_recherche_en_ecart_contient_une_fiche_cachee": all(
            set(k.split("|")[1:]) & set(propose) or k.startswith("bc_chercher") for k in paires),
        "aucun_ecart_sur_fiches_v2_ni_chercher": not ({"fiches", "chercher"} & set(p["ecarts_par_sortie"])),
        "liens_valides_sans_aucun_ecart": not any(set(k.split("|")[1:]) & set(valides) for k in p["_d"]["detail"]
                                                  if not k.startswith("bc_lire_fiche")) and not (bc_reste & set(valides)),
    }
    doc = {"commande": "docs/debouches/socle/preuve_socle.py dump (ancien, nouveau, témoins), comparer, resumer",
           "ancien": {"code": "git archive e0f8ae16 (main), copie jetable", "base": "338a2e7c6482"},
           "nouveau": {"code": "branche feat/debouches-socle",
                       "base": hashlib.sha256(base.read_bytes()).hexdigest()[:12]},
           "preuve": {k: v for k, v in p.items() if not k.startswith("_")}, "verdict": verdict,
           "fiches_dont_l_insertion_est_cachee": propose, "fiches_a_lien_valide_inchangees": valides,
           "cles_en_ecart_hors_bc_lire_fiche": sorted(k for k in p["_d"]["detail"] if not k.startswith("bc_lire_fiche")),
           "temoins_positifs": {}, "temoin_d_instrument":
               "l'ancien code lancé sur la nouvelle base échoue (sqlite3.OperationalError: no such table: "
               "insertion_ligne) : les deux dumps lisent bien deux chemins de code différents"}
    for t, f in (("insersup_un_taux_plus_1", "temoin_insersup_ecarts.json"), ("pass_medecine_plus_1", "temoin_pass_ecarts.json")):
        r = res(f)
        doc["temoins_positifs"][t] = {k: v for k, v in r.items() if not k.startswith("_")}
    if (dossier / "image_ecarts.json").exists():
        r = res("image_ecarts.json")
        doc["image_de_prod"] = {k: v for k, v in r.items() if not k.startswith("_")} | {
            "note": "nouveau code dans l'image construite par le Dockerfile (python:3.12-slim, sqlite 3.46.1) contre le "
                    "dump local (sqlite 3.45.1)"}
    sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(verdict, ensure_ascii=False))
    return 0 if all(verdict.values()) else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("dump")
    d.add_argument("--racine", type=Path, required=True)
    d.add_argument("--base", type=Path, required=True)
    d.add_argument("--sortie", type=Path, required=True)
    d.add_argument("--modifier", help="SQL appliqué à une copie de la base (témoin positif)")
    d.add_argument("--fil", action="store_true", help="outils de la v2g (Outils(fil=True)) au lieu de la v2f")
    c = sp.add_parser("comparer")
    c.add_argument("ancien", type=Path)
    c.add_argument("nouveau", type=Path)
    c.add_argument("--sortie", type=Path, required=True)
    r = sp.add_parser("resumer")
    r.add_argument("dossier", type=Path, help="dossier des fichiers ecarts.json, temoin_*_ecarts.json, image_ecarts.json")
    r.add_argument("--base", type=Path, required=True)
    r.add_argument("--sortie", type=Path, required=True)
    r.add_argument("--ancienne-base", type=Path, required=True)
    args = ap.parse_args(argv)
    if args.cmd == "resumer":
        return resumer(args.dossier, args.base, args.sortie, args.ancienne_base)
    if args.cmd == "dump":
        return dump(args.racine.resolve(), args.base.resolve(), args.sortie.resolve(), args.modifier, args.fil)
    return comparer(args.ancien, args.nouveau, args.sortie)


if __name__ == "__main__":
    sys.exit(main())
