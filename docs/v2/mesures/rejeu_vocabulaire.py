"""Rejeu des contrôles complets (`Pipeline._controler`, métiers compris) sur les brouillons archivés des démos, avec
les motifs du vérificateur d'avant le lot v2 (« ma base » seul) puis avec les motifs élargis à « mes sources » (v7).
Même code, même état : seule la lecture de ces cinq motifs change. Critère : un verdict ne change que sur un brouillon
qui écrit « mes sources ».

Corpus : `results/demo/*/reponses_*.json` (conversations, tours, outils, brouillons). Harnais :
`docs/metiers/mesures/rejeu_banc_0710.py` (`Rejeu`), outils ré-exécutés sur la base locale.
Usage : PYTHONPATH=. python docs/v2/mesures/rejeu_vocabulaire.py [--temoin]
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

spec = importlib.util.spec_from_file_location("rejeu_0710", RACINE / "docs/metiers/mesures/rejeu_banc_0710.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

NEUFS = {k: getattr(vf, k) for k in ("_RESTRICTION_VOIE", "_ABSENCE_BASE", "_LIMITE_TEXTE", "_COMPTE_APPROCHE",
                                     "_LIMITE_LISTE_METIERS")}
ANCIENS = {
    "_RESTRICTION_VOIE": re.compile(r"\breli|\bma base\b|\bparmi\b|\blimit"),
    "_ABSENCE_BASE": re.compile(r"pas (?:encore )?reli|n'est pas dans ma base|ne figure pas dans ma base|pas dans ma base"
                                r"|je n'ai pas (?:ce|de|le) metier|n'existe pas dans ma base|ma base ne (?:porte|contient)"),
    "_LIMITE_TEXTE": re.compile(r"se limite aux formations de ma base", re.I),
    "_COMPTE_APPROCHE": re.compile(vf._COMPTE_APPROCHE.pattern.replace("|dans mes sources", ""),
                                   vf._COMPTE_APPROCHE.flags),
    "_LIMITE_LISTE_METIERS": re.compile(r"dans ma base|reli"),
}


def poser(motifs: dict) -> None:
    for k, v in motifs.items():
        setattr(vf, k, v)


# Témoin positif (`--temoin`) : des motifs qui prennent tout. Si le harnais ne voit alors aucun changement, son zéro ne
# prouve rien.
TEMOIN = {**{k: re.compile(r"") for k in NEUFS}, "_COMPTE_APPROCHE": vf._COMPTE_APPROCHE}   # celui-ci lit un groupe


def main() -> int:
    global NEUFS
    if "--temoin" in sys.argv:
        NEUFS = TEMOIN
    r = m.Rejeu()
    brouillons = changes = hors_critere = 0
    sorties = []
    for f in sorted((RACINE / "results/demo").glob("*/reponses_*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for c in d.get("conversations") or []:
            etat = EtatConversation()
            for i, t in enumerate(c.get("tours") or [], 1):
                etat.messages_eleve.append(t.get("question") or "")
                for o in t.get("outils") or []:
                    if o.get("execute", True):
                        r.executer(o, etat)
                for b in t.get("brouillons") or []:
                    brouillons += 1
                    poser(ANCIENS)
                    a = r.controler(b, etat, t["outils"])
                    poser(NEUFS)
                    n = r.controler(b, etat, t["outils"])
                    if (a["actifs"], a["trace"]) != (n["actifs"], n["trace"]):
                        changes += 1
                        dans = "mes sources" in b
                        hors_critere += not dans
                        sorties.append(f"[{'mes sources' if dans else 'HORS CRITERE'}] {f.parent.name} {c.get('id')}.{i}\n"
                                       f"   avant : {json.dumps(a['actifs'], ensure_ascii=False)[:400]}\n"
                                       f"   après : {json.dumps(n['actifs'], ensure_ascii=False)[:400]}")
                etat.historique += [{"role": "user", "content": t.get("question") or ""},
                                    {"role": "assistant", "content": t.get("reponse") or ""}]
    print(f"brouillons contrôlés {brouillons}, verdicts changés {changes}, hors critère {hors_critere}, "
          f"outils en échec (relus de l'archive) {len(r.echecs)}\n")
    print("\n".join(sorties))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
