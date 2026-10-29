"""Lecture de la recette du lot du vérificateur (REGLE.md de ce dossier), écrite avant son premier appel. 0 USD.

Sorties dans ce dossier (ou `--sortie`) :
- `lecture.json` : par bras et par tour, coût facturé, échéance et secours, latence du tour, durée et raisonnement de la
  1re rédaction, réécriture, phrases retirées, repères de fiche, noms écrits, citations ; puis les mesures du critère
  4 (échéances de B et C sur des tours où A n'en a pas ; rapport des médianes de la 1re rédaction, B/A et C/A) ;
- `a_relire.md` : par tour, ce que les critères 1 à 3 demandent de relire, et les trois réponses servies côte à côte.
Usage : .venv/bin/python results/multiversion/2026-10-29_recette_lot_chiffres/lire_recette.py [--dossier D] [--sortie S]
"""
from __future__ import annotations

import argparse
import json
import re
import statistics as st
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

BRAS = {"A": "v2r", "B": "v2r9", "C": "v2r9l"}


def charger(dossier: Path, version: str) -> dict:
    out = {}
    for banc in ("vertical", "lot_v2"):
        p = dossier / f"{version}__{banc}.jsonl"
        if p.exists():
            for ligne in p.read_text(encoding="utf-8").splitlines():
                x = json.loads(ligne)
                out[(x["id"], x.get("turn") or 0)] = x
    return out


def servi(x: dict) -> str:
    return re.sub(r"[ \t]+", " ", MARQUEUR.sub("", (x.get("answer") or "").split("\nSources :")[0])).strip()


def mesures(x: dict) -> dict:
    t = x["trace"]
    stops = [a for a in t.get("appels_modele") or [] if a.get("finish_reason") == "stop"]
    cd = t.get("chiffres_designes") or {}
    # Fournisseur réel de chaque appel au cerveau (ajout du 29/10 en cours de banc, demande de Jarvis ; ne change aucun
    # critère) : `ClientCompte` journalise le modèle demandé, `glm-5.3` chez Scaleway, `zai-glm-5-3` pour le secours
    # chez Mistral (`src/api/cerveau.py`, `_ChatCerveau.complete`). Un appel Scaleway en échec n'est pas journalisé ici.
    cerveau = [a for a in x.get("appels") or [] if a.get("type") in ("complete", "stream")]
    return {"appels_scaleway": sum(a["modele"] == "glm-5.3" for a in cerveau),
            "appels_secours_mistral": sum(a["modele"] == "zai-glm-5-3" for a in cerveau),
            "redaction_chez": (None if not stops else
                               "secours_mistral" if any(a["modele"] == "zai-glm-5-3" and a.get("fin") == "stop"
                                                        for a in cerveau) else "scaleway"),
            "cout_facture_usd": x.get("cout_facture_usd") or 0.0, "latence_s": x.get("latency_s"),
            "echeance": bool(t.get("echeance")), "secours": t.get("secours"),
            "redaction_s": stops[0]["secondes"] if stops else None,
            "raisonnement": stops[0].get("raisonnement") if stops else None,
            "reecrit": len([b for b in t.get("brouillons") or [] if b]) > 1,
            "phrases_retirees": len(t.get("phrases_retirees") or []) + len(cd.get("fragments_retires") or []),
            "reperes_fiche": (x.get("answer") or "").count(ch.FICHE), "noms_ecrits": len(cd.get("noms_ecrits") or []),
            "citations": cd.get("citations", 0), "erreur": x.get("error")}


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", default=str(ICI))
    a.add_argument("--sortie", default=str(ICI))
    args = a.parse_args()
    d = {b: charger(Path(args.dossier), v) for b, v in BRAS.items()}
    # les tours de la recette : ceux que les trois bras ont joués. Ajout du 29/10 après l'arrêt décidé par Jarvis à 36
    # tours : V-INF-21.0, joué par C seul quand le lanceur a été arrêté, n'a pas de A ni de B en face et sort de la lecture.
    cles = sorted(set(d["A"]) & set(d["B"]) & set(d["C"]))
    lecture, md = {"tours": {}}, ["# Recette du lot : à relire (REGLE.md, section 3)\n"]
    for k in cles:
        m = {b: mesures(d[b][k]) for b in BRAS if k in d[b]}
        lecture["tours"][f"{k[0]}.{k[1]}"] = m
        md.append(f"## {k[0]} tour {k[1]}\n")
        for b in ("B", "C"):
            if k not in d[b]:
                continue
            t = d[b][k]["trace"]
            cd = t.get("chiffres_designes") or {}
            md.append(f"### Bras {b} : phrases retirées, repères, noms écrits\n")
            for ph in (t.get("phrases_retirees") or []) + list(cd.get("fragments_retires") or []):
                md.append(f"- [retirée : juste ou non ? chiffre libre ?] {ph}")
            for ligne in (d[b][k].get("answer") or "").split("\n"):
                if ch.FICHE in ligne:
                    md.append(f"- [repère de fiche] {ligne.strip()}")
            for nn in cd.get("noms_ecrits") or []:
                md.append(f"- nom écrit : {nn['nom']} ({nn['id']})")
            md.append("")
        for b in BRAS:
            if k in d[b]:
                mm = m[b]
                md.append(f"**Bras {b} ({BRAS[b]})** : {mm['latence_s']} s, échéance {mm['echeance']}, secours "
                          f"{mm['secours']}\n\n{servi(d[b][k])}\n")
    tot = {}
    for b in BRAS:
        ms = [t[b] for t in lecture["tours"].values() if b in t]
        red = [x["redaction_s"] for x in ms if x["redaction_s"]]
        tot[b] = {"tours": len(ms), "cout_facture_usd": round(sum(x["cout_facture_usd"] for x in ms), 6),
                  "appels_scaleway": sum(x["appels_scaleway"] for x in ms),
                  "appels_secours_mistral": sum(x["appels_secours_mistral"] for x in ms),
                  "tours_avec_secours": sum(1 for x in ms if x["appels_secours_mistral"]),
                  "echeances": sum(x["echeance"] for x in ms), "erreurs": sum(1 for x in ms if x["erreur"]),
                  "reecrits": sum(x["reecrit"] for x in ms),
                  "phrases_retirees": sum(x["phrases_retirees"] for x in ms),
                  "reperes_fiche": sum(x["reperes_fiche"] for x in ms),
                  "redaction_mediane_s": st.median(red) if red else None,
                  "latence_mediane_s": st.median([x["latence_s"] for x in ms if x["latence_s"]] or [0])}
    critere4 = {}
    for b in ("B", "C"):
        propres = [k for k, t in lecture["tours"].items() if b in t and "A" in t and t[b]["echeance"]
                   and not t["A"]["echeance"]]
        ra, rb = tot["A"]["redaction_mediane_s"], tot[b]["redaction_mediane_s"]
        critere4[b] = {"echeances": tot[b]["echeances"], "echeances_A": tot["A"]["echeances"],
                       "echeances_sur_un_tour_sans_echeance_de_A": propres,
                       "redaction_mediane_rapport_a_A": round(rb / ra, 2) if ra and rb else None}
    lecture["total"], lecture["critere_4"] = tot, critere4
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / "lecture.json").write_text(json.dumps(lecture, ensure_ascii=False, indent=1), encoding="utf-8")
    (sortie / "a_relire.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"total": tot, "critere_4": critere4}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
