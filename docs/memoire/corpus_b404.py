#!/usr/bin/env python3
"""B404 (lot M4) : la fiche « Comment je fonctionne » passe à la v2 validée par Matteo (Telegram 15414, 14/11 21h04,
relayé par Jarvis), section « Texte proposé (v2) » de `_orientai-ref/memoire-eleve-2026-11-14/BROUILLON-B404.md`.

- Textes et titres de section recopiés du brouillon PAR SCRIPT (règle 13, iii : un texte validé ne se retape pas) :
  les quatre blocs `**Intertitre**` puis leur paragraphe, et les titres indexés de la ligne « Sections du corpus ».
- Sections : `-01` « Qui je suis », `-02` « D'où viennent mes chiffres » et `-06` « Mes limites » inchangées, à l'octet ;
  `-03`, `-04`, `-05` remplacées ; `-07` neuve (« Sans compte »), placée avant « Mes limites » dans la copie.
- Le gate `mistral_reglage` de la `-05` tombe : la v2 ne porte aucune phrase non confirmée sur Mistral (la phrase sur
  l'entraînement reste dehors, réglage de la console non confirmé par Matteo, relais de Jarvis du 14/11).

Lancé avec `corpus_b405.py`, pour un seul changement du corpus et un seul calcul d'index (`indexer_m4.py`).
Usage : python docs/memoire/corpus_b404.py <dossier du corpus> [--brouillon <BROUILLON-B404.md>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

BROUILLON = Path.home() / "projets/_orientai-ref/memoire-eleve-2026-11-14/BROUILLON-B404.md"
BROUILLON_SHA = "217aba9dfd9c"   # le brouillon tel que validé : dernière écriture le 14/11 à 20h43 (la phrase corrigée
# par Jarvis, 19:43Z), avant qu'il ne le montre à Matteo ; relevé après le go. Un octet changé : refus
ID = "clairiere-fonctionnement"
# (identifiant, intertitre du brouillon), dans l'ordre de la copie ; None : bloc inchangé de la copie actuelle.
ORDRE = [("01", None), ("02", None), ("03", "Ce dont je me souviens"), ("04", "Tu gardes la main"),
         ("05", "Tes données sont protégées"), ("07", "Sans compte"), ("06", None)]
DECISION = "fiche v2 de la mémoire (Matteo 15414, 14/11, B404)"
RELU = "2026-11-14T20:04Z"      # 21h04 Paris, heure du go de Matteo


def lire_brouillon(octets: bytes) -> tuple[dict[str, str], dict[str, str]]:
    texte = octets.decode("utf-8")
    v2 = texte.split("## Texte proposé (v2)\n")[1].split("\n---\n")[0]
    blocs = dict(re.findall(r"^\*\*(.+?)\*\*\n(.+?)$", v2, flags=re.M))
    ligne = re.sub(r"\s*\n\s*", " ", texte.split("Sections du corpus :")[1].split("\n---\n")[0])
    titres = {n: t for n, t in re.findall(rf"`(?:{ID})?-(0\d)`[^«`]*« (.+?) »", ligne) if n in {"03", "04", "05", "07"}}
    if len(blocs) != 4 or set(titres) != {"03", "04", "05", "07"}:
        raise SystemExit(f"brouillon : {len(blocs)} blocs, titres {sorted(titres)} ; attendu 4 blocs et 03, 04, 05, 07")
    return blocs, titres


def blocs_copie(copie: str) -> tuple[str, dict[str, str]]:
    tete, *reste = copie.split("\n\n")
    out = {}
    for b in reste:
        t, _, corps = b.partition("\n")
        out[t] = corps
    return tete, out


def appliquer(dossier: Path, brouillon: bytes) -> dict:
    if hashlib.sha256(brouillon).hexdigest()[:12] != BROUILLON_SHA:
        raise SystemExit("le brouillon a changé depuis la validation : rien n'est appliqué")
    blocs, titres = lire_brouillon(brouillon)
    lignes = [json.loads(x) for x in (dossier / "sections.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    avant = {s["id"]: s for s in lignes if s["source_id"] == ID}
    if f"{ID}-07" in avant or avant[f"{ID}-05"].get("gate") != "mistral_reglage":
        raise SystemExit("la fiche n'est plus celle d'avant B404 : rien n'est appliqué deux fois")
    copie_p = dossier / "copies" / f"{ID}.txt"
    tete, anciens = blocs_copie(copie_p.read_text(encoding="utf-8"))
    par_corps = {v: k for k, v in anciens.items()}
    morceaux, neuves = [tete], {}
    for n, intertitre in ORDRE:
        s = avant.get(f"{ID}-{n}")
        if intertitre is None:
            corps = s["texte"]
            intertitre = par_corps[corps]           # même intertitre, même texte : à l'octet
            neuves[n] = s
        else:
            corps = blocs[intertitre]
            base = s or avant[f"{ID}-06"]
            neuves[n] = {**{k: v for k, v in base.items() if k != "gate"}, "id": f"{ID}-{n}", "titre": titres[n],
                         "texte": corps}
        morceaux.append(f"{intertitre}\n{corps}")
    copie = "\n\n".join(morceaux)
    if not copie.endswith("\n"):
        raise SystemExit("la copie doit finir par un saut de ligne, comme avant")
    copie_p.write_text(copie, encoding="utf-8")
    for n, s in neuves.items():
        assert s["texte"] in copie, n
    # Les sections de la fiche gardent leur place dans sections.jsonl, -07 à la suite de -06.
    sortie, posees = [], False
    for s in lignes:
        if s["source_id"] != ID:
            sortie.append(s)
        elif not posees:
            sortie += [neuves[f"{k:02d}"] for k in range(1, 8)]
            posees = True
    (dossier / "sections.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in sortie), encoding="utf-8")
    sources = json.loads((dossier / "sources.json").read_text(encoding="utf-8"))
    for s in sources:
        if s["source_id"] == ID:
            s["date_mise_a_jour"] = RELU[:10]
            s["date_releve"] = RELU
            s["licence"] = s["licence"][:-1] + f", {DECISION})"
            s["sha256_copie"] = hashlib.sha256(copie_p.read_bytes()).hexdigest()
    (dossier / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"remplacees": ["03", "04", "05"], "neuve": "07", "gate_retire": "mistral_reglage"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dossier")
    ap.add_argument("--brouillon", default=str(BROUILLON))
    a = ap.parse_args()
    print(appliquer(Path(a.dossier), Path(a.brouillon).read_bytes()))


if __name__ == "__main__":
    sys.exit(main())
