"""Lecture du rejeu du raisonnement (REGLE.md de ce dossier, section 2). 0 USD.

Par tour et par bras : chaque appel au cerveau (`appels_cerveau`), son aboutissement, sa durée, ses jetons de
raisonnement, la longueur de son texte ; puis le comptage lexical de la section 2.3 sur le texte de chaque appel, motifs
recopiés de la règle. Le classement des extraits (section 2.2) se fait à la lecture, dans le rapport, pas ici.
Sorties : `lecture.json` et un fichier texte par appel dans `raisonnements/` (pour la lecture).
Usage : .venv/bin/python results/multiversion/2026-10-29_rejeu_raisonnement/lire_rejeu.py [dossier du passage]
(défaut : ce dossier ; passage 2 : results/multiversion/2026-10-29_rejeu_raisonnement_p2)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ICI = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
BRAS = {"A": "v2r", "B": "v2r9"}
MOTIFS = {
    "libelles": r"libellé|label|notion|Taux d'accès|Places|Candidats|Texte publié|exact (name|wording)",
    "meme_proposition": r"même (phrase|proposition)|same (sentence|proposition|clause)|point-virgule|semicolon|chaque "
                        r"puce|each (bullet|item)|reprend|repeat the (id|identifier)|intertitre|heading|deux phrases|"
                        r"two sentences",
    "forme_jetons": r"\[\[|jeton|token|placeholder|@20\d\d|plage:|#|syntax|format",
}


def blocs(texte: str) -> list[str]:
    b = [x.strip() for x in re.split(r"\n\s*\n", texte) if x.strip()]
    if len(b) <= 1:
        b = [x.strip() for x in re.split(r"(?<=[.!?])\s+", texte) if x.strip()]
    return b


def compter(texte: str) -> dict:
    b = blocs(texte)
    n = len(b) or 1
    out = {k: round(sum(bool(re.search(m, x, re.I)) for x in b) / n, 3) for k, m in MOTIFS.items()}
    out["autre"] = round(sum(not any(re.search(m, x, re.I) for m in MOTIFS.values()) for x in b) / n, 3)
    out["blocs"] = len(b)
    return out


def main() -> int:
    (ICI / "raisonnements").mkdir(exist_ok=True)
    out = {}
    for bras, v in BRAS.items():
        f = ICI / f"{v}__vertical.jsonl"
        if not f.exists():
            continue
        for x in map(json.loads, f.open(encoding="utf-8")):
            cle = f"{x['id']}.{x['turn']}"
            appels = []
            for i, a in enumerate(x.get("appels_cerveau") or []):
                t = a.get("raisonnement_texte")
                if t is not None:
                    (ICI / "raisonnements" / f"{cle}_{bras}_{i}.txt").write_text(t, encoding="utf-8")
                appels.append({"rang": i, "fournisseur": a.get("fournisseur"), "secondes": a.get("secondes"),
                               "fin": a.get("fin"), "echec": a.get("echec"), "secours": a.get("secours"),
                               "jetons_raisonnement": a.get("raisonnement"), "sortie": a.get("sortie"),
                               "caracteres": None if t is None else len(t),
                               "comptage": None if not t else compter(t)})
            out.setdefault(cle, {})[bras] = {
                "latence_s": x["latency_s"], "erreur": (x.get("error") or "")[:120] or None,
                "secours": (x.get("trace") or {}).get("secours"), "cout_facture_usd": x.get("cout_facture_usd"),
                "longueur_reponse": len(x.get("answer") or ""), "appels": appels}
    (ICI / "lecture.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for cle, par in out.items():
        for bras, r in par.items():
            print(cle, bras, r["latence_s"], r["secours"], r["cout_facture_usd"])
            for a in r["appels"]:
                print("   ", a["rang"], a["fournisseur"], a["secondes"], a["fin"], a["echec"], a["jetons_raisonnement"],
                      a["caracteres"], a["comptage"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
