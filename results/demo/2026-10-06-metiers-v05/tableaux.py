"""Tableaux chiffrés du banc Métiers v0.5 (demande de Jarvis du 06/10) : par passe et par question, coût par tour,
latence médiane et maximale, réécritures (un tour réécrit = plus d'un brouillon). Lit les `reponses_passe*.json` du
joueur ; aucun appel.

    python results/demo/2026-10-06-metiers-v05/tableaux.py > tableaux.md
    python results/demo/2026-10-06-metiers-v05/tableaux.py --prefixe final > tableaux_final.md

Avec `--prefixe` (banc final, go de Matteo 11614) : les deux coûts, facturé (cache compté) et au tarif plein, et les
phrases retirées par le nettoyage et les substitutions R2 par tour. Sans lui, la sortie de la passe de diagnostic est
inchangée.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

ICI = Path(__file__).resolve().parent


def tours(d: dict):
    for c in d["conversations"]:
        for t in c["tours"]:
            yield c["id"], t


def ligne(nom: str, ts: list[dict]) -> str:
    couts = [t["cout_usd"] for t in ts if t.get("cout_usd") is not None]
    # Passe 1 du 06/10 : `latence_s` porte le dict du pipeline (filtre, cerveau, total) ; ensuite le chrono du joueur.
    lat = [x["total"] if isinstance(x := t.get("latence_s"), dict) else x for t in ts if t.get("latence_s") is not None]
    reecrits = sum(len(t.get("brouillons") or []) > 1 for t in ts)
    c4 = sum(bool(t.get("c4_declenche")) for t in ts)
    c5 = sum(bool(t.get("c5_declenche")) for t in ts)
    return (f"| {nom} | {len(ts)} | {sum(couts):.4f} | {statistics.mean(couts) if couts else 0:.4f} | "
            f"{statistics.median(lat) if lat else 0:.1f} | {max(lat) if lat else 0:.1f} | {reecrits} | {c4} | {c5} | "
            f"{sum(1 for t in ts if t.get('erreur'))} |")


def ligne_final(nom: str, ts: list[dict]) -> str:
    facture = [t["cout_facture_usd"] for t in ts if t.get("cout_facture_usd") is not None]
    plein = [t["cout_usd"] for t in ts if t.get("cout_usd") is not None]
    lat = [t["latence_s"] for t in ts if t.get("latence_s") is not None]
    return (f"| {nom} | {len(ts)} | {sum(facture):.4f} | {sum(plein):.4f} | "
            f"{statistics.mean(facture) if facture else 0:.4f} | {statistics.median(lat) if lat else 0:.1f} | "
            f"{max(lat) if lat else 0:.1f} | {sum(len(t.get('brouillons') or []) > 1 for t in ts)} | "
            f"{sum(bool(t.get('c4_declenche')) for t in ts)} | {sum(bool(t.get('c5_declenche')) for t in ts)} | "
            f"{sum(len(t.get('phrases_retirees') or []) for t in ts)} | "
            f"{sum(len(t.get('substitutions_r2') or []) for t in ts)} | {sum(1 for t in ts if t.get('erreur'))} |")


def main_final(prefixe: str) -> None:
    print("## Coût, latence, réécritures et retraits\n")
    print("| Passe / question | Tours | Facturé (USD) | Tarif plein (USD) | Facturé par tour | Latence médiane (s) | "
          "Latence max (s) | Tours réécrits | dont C4 | dont C5 | Phrases retirées | Substitutions R2 | Erreurs |\n"
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    tous, gardes = [], None
    for f in sorted(ICI.glob(f"reponses_{prefixe}_passe*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        gardes = d.get("gardes")
        ts = [t for _, t in tours(d)]
        tous += ts
        print(ligne_final(f"passe {d['passe']}", ts))
        par_q: dict[str, list] = {}
        for q, t in tours(d):
            par_q.setdefault(q, []).append(t)
        for q, x in par_q.items():
            print(ligne_final(f"  {q}", x))
    print(ligne_final("**total**", tous))
    if gardes:
        print(f"\nGardes du joueur : {gardes}. Le total du go ajoute à ce tableau les {gardes.get('deja_facture_usd', 0)} "
              "USD facturés au 1er tour du banc arrêté.")
    print("\n## Substitutions R2\n")
    for f in sorted(ICI.glob(f"reponses_{prefixe}_passe*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for q, t in tours(d):
            for x in t.get("substitutions_r2") or []:
                print(f"- passe {d['passe']} {q}.{t['message']} ({x['regle']}) : « {x['avant']} » -> « {x['apres']} »")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefixe")
    a = ap.parse_args()
    if a.prefixe:
        return main_final(a.prefixe)
    entete = ("| Passe / question | Tours | Coût (USD) | Coût par tour | Latence médiane (s) | Latence max (s) | "
              "Tours réécrits | dont C4 | dont C5 | Erreurs |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    tous = []
    print("## Coût, latence et réécritures\n")
    print(entete)
    for f in sorted(ICI.glob("reponses_passe*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        ts = [t for _, t in tours(d)]
        tous += ts
        print(ligne(f"passe {d['passe']}", ts))
        par_q: dict[str, list] = {}
        for q, t in tours(d):
            par_q.setdefault(q, []).append(t)
        for q, x in par_q.items():
            print(ligne(f"  {q}", x))
    print(ligne("**total**", tous))
    print("\nRéférence (mesurée sur les réponses finales du 05/10, `docs/metiers/mesures/effet_c5_v05_lecture.md`) : "
          "36 réponses sur 82 déclencheraient une réécriture avec le code de main, 55 sur 82 avec le candidat.")


if __name__ == "__main__":
    main()
