"""Revue humaine de 20 fiches avant le train 1 (Matteo 15569) : message Telegram, une entrée courte par fiche.

Usage : PYTHONPATH=. python docs/catalogue/revue/revue_20_fiches.py <base> <ids.json de session_catalogue> <sortie.txt> [graine]

Tirage stratifié par famille (graine écrite en tête du message, 15569 par défaut : le numéro de la demande de Matteo),
sur la base et le code du train : licences pro 4, M2 sans ancre 3, neuves du catalogue 2026 3, chiffres non publiés 2,
doubles diplômes 3, poursuites Onisep 3, métiers 2. Pour chaque fiche : numéro, nom, ce que Claire en dit (les premières
lignes de lire_fiche essentiel, ou de metiers, telles qu'elles sortent), ses sources et son lien. Matteo répond « ok » ou
par numéros.
"""
from __future__ import annotations

import json
import random
import re
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI))
from revue_affichage import familles  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

QUOTAS = {"licences_pro": 4, "m2_sans_ancre": 3, "neuves_catalogue_2026": 3, "chiffres_non_publies": 2,
          "doubles_diplomes": 3, "poursuites_onisep": 3, "metiers": 2}
NOMS = {"licences_pro": "Licence pro", "m2_sans_ancre": "M2 sans L1/M1 en base", "neuves_catalogue_2026": "Nouvelle 2026",
        "chiffres_non_publies": "Sans chiffres publiés", "doubles_diplomes": "Double diplôme",
        "poursuites_onisep": "Poursuites Onisep", "metiers": "Métier"}


def court(texte: str, n: int = 3, largeur: int = 230) -> list[str]:
    lignes = [x for x in texte.split("\n") if x.startswith("- ")][:n]
    return [x if len(x) <= largeur else x[:largeur - 1] + "…" for x in lignes]


def sources(texte: str) -> str:
    m = re.search(r"^Sources : (.*)$", texte, re.M)
    if not m:
        return "aucune source citée"
    noms = re.findall(r"S\d+ ([^;]+?)(?: ;|$)", m.group(1))
    return " ; ".join(n.split(",")[0].strip() for n in noms)[:200]


def main(base: Path, ids_json: Path, sortie: Path, graine: int) -> int:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fams = familles(con, json.loads(ids_json.read_text(encoding="utf-8")), random.Random(0))   # populations seules
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    o.activer_licence_pro()
    rng = random.Random(graine)
    blocs, n = [f"Revue de 20 fiches avant le train 1 (tirage par famille, graine {graine}). Réponds « ok » ou les "
                "numéros qui posent problème."], 0
    for fam, q in QUOTAS.items():
        population = fams[fam]["ids"]
        for x in rng.sample(sorted(population), q):
            n += 1
            if fam == "metiers":
                t = o.executer("metiers", {"metier": x}).texte
                entete = f"{n}. [{NOMS[fam]}] {x}"
                lignes = [y[:170] for y in t.split("\n")[1:4] if y.strip()]
                lien = ""
            else:
                t = o.executer("lire_fiche", {"id": x, "detail": False}).texte
                nom = re.sub(r"^\[fiche [^]]+\] ", "", t.split("\n")[0])[:160]
                entete = f"{n}. [{NOMS[fam]}] {nom}"
                lignes = [y for y in court(t, 2, 170) if "autre chiffre" not in y and "autres chiffres" not in y]
                if not lignes:     # rien d'autre en essentiel : la première ligne du détail
                    t = o.executer("lire_fiche", {"id": x, "detail": True}).texte
                    lignes = court(t, 1, 170)
                r = con.execute("SELECT lien_officiel FROM formation WHERE id = ?", (x,)).fetchone()
                lien = f"\n   lien : {r[0]}" if r and r[0] else ""
            blocs.append(entete + "\n" + "\n".join(f"   {y}" for y in lignes) + f"\n   sources : {sources(t)}" + lien
                         + f"\n   ({x})")
    # Messages Telegram de 4 096 caractères au plus, coupés entre deux fiches.
    messages, courant = [], ""
    for b in blocs:
        if courant and len(courant) + len(b) + 2 > 3900:
            messages.append(courant)
            courant = ""
        courant = f"{courant}\n\n{b}" if courant else b
    messages.append(courant)
    messages = [f"({i}/{len(messages)}) {m}" for i, m in enumerate(messages, 1)]
    sortie.write_text("\n\n=====\n\n".join(messages) + "\n", encoding="utf-8")
    print(len(messages), "messages", [len(m) for m in messages])
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 15569))
