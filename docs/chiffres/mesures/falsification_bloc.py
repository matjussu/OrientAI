"""B292 : test de falsification de la règle « un nom par bloc » et de l'ajout « prédécesseur gardé par son bloc » (demande
de Jarvis du 29/10 : même famille de tolérance que « la désignation au-dessus », qui acceptait 12,7 % de paires fausses
au test du 28/10). 0 USD ; base lue en lecture seule (lieux, `falsification_paires.par_id_leger`).

Matériau : celui de `falsification_paires.py`, inchangé (derniers brouillons v2l à v2r ; chaque chiffre à paire juste
et lisible de la formation A est remplacé par un jeton de valeur de A, paire vraie, ou de B, autre formation désignée
de la même réponse qui porte une valeur de même libellé visible et de même année, paire fausse ; ligne avec ses
marqueurs, ou marqueurs retirés).

Règle écrite avant le run. Une paire est ACCEPTÉE EN SILENCE quand le contrôle ne la relève pas (`valeurs_hors_phrase`
suspecte, `lieux_concurrents`) ET que le code n'écrit pas le nom de sa formation (`nommer`) : le lecteur n'a alors que
le texte pour savoir de quelle formation est le chiffre. Une paire fausse relevée, ou nommée par le code (le nom écrit
dit la vraie formation du chiffre, B285), n'est pas acceptée en silence ; les nommées sont comptées à part.
Configurations :
- `nom par proposition` (levier `nom_par_proposition`, ni règle du bloc, ni ajout du prédécesseur côté nom) : témoin,
  0 attendu pour les valeurs de formation ;
- `bloc` : règle « un nom par bloc », valeurs telles qu'elles sont (portée formation) ;
- `predecesseur` : la valeur du jeton est traitée comme une valeur de prédécesseur (copie de la valeur, portée
  `predecesseur`), avec le code du lot (gardée sans nom si son bloc parle de sa formation, sinon suspecte) ;
- `predecesseur strict` : la même chose avec la règle stricte d'avant l'ajout, pour comparaison (0 attendu) ;
- `les deux` : la moyenne n'a pas de sens ici, les deux familles portant sur des valeurs différentes : rendu comme la
  somme des deux comptes sur le même matériau.
Critère de Jarvis : une proportion de paires FAUSSES acceptées en silence non nulle, et la règle tombe.
Résultat (joué le 29/10 sur 4558bad8, `falsification_paires/resultat_bloc.json`) : marqueurs retirés, « bloc » 282
paires fausses sur 2 557 acceptées en silence (11,0 %), « prédécesseur » 282 (11,0 %) ; « nom par proposition » et
« prédécesseur strict » 0. Les deux règles ont été retirées du code (critère de Jarvis), avec le levier
`nom_par_proposition` : rejoué aujourd'hui, ce script donnerait « bloc » = « nom par proposition ».
Rejoué le 29/10 sur le nom distinctif (B288 bis, `resultat_nom_distinctif.json`, relevés lus par `controler`) :
marqueurs retirés, 0 paire fausse en silence sur 2 557 ; marqueurs gardés, 1 (l'artefact de fabrication du 28/10, le
jeton juste après le marqueur de sa propre formation). Coût du refus des noms ambigus : 161 paires vraies relevées au
lieu de 144 (marqueurs retirés), 171 au lieu de 147 (marqueurs gardés).
Usage : .venv/bin/python docs/chiffres/mesures/falsification_bloc.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from falsification_paires import _CLAIM, par_id_leger, tours  # noqa: E402
from rejeu_jetons import libelle_visible  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

SORTIE = Path(__file__).resolve().parent / "falsification_paires" / "resultat_bloc.json"


def silencieuse(texte: str, jeton: str, id_: str, valeurs, ids, par_id) -> str:
    """« relevee », « nommee » ou « silence »."""
    # les relevés du pipeline (`controler`, qui ajoute aux paires suspectes celles d'un nom ambigu) ; rejoué le 29/10
    # sur le nom distinctif, la 1re version de cette fonction ne lisait que `valeurs_hors_phrase` et comptait en silence
    # les valeurs que le contrôle rend suspectes
    v = ch.controler(texte, valeurs, None, ids, par_id)
    if any(r["jeton"] == jeton for r in v["valeurs_hors_phrase"] + v["lieux_concurrents"]):
        return "relevee"
    return "nommee" if any(e["id"] == id_ for e in ch.nommer(texte, valeurs, ids, par_id)[1]) else "silence"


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
                v_jeton = ch.resoudre(x_id, ch.analyser(f"{lib}{'@' + annee if annee else ''}")[0], valeurs)[0]
                if v_jeton is None:
                    continue
                pred = [dict(v, portee="predecesseur") if v is v_jeton else v for v in valeurs]
                if ch.classe_portee(v_jeton) != "formation":
                    continue           # le matériau ne porte que des valeurs de formation ; la classe est forcée plus bas
                for situation, lg in (("marqueurs", ligne_j), ("en_clair", ch.MARQUEUR_SIMPLE.sub("", ligne_j))):
                    texte = "\n".join(lignes[:k] + [lg] + lignes[k + 1:])
                    for config, vals, levier in (("nom par proposition", valeurs, "nom_par_proposition"),
                                                 ("bloc", valeurs, ""), ("predecesseur", pred, "")):
                        os.environ["ORIENTIA_SABOTAGE_V2"] = levier
                        r = silencieuse(texte, jeton, x_id, vals, ids, par_id)
                        cle = f"{sorte}|{situation}|{config}"
                        n[f"{cle}|total"] += 1
                        n[f"{cle}|{r}"] += 1
                        if sorte == "fausse" and r == "silence" and len(exemples[f"{situation}|{config}"]) < 12:
                            exemples[f"{situation}|{config}"].append({
                                "version": x.get("version"), "conv": x.get("id"), "tour": x.get("turn"), "vraie": a,
                                "jeton": jeton, "ligne": lg[:300],
                                "au_dessus": [lignes[j][:160] for j in range(max(0, k - 3), k)]})
                    # prédécesseur avec la règle stricte d'avant l'ajout : suspecte dès qu'elle est hors proposition
                    os.environ["ORIENTIA_SABOTAGE_V2"] = ""
                    hors = [h for h in ch.valeurs_hors_phrase(texte, pred) if h["jeton"] == jeton]
                    cle = f"{sorte}|{situation}|predecesseur strict"
                    n[f"{cle}|total"] += 1
                    strict_releve = bool(hors) or any(r["jeton"] == jeton
                                                      for r in ch.lieux_concurrents(texte, ids, par_id))
                    n[f"{cle}|{'relevee' if strict_releve else 'silence'}"] += 1
    os.environ["ORIENTIA_SABOTAGE_V2"] = ""
    taux = {}
    for cle in sorted({c.rsplit("|", 1)[0] for c in n}):
        t = n[f"{cle}|total"]
        taux[cle] = {"total": t, **{r: n[f"{cle}|{r}"] for r in ("relevee", "nommee", "silence")},
                     "part_silence": round(n[f"{cle}|silence"] / t, 4) if t else None}
    SORTIE.write_text(json.dumps({"taux": taux, "exemples_fausses_en_silence": exemples}, ensure_ascii=False,
                                 indent=1), encoding="utf-8")
    print(json.dumps(taux, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
