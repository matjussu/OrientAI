"""Test de falsification des tolérances de la règle de même proposition (arbitrage de Jarvis du 28/10, point 2). 0 USD.

Question : sur des paires FAUSSES fabriquées, combien la règle en accepte-t-elle, selon les tolérances actives ?
- R1 : la proposition désigne la formation du jeton, et elle seule ;
- R2 : sinon, la désignation la plus proche au-dessus (ligne ou intertitre du bloc) est elle seule ;
- R3 : sinon, le texte local nomme la formation en clair, et aucune autre formation rendue.
Le contrôle complet d'un jeton de valeur est `valeurs_hors_phrase` puis `lieux_concurrents` (les deux du pipeline).

Matériau (règle écrite avant le run) : derniers brouillons des versions v2l à v2r (archives d'octobre). Pour chaque
chiffre (%, €, places) dont la paire est juste et lisible (`etat_des_lieux.paires`), formation A : le nombre écrit est
remplacé dans sa ligne par un jeton de valeur `[[X#libellé visible]]`,
- X = A (paire vraie), ou X = B, une AUTRE formation désignée dans la même réponse qui porte une valeur de même libellé
  visible et de même année (paire fausse : le jeton se résout, la valeur écrite serait celle de B) ;
- situation « marqueurs » : la ligne garde ses marqueurs (la formation est désignée) ; situation « en clair » : les
  marqueurs de la ligne sont retirés (la formation n'est plus que nommée en clair, ou pas du tout).
Mesuré : part des paires fausses ACCEPTÉES (aucun relevé), et part des paires vraies acceptées, par configuration.
Le libellé visible est construit indépendamment du code (`rejeu_jetons.libelle_visible`). Les lieux viennent de la
base lue en lecture seule (table `lieu`, premier rang), sans charger les outils (construction en cours chez Claudette 1).

Usage : .venv/bin/python docs/chiffres/mesures/falsification_paires.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from rejeu_jetons import libelle_visible  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

VERSIONS = ("v2l", "v2n", "v2o", "v2p", "v2r")
# Passages du 28/10, archivés : `resultat_premier_passage.json` (R1 seule 0 ; R1+R2 au-dessus, puces sœurs comprises,
# 326 sur 2 570 marqueurs retirés ; R1+R2+R3 « nommée en clair » 807) ; `resultat_bloc_restreint.json` (R2 restreinte à
# l'intertitre et à la puce parente : 4, puis 2 avec un veto sur les noms d'autres formations). Les deux tolérances ont
# été retirées du code (critère de Jarvis : proportion non nulle) ; ce script mesure la règle stricte qui reste.
CONFIGS = {"regle stricte": ""}
BASE = RACINE / "data/processed/base_etape_c.sqlite"
_CLAIM = re.compile(r"(?<![\d.,])(\d{1,3}(?:[  ]\d{3})+|\d+)(?:[.,](\d+))?[  ]?(%|€|euros?\b|places?\b)", re.I)


def par_id_leger() -> dict:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    communes = {}
    for i, c in con.execute("SELECT id, commune FROM lieu ORDER BY id, rang"):
        communes.setdefault(i, c)
    return {i: {"id": i, "intitule": t, "etablissement": e, "type": ty, "espace": es, "specialite": sp,
                "commune": communes.get(i)}
            for i, t, e, ty, es, sp in con.execute("SELECT id, intitule, etablissement, type, espace, specialite "
                                                   "FROM formation")}


def tours():
    """Tours des versions retenues, fichier par fichier (mémoire basse), valeurs cumulées par conversation."""
    vus = set()
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        if not edl.MOIS.search(str(p)):
            continue
        convs = defaultdict(list)
        for k, ligne in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if '"outils"' not in ligne:
                continue
            x = json.loads(ligne)
            if isinstance(x.get("trace"), dict) and x.get("version") in VERSIONS:
                convs[x.get("id")].append(x)
        for cid, xs in convs.items():
            valeurs = []
            for x in sorted(xs, key=lambda z: z.get("turn") or 0):
                valeurs = valeurs + [v for o in x["trace"]["outils"] for v in (o.get("valeurs") or [])]
                b = [y for y in (x["trace"].get("brouillons") or []) if y]
                if not b:
                    continue
                h = hashlib.sha256(b[0].encode()).hexdigest()
                if h in vus:
                    continue
                vus.add(h)
                yield x, b[-1], list(valeurs)


def releve(texte: str, jeton: str, valeurs, ids, par_id) -> bool:
    return any(r["jeton"] == jeton for r in ch.valeurs_hors_phrase(texte, valeurs)) or \
        any(r["jeton"] == jeton for r in ch.lieux_concurrents(texte, ids, par_id))


def main() -> int:
    par_id = par_id_leger()
    n = Counter()
    exemples = defaultdict(list)
    for x, b, valeurs in tours():
        ids = list(dict.fromkeys(v["id"] for v in valeurs))
        designes = list(dict.fromkeys(MARQUEUR.findall(b)))
        eleve = vf.chiffres_eleve(edl.messages_eleve(x))
        lignes = b.split("\n")
        for p in edl.paires(b, valeurs, eleve):
            if p["statut"] != "juste" or p["unite"] not in ("pct", "eur", "places"):
                continue
            a = next((i for i in p["candidats"] if any(
                v["id"] == i and v["unite"] == p["unite"] and abs(v["valeur"] - p["valeur"]) <= vf.TOLERANCE[p["unite"]]
                for v in valeurs)), None)
            if a is None:
                continue
            va = next(v for v in valeurs if v["id"] == a and v["unite"] == p["unite"]
                      and abs(v["valeur"] - p["valeur"]) <= vf.TOLERANCE[p["unite"]])
            lib, annee = libelle_visible(va), va["cle"].partition("@")[2]
            if not lib:
                continue
            autres = [bb for bb in designes if bb != a and any(
                v["id"] == bb and libelle_visible(v) == lib and v["cle"].partition("@")[2] == annee for v in valeurs)]
            k = next((i for i, lg in enumerate(lignes) if lg.strip() == p["ligne"]), None)
            if k is None:
                continue
            m = next((m for m in _CLAIM.finditer(lignes[k]) if abs(vf._to_float(m.group(1), m.group(2))
                                                                  - p["valeur"]) < 1e-9), None)
            if m is None:
                continue
            for x_id, sorte in [(a, "vraie")] + ([(autres[0], "fausse")] if autres else []):
                jeton = f"[[{x_id}#{lib}{'@' + annee if annee else ''}]]"
                ligne_j = lignes[k][:m.start()] + jeton + lignes[k][m.end():]
                for situation, lg in (("marqueurs", ligne_j), ("en_clair", ch.MARQUEUR_SIMPLE.sub("", ligne_j))):
                    texte = "\n".join(lignes[:k] + [lg] + lignes[k + 1:])
                    for nom, leviers in CONFIGS.items():
                        os.environ["ORIENTIA_SABOTAGE_V2"] = leviers
                        accepte = not releve(texte, jeton, valeurs, ids, par_id)
                        n[f"{sorte}|{situation}|{nom}|total"] += 1
                        n[f"{sorte}|{situation}|{nom}|acceptees"] += accepte
                        if sorte == "fausse" and accepte and len(exemples[f"{situation}|{nom}"]) < 15:
                            exemples[f"{situation}|{nom}"].append({"version": x.get("version"), "conv": x.get("id"),
                                                                   "tour": x.get("turn"), "vraie": a, "jeton": jeton,
                                                                   "ligne": lg[:300]})
    os.environ["ORIENTIA_SABOTAGE_V2"] = ""
    taux = {}
    for cle in sorted({c.rsplit("|", 1)[0] for c in n}):
        t = n[f"{cle}|total"]
        taux[cle] = {"total": t, "acceptees": n[f"{cle}|acceptees"],
                     "part": round(n[f"{cle}|acceptees"] / t, 4) if t else None}
    out = {"taux": taux, "exemples_fausses_acceptees": exemples}
    dossier = RACINE / "docs/chiffres/mesures/falsification_paires"
    dossier.mkdir(exist_ok=True)
    (dossier / "resultat.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(taux, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
