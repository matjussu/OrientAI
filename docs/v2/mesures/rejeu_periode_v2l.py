"""Rejeu du contrôle des libellés (`mal_nommes`) sur toutes les réponses archivées : le vérificateur de la v2k (c09c9364)
contre celui de la branche (période rattachée au montant le plus proche, lot v2l, constat 1 du banc v2k). Critère écrit
avant le run (Jarvis, ordre 2026-10-13-1305, b) : seuls les verdicts du cas « deux montants de périodes différentes dans
une même ligne » changent.

Corpus et valeurs : comme `rejeu_verificateur.py` (chaque ligne de `results/**/*.jsonl` qui porte une trace v2 ;
brouillons et réponse finale ; valeurs des outils de la conversation jusqu'à ce tour).
Usage : python docs/v2/mesures/rejeu_periode_v2l.py <verificateur_c09c9364.py>
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as neuf  # noqa: E402

spec = importlib.util.spec_from_file_location("verificateur_v2k", sys.argv[1])
ancien = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ancien)


def lecture(mod, texte, valeurs):
    r = mod.verifier(texte, valeurs)
    return sorted((round(c["valeur"], 2), c["unite"], c["ligne"], c["faute"])
                  for c in mod.mal_nommes(texte, r["adosses"], valeurs))


def plusieurs_montants(ligne: str) -> bool:
    return not ligne.strip().startswith("|") and sum(
        neuf._unit(m.group(3)) == "eur" for m in neuf._CLAIM.finditer(ligne)) >= 2


def main() -> int:
    convs = defaultdict(list)
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        for k, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if '"outils"' not in l:
                continue
            try:
                x = json.loads(l)
            except ValueError:
                continue
            t = x.get("trace") if isinstance(x, dict) else None
            if isinstance(t, dict) and isinstance(t.get("outils"), list):
                convs[(str(p.relative_to(RACINE)), x.get("id"))].append((x.get("turn") or 0, k, x))
    textes = releves_avant = releves_apres = diff = dans_le_cas = hors_cas = lignes_multi = 0
    sorties = []
    sens: dict = defaultdict(set)
    for (fichier, cid), tours in convs.items():
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            for texte in [*(t.get("brouillons") or []), x.get("answer") or ""]:
                if not texte:
                    continue
                textes += 1
                lignes_multi += sum(plusieurs_montants(lg) for lg in texte.split("\n"))
                a, b = lecture(ancien, texte, valeurs), lecture(neuf, texte, valeurs)
                releves_avant += len(a)
                releves_apres += len(b)
                if a == b:
                    continue
                diff += 1
                changees = set(a) ^ set(b)
                cas = all(plusieurs_montants(z[2]) for z in changees)
                dans_le_cas += cas
                hors_cas += not cas
                for z in set(a) - set(b):
                    sens[(z[2], z[0], z[3])].add("retire")
                for z in set(b) - set(a):
                    sens[(z[2], z[0], z[3])].add("AJOUTE")
                sorties.append(f"[{'cas' if cas else 'HORS CAS'}] {fichier} {cid} t{x.get('turn')}\n"
                               f"   v2k    : {[(v, u, f) for v, u, _, f in a]}\n"
                               f"   branche: {[(v, u, f) for v, u, _, f in b]}\n"
                               + "".join(f"   | {lg[:200]}\n" for lg in sorted({z[2] for z in changees})))
    print(f"conversations {len(convs)}, textes contrôlés {textes}, lignes à plusieurs montants {lignes_multi}, "
          f"montants mal nommés v2k {releves_avant} -> branche {releves_apres}, textes dont le verdict change {diff} "
          f"(dans le cas {dans_le_cas}, HORS CAS {hors_cas})\n")
    retires = sorted(k for k, v in sens.items() if v == {"retire"})
    ajoutes = sorted(k for k, v in sens.items() if "AJOUTE" in v)
    print(f"(ligne, montant) distincts : relevé retiré {len(retires)}, relevé AJOUTÉ {len(ajoutes)}\n")
    for titre, groupe in (("RETIRÉS", retires), ("AJOUTÉS", ajoutes)):
        print(f"== {titre}")
        for ligne, v, f in groupe:
            print(f"   {v:>9} € [{f}] | {ligne[:260]}")
        print()
    print("== DÉTAIL PAR TEXTE\n")
    print("\n".join(sorties))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
