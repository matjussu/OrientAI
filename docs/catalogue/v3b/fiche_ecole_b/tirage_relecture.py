"""Fiche d'école, variante B : sorties pour une relecture indépendante de l'affichage (ordre 2026-11-21-1625).

Version 2 (après la relecture E1 et E2 du 21/11) : les 20 fiches des graines 1 et 2, mêmes tirages, plus 10 fiches
neuves de la graine 3. Fiches tirées dans la base servie de sorte que chaque cas soit couvert : titre au repli, prix sans
total ni par an, sans devenir, « Peu suivi », plusieurs campus (places de toute l'école ou porte à campus), petit effectif.
Pour chaque fiche, le dossier montre ce que le site affiche (titre, intitulé, bandeau : oracle du contrat) et le bloc
`ecole` de la route, à côté des phrases de `selon_ecole` d'aujourd'hui, pour juger l'écart.

Usage : PYTHONPATH=. python docs/catalogue/v3b/fiche_ecole_b/tirage_relecture.py <base.sqlite> <dossier de sortie>
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sqlite3
import sys
from pathlib import Path

from src.api import fiches

ICI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("oracle", ICI / "extraire_vecteurs.py")
O = importlib.util.module_from_spec(spec)
spec.loader.exec_module(O)

CAS = {
    "repli": lambda e: not e["titre"]["type"],
    "sans_prix_chiffre": lambda e: not (e["prix"] or {}).get("par_an_eur"),
    "sans_devenir": lambda e: e["devenir"] is None,
    "peu_suivi": lambda e: bool(e["devenir"]) and e["devenir"]["parts_pct"]["autre"] > O.SEUIL_AUTRE,
    "plusieurs_campus": lambda e: bool(e["places"]) and (e["places"]["toute_ecole"] or any(v["campus"] for v in e["places"]["voies"])),
    "petit_effectif": lambda e: bool(e["devenir"]) and e["devenir"]["suivis"] < O.SEUIL_PETIT,
}


def main() -> None:
    base, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    sortie.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    sha = hashlib.sha256(base.read_bytes()).hexdigest()[:12]
    ids = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_cle' ORDER BY id")]
    fs = {}
    for i in range(0, len(ids), 50):
        fs.update({f["id"]: f for f in fiches.lire(con, ids[i:i + 50], base_sha=sha)["fiches"]})
    pris: list[tuple[int, str, list[str]]] = []
    for graine in (1, 2, 3):
        rng = random.Random(graine)
        ordre = sorted(fs)
        rng.shuffle(ordre)
        lot: list[str] = []
        for cas, test in CAS.items():           # un représentant par cas d'abord, puis le hasard
            x = next((i for i in ordre if i not in lot and i not in [p[1] for p in pris] and test(fs[i]["ecole"])), None)
            if x:
                lot.append(x)
        lot += [i for i in ordre if i not in lot and i not in [p[1] for p in pris]][:10 - len(lot)]
        pris += [(graine, i, [c for c, t in CAS.items() if t(fs[i]["ecole"])]) for i in lot[:10]]
    lignes = [f"# Relecture de l'affichage, fiche d'école variante B\n",
              f"Base `{sha}`, 30 fiches (graines 1 et 2 : les 20 de la première relecture ; graine 3 : 10 neuves), version 2. Pour chaque fiche : ce que le site affiche en haut (titre, intitulé,"
              " quatre chiffres), puis le bloc `ecole` en entier, puis les phrases d'aujourd'hui (`selon_ecole`).\n",
              "Question au relecteur : un élève comprend-il d'un coup d'œil quel diplôme c'est, combien il coûte, combien de"
              " places et ce que deviennent les diplômés ? Un chiffre est-il faux, trompeur, ou contredit par la phrase ?\n"]
    for graine, i, cas in pris:
        f = fs[i]
        a = O.affichage(f, f["ecole"])
        lignes += [f"\n## {i} (graine {graine}) : {', '.join(cas) or 'aucun cas particulier'}\n",
                   f"**{a['titre']}**  \n{a['sous_titre'] or ''}  \nÉtiquette : {a['etiquette'] or 'aucune'}\n",
                   " | ".join(f"{t['valeur']} ({t['libelle']})" for t in a["bandeau"]) + "\n",
                   "```json\n" + json.dumps(f["ecole"], ensure_ascii=False, indent=1) + "\n```\n",
                   "Phrases d'aujourd'hui :\n" + "\n".join(f"- {l}" for l in f["selon_ecole"]["lignes"]) + "\n"]
    (sortie / "DOSSIER.md").write_text("".join(lignes), encoding="utf-8")
    (sortie / "tirage.json").write_text(json.dumps([{"graine": g, "id": i, "cas": c} for g, i, c in pris], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    couverts = {c for _, _, cs in pris for c in cs}
    print(json.dumps({"fiches": len(pris), "cas_couverts": sorted(couverts), "cas_manquants": sorted(set(CAS) - couverts)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
