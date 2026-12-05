"""Seuil de lenteur à 10 jetons par seconde (ordre 2026-12-05-1203, B855) : rejeu sur le papier et suivi en prod.

Hors ligne, gratuit, lecture seule. Le seuil est lu dans le code servi (`src.api.flux_mistral.CARACTERES_MIN`), pas
recopié : si la constante change, la sortie change.

    python3 -I docs/fiabilite/lenteur-mistral/suivi_seuil.py rejeu > docs/fiabilite/lenteur-mistral/suivi_seuil_rejeu.txt
    python3 -I docs/fiabilite/lenteur-mistral/suivi_seuil.py suivi <journal Railway> [--haut 1548]

- `rejeu` : les 7 bascules pour lenteur des journaux de prod du 01/12 et du 03/12 (rapport
  `docs/fiabilite/lenteur-mistral/RAPPORT.md`, PR #391), jugées par le seuil du code : 4 restent chez Mistral, 3
  basculent toujours.
- `suivi` : dans un journal de prod tiré après la mise en prod du seuil, chaque appel Mistral dont la plus petite
  fenêtre de 20 s actives est passée entre le seuil du code et `--haut` (1 548, l'ancien seuil) : les appels que
  l'ancienne règle aurait basculés. Pour chacun : « resté, a fini en N s » (appel abouti) ou « resté, pas fini »
  avec son échec (`ReadTimeout` : l'échéance du tour ; `FournisseurLent` : le plancher réel sous le seuil à 10, ou
  l'ancien seuil dans un journal d'avant sa mise en prod), et l'issue du tour.
  Le rang est celui du tour dans le journal, tours sans appel au cerveau exclus. Sur le journal du 01/12, le n° du
  rapport de la PR #391 vaut le rang moins 1 (relevé le 05/12 sur les 7 cas : rangs 15, 21, 22, 60, 69, 70 pour les
  n°14, 20, 21, 59, 68, 69). Le critère de retour à 20 (B855) : plus de la moitié de
  ces tours coupés là où le secours aurait répondu.

Ce que le journal porte, par appel (`src/api/v2.py`, `_journal`, champ `appels`) : `fournisseur`, `secondes`, `sortie`,
`fin`, `echec`, `premier_octet_s`, `silence_max_s`, `fenetre_min_car`, `fenetre_reelle_min_car` ; par tour :
`latence_s`, `secours`. Rien d'autre n'est lu ; la sortie ne cite ni identifiant de requête ni texte (dépôt public) :
un tour est désigné par son rang dans le journal.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

RACINE = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.api.flux_mistral import CARACTERES_MIN, CARACTERES_PAR_JETON, FENETRE_S  # noqa: E402

REF = pathlib.Path(os.environ.get("CLAIRIERE_REF") or pathlib.Path.home() / "projets/clairiere/ref")
JOURNAUX_REJEU = (
    ("01/12", RACINE / "results/capacite/2026-12-02-lecture-journal-01-12/journal-moteur-railway-2026-12-01.txt"),
    ("03/12", REF / "controle-trace-2026-12-03/journal_controle.txt"),
)
ANCIEN_SEUIL = 1548
ISSUE = {"aucun": "réponse", "vide": "coupé, vide", "fiches": "coupé, fiches"}


def tours(chemin: pathlib.Path) -> list[dict]:
    """Tours du journal, dans l'ordre, dédoublonnés par la suite de leurs appels (une ligne de tour coupé peut être
    réécrite à la fin du flux)."""
    vus, out = set(), []
    for ligne in chemin.read_text(encoding="utf-8", errors="replace").splitlines():
        i = ligne.find("{")
        while i >= 0:
            try:
                d = json.loads(ligne[i:])
                break
            except ValueError:
                i = ligne.find("{", i + 1)
        else:
            continue
        ap = d.get("appels")
        if not (isinstance(ap, list) and ap and all(isinstance(a, dict) and "fournisseur" in a for a in ap)):
            continue
        cle = json.dumps([(a["fournisseur"], a.get("secondes"), a.get("premier_octet_s")) for a in ap])
        if cle not in vus:
            vus.add(cle)
            out.append(d)
    return out


def jetons_s(car: int) -> float:
    return car / CARACTERES_PAR_JETON / FENETRE_S


def rejeu() -> None:
    print(f"Seuil du code : {CARACTERES_MIN} caractères sur {FENETRE_S:g} s actives "
          f"({jetons_s(CARACTERES_MIN):.1f} jetons par seconde) ; ancien seuil {ANCIEN_SEUIL}.\n")
    print("journal | rang du tour | appel | plus petite fenêtre (car) | jetons/s | sous le seuil du code ? | issue du tour")
    garde = rel = 0
    for jour, chemin in JOURNAUX_REJEU:
        for r, t in enumerate(tours(chemin), 1):
            for k, a in enumerate(t["appels"]):
                if a.get("echec") != "FournisseurLent" or a["fournisseur"] != "mistral":
                    continue
                if k and t["appels"][k - 1].get("echec") == "FournisseurLent":
                    continue        # relance lente du même tour (03/12, avant #388) : un seul jugement par tour
                car = a["fenetre_min_car"]
                bascule = car < CARACTERES_MIN
                garde += bascule
                rel += not bascule
                print(f"{jour} | {r} | {k} | {car} | {jetons_s(car):.1f} | "
                      f"{'oui : bascule toujours' if bascule else 'non : reste chez Mistral'} | "
                      f"{ISSUE.get(t.get('secours'), t.get('secours'))}, {t.get('latence_s')} s")
    print(f"\nBilan : {garde + rel} bascules pour lenteur ; {rel} resteraient chez Mistral, {garde} basculeraient "
          "toujours.")


def suivi(chemin: pathlib.Path, haut: int) -> None:
    print(f"Appels Mistral dont la plus petite fenêtre est entre {CARACTERES_MIN} (seuil du code) et {haut} : "
          "ceux que l'ancienne règle aurait basculés.\n")
    print("rang du tour | appel | fenêtre (car) | jetons/s | 60 s réelles (car) | appel | issue du tour")
    n = coupes = 0
    for r, t in enumerate(tours(chemin), 1):
        for k, a in enumerate(t["appels"]):
            car = a.get("fenetre_min_car")
            if a["fournisseur"] != "mistral" or car is None or not (CARACTERES_MIN <= car < haut):
                continue
            n += 1
            appel = (f"resté, a fini en {a['secondes']} s" if not a.get("echec") else
                     f"resté, pas fini en {a['secondes']} s ({a['echec']})")
            issue = ISSUE.get(t.get("secours"), t.get("secours"))
            coupes += issue != "réponse"
            print(f"{r} | {k} | {car} | {jetons_s(car):.1f} | {a.get('fenetre_reelle_min_car') or '-'} | {appel} | "
                  f"{issue}, {t.get('latence_s')} s")
    print(f"\nBilan : {n} appels ; tours coupés {coupes}.")


def main(argv=None) -> None:
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="mode", required=True)
    s.add_parser("rejeu")
    q = s.add_parser("suivi")
    q.add_argument("journal", type=pathlib.Path)
    q.add_argument("--haut", type=int, default=ANCIEN_SEUIL)
    a = p.parse_args(argv)
    if a.mode == "rejeu":
        rejeu()
    else:
        suivi(a.journal, a.haut)


if __name__ == "__main__":
    main()
