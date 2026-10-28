"""Lecture de l'éclaireur ciblé (REGLE.md de ce dossier), écrite avant son premier appel. 0 USD.

Sorties dans ce dossier (ou dans `--sortie`) :
- `lecture.json` : coût facturé, réécritures et leur relevé, échéances, secours, latences, contre la v2r ;
- `a_relire_criteres.md` : par tour, ce que chaque critère demande de relire :
  (1) chaque phrase retirée, avec son motif (chiffre libre ou non : le critère est hors chiffres libres), et chaque
      repère « chiffre à vérifier sur sa fiche officielle » ;
  (2) la réponse v2r9 servie et la réponse v2r du même tour, côte à côte, pour la relecture des pertes (Claudette 2,
      puis Jarvis) ;
  (3) chaque chiffre rendu par le code (jetons, noms écrits par B285, citations), avec sa phrase servie, pour la
      relecture des paires.
Usage : .venv/bin/python results/multiversion/2026-10-28_eclaireur_chiffres_cible/lire_cible.py [--dossier D] [--sortie S]
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

REF = RACINE / "results/multiversion/2026-10-28_recette_v2r"
IDS = ("V-INF-05", "V-INF-10", "V-INF-11", "V-MAT-02", "PIE-02", "V-SAN-19")
RELEVES = ("chiffres_libres", "jetons_invalides", "lieux_concurrents", "valeurs_hors_phrase", "valeurs_a_nommer")


def charger(dossier: Path, version: str) -> dict:
    out = {}
    for banc in ("vertical", "lot_v2"):
        p = dossier / f"{version}__{banc}.jsonl"
        if p.exists():
            for ligne in p.read_text(encoding="utf-8").splitlines():
                x = json.loads(ligne)
                if x.get("id") in IDS:
                    out[(x["id"], x.get("turn") or 0)] = x
    return out


def servi(x: dict) -> str:
    return re.sub(r"[ \t]+", " ", MARQUEUR.sub("", (x.get("answer") or "").split("\nSources :")[0])).strip()


def cout(x: dict) -> float:
    return x.get("cout_facture_usd") or (x.get("trace") or {}).get("cout_facture_usd") or 0.0


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", default=str(ICI))
    a.add_argument("--sortie", default=str(ICI))
    args = a.parse_args()
    v9, v2r = charger(Path(args.dossier), "v2r9"), charger(REF, "v2r")
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    lecture, md = {"tours": {}}, ["# Éclaireur ciblé : à relire pour le critère d'entrée (REGLE.md, section 2)\n"]
    for cle in sorted(v9):
        x, r = v9[cle], v2r.get(cle)
        t = x["trace"]
        verifs = t.get("verifications") or []
        cd = t.get("chiffres_designes") or {}
        retirees = t.get("phrases_retirees") or []
        reponse = x.get("answer") or ""
        valeurs = [v for o in t.get("outils") or [] for v in (o.get("valeurs") or [])]
        lecture["tours"][f"{cle[0]}.{cle[1]}"] = {
            "cout_facture_usd": cout(x), "cout_v2r_usd": cout(r) if r else None,
            "latence_s": x.get("latency_s"), "latence_v2r_s": r.get("latency_s") if r else None,
            "reecrit": len([b for b in t.get("brouillons") or [] if b]) > 1,
            "releves_1er_brouillon": {k: len(verifs[0].get(k) or []) for k in RELEVES} if verifs else {},
            "echeance": bool(t.get("echeance")), "secours": t.get("secours"),
            "phrases_retirees": len(retirees), "fragments_retires": len(cd.get("fragments_retires") or []),
            "reperes_fiche": reponse.count(ch.FICHE), "noms_ecrits": len(cd.get("noms_ecrits") or []),
            "citations": cd.get("citations", 0), "chiffres_ecrits": cd.get("ecrits", 0)}
        md.append(f"## {cle[0]} tour {cle[1]}\n")
        md.append("### (1) Phrases retirées et repères de fiche\n")
        for ph in retirees + list(cd.get("fragments_retires") or []):
            motif = "chiffre libre (hors critère)" if ch.libres(ph, valeurs, None) else "À RELIRE : juste ou non ?"
            md.append(f"- [{motif}] {ph}")
        for ligne in reponse.split("\n"):
            if ch.FICHE in ligne:
                md.append(f"- [repère de fiche : la valeur pouvait-elle être désignée juste ?] {ligne.strip()}")
        md.append("\n### (3) Chiffres rendus par le code : la formation et la notion dites sont-elles celles du jeton ?\n")
        for n in cd.get("noms_ecrits") or []:
            md.append(f"- nom écrit par le code : {n['nom']} ({n['id']})")
        md.append(f"- {cd.get('ecrits', 0)} valeurs écrites, {cd.get('citations', 0)} citations : relire la réponse "
                  f"servie ci-dessous, chiffre par chiffre.")
        md.append("\n### (2) Réponses côte à côte\n")
        md.append(f"**v2r9 (servie)**\n\n{servi(x)}\n")
        md.append(f"**v2r (même tour)**\n\n{servi(r) if r else '(absente)'}\n")
    tours = list(lecture["tours"].values())
    lecture["total"] = {
        "tours": len(tours), "cout_facture_usd": round(sum(t["cout_facture_usd"] for t in tours), 6),
        "cout_v2r_usd": round(sum(t["cout_v2r_usd"] or 0 for t in tours), 6),
        "reecrits": sum(t["reecrit"] for t in tours), "echeances": sum(t["echeance"] for t in tours),
        "phrases_retirees": sum(t["phrases_retirees"] + t["fragments_retires"] for t in tours),
        "reperes_fiche": sum(t["reperes_fiche"] for t in tours),
        "latence_mediane_s": statistics.median([t["latence_s"] for t in tours if t["latence_s"]] or [0]),
        "latence_mediane_v2r_s": statistics.median([t["latence_v2r_s"] for t in tours if t["latence_v2r_s"]] or [0])}
    (sortie / "lecture.json").write_text(json.dumps(lecture, ensure_ascii=False, indent=1), encoding="utf-8")
    (sortie / "a_relire_criteres.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(lecture["total"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
