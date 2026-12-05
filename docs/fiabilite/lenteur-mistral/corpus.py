"""Ordre 2026-12-05-1100 : les tours servis sous le transport en flux de B685 (champ `fenetre_min_car` présent), lus
dans tous les journaux et traces archivés qui le portent. Hors ligne, gratuit, lecture seule.

Un tour = un objet JSON qui porte `appels` (journal du serveur) ou `fournisseurs_cerveau` (fichiers des témoins de
prod), une liste d'appels au cerveau avec `fournisseur`, dont l'un porte `silence_max_s` (le transport en flux de B172
et B685 était posé). Dédoublonnage : par la
suite (fournisseur, secondes, premier octet) de ses appels, que le `.log` du serveur et le `.json` du lanceur d'un même
banc portent tous deux (le `.json` n'a pas de `request_id`) ; un tour sans appel au cerveau n'est pas lu.
"""
import json
import os
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[3]
REF = pathlib.Path(os.environ.get("CLAIRIERE_REF") or pathlib.Path.home() / "projets/clairiere/ref")

# (chemin, nature) : « prod » = servi par Railway (séance simulée du 01/12 comprise), « banc » = serveur local.
SOURCES = [
    (RACINE / "results/capacite/2026-12-02-lecture-journal-01-12/journal-moteur-railway-2026-12-01.txt", "prod"),
    (REF / "controle-trace-2026-12-03/journal_controle.txt", "prod"),
    (REF / "train-2026-12-01-prod/tours_reels.json", "prod"),
    (RACINE / "results/demo/2026-11-25-b685-prod-temoins/tours.json", "prod"),
    (RACINE / "results/demo/2026-11-30-train-prod-temoins/tours_reels.json", "prod"),
    (RACINE / "results/demo/2026-11-30-metiers-image-prod-temoins/apres_tour_metiers.json", "prod"),
    (RACINE / "results/demo/2026-11-30-metiers-image-prod-temoins/avant_tour_metiers_q1_mention.json", "prod"),
    (RACINE / "results/demo/2026-12-01-train-verite-prod-temoins/tours_avant.json", "prod"),
    (RACINE / "results/demo/2026-12-01-train-verite-prod-temoins/tours_apres.json", "prod"),
    (RACINE / "results/demo/2026-11-24-b685-eclaireur/tours.jsonl", "banc"),
    (RACINE / "results/demo/2026-11-30-banc-verite/tours.json", "banc"),
    (RACINE / "results/demo/2026-11-30-banc-verite/tours_rejeu.json", "banc"),
    (RACINE / "results/demo/2026-12-01-eclaireur-train-verite/serveur_tours_train.log", "banc"),
    (RACINE / "results/demo/2026-12-01-eclaireur-train-verite/tours_train.json", "banc"),
    (RACINE / "results/demo/2026-12-01-rejeu-variante-b/serveur_tours_variante_b.log", "banc"),
    (RACINE / "results/demo/2026-12-01-rejeu-variante-b/tours_variante_b.json", "banc"),
    (RACINE / "results/demo/2026-12-01-eclaireur-consigne-v12/serveur_tours_v12.log", "banc"),
    (RACINE / "results/demo/2026-12-01-eclaireur-consigne-v12/tours_v12.json", "banc"),
    (RACINE / "results/demo/2026-12-01-eclaireur-consigne-v12/serveur_tours_v12b.log", "banc"),
    (RACINE / "results/demo/2026-12-01-eclaireur-consigne-v12/tours_v12b.json", "banc"),
]


def _objets(chemin: pathlib.Path):
    texte = chemin.read_text(encoding="utf-8", errors="replace")
    if chemin.suffix == ".json":
        try:
            yield json.loads(texte)
            return
        except ValueError:
            pass
    for ligne in texte.splitlines():
        i = ligne.find("{")
        while i >= 0:
            try:
                yield json.loads(ligne[i:])
                break
            except ValueError:
                i = ligne.find("{", i + 1)


CLES_APPELS = ("appels", "fournisseurs_cerveau")


def appels(t: dict) -> list[dict]:
    return next(t[k] for k in CLES_APPELS if isinstance(t.get(k), list))


def _tours(x):
    if isinstance(x, dict):
        for k in CLES_APPELS:
            ap = x.get(k)
            if isinstance(ap, list) and ap and all(isinstance(a, dict) and "fournisseur" in a for a in ap):
                yield x
                return
        for v in x.values():
            yield from _tours(v)
    elif isinstance(x, list):
        for v in x:
            yield from _tours(v)


def tours():
    """Liste de dicts : source, nature, tour (l'objet lu), appels."""
    vus, out = set(), []
    for chemin, nature in SOURCES:
        if not chemin.exists():
            raise FileNotFoundError(chemin)
        for obj in _objets(chemin):
            for t in _tours(obj):
                ap = appels(t)
                if not any("silence_max_s" in a for a in ap):
                    continue
                cle = json.dumps([(a["fournisseur"], a.get("secondes"), a.get("premier_octet_s")) for a in ap])
                if cle in vus:
                    continue
                vus.add(cle)
                out.append({"source": str(chemin.relative_to(RACINE) if chemin.is_relative_to(RACINE) else
                                          "ref/" + str(chemin.relative_to(REF))), "nature": nature, "tour": t, "appels": ap})
    return out


if __name__ == "__main__":
    import collections
    c = collections.Counter((x["source"], x["nature"]) for x in tours())
    for (s, n), k in sorted(c.items()):
        print(f"{n} | {k} tours | {s}")
