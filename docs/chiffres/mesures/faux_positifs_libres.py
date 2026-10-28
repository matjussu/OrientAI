"""Faux positifs du contrôle « aucun chiffre libre » de la v9 (risque soulevé par Matteo 13723, demande de Jarvis du
28/10). Hors ligne, 0 USD.

Question : sur les réponses finales d'octobre (dernier brouillon, phrases servies), quelles phrases le contrôle
`chiffres.libres` relèverait-il, et combien sont justes sans pouvoir s'écrire par un jeton (donc réécrites ou retirées à
tort) ?

Classement de chaque chiffre relevé (règle écrite avant le run) :
- `fiche_paire_lisible` : adossé à une valeur de formation, et le marqueur qui le précède ou le suit dans sa phrase
  porte cette valeur : chiffre de fiche, attendu, s'écrit par un jeton ;
- `fiche_sans_marqueur` : adossé à une valeur de formation, sans marqueur porteur dans la phrase : chiffre de fiche
  écrit avec le nom en clair, OU coïncidence (compte, répartition, calcul qui tombe sur une valeur) ; relu à la main sur
  échantillon ;
- non adossé (déjà relevé par le vérificateur d'aujourd'hui) : famille de `etat_des_lieux.famille_non_adosse`.
Phrases servies : on ne compte que les chiffres dont la ligne (marqueurs retirés) figure dans la réponse servie.

Usage : .venv/bin/python docs/chiffres/mesures/faux_positifs_libres.py
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

VERSIONS = ("v2l", "v2n", "v2o", "v2p", "v2r")      # prompt v7.1 et v8, versions servies ou candidates (v2q exclue)
SORTIE = Path(__file__).resolve().parent / "faux_positifs_libres"


def _sans_marqueurs(t: str) -> str:
    return re.sub(r"\s+", " ", MARQUEUR.sub("", t or "")).strip()


def main() -> int:
    convs = edl.corpus()
    vus: set[str] = set()
    n = Counter()
    sans_marqueur = []
    for (fichier, cid), tours in sorted(convs.items()):
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            b = [y for y in (t.get("brouillons") or []) if y]
            if not b or x.get("version") not in VERSIONS or b[0] in vus:
                continue
            vus.add(b[0])
            servi = _sans_marqueurs((x.get("answer") or "").split("\nSources :")[0])
            eleve = vf.chiffres_eleve(edl.messages_eleve(x))
            textes_outils = [o.get("texte") or "" for o in t["outils"]]
            nombres_outils = edl._nombres_texte(textes_outils)
            n["tours"] += 1
            phrases_relevees = set()
            par_paire = {(round(p["valeur"], 2), p["unite"], p["segment"]): p for p in edl.paires(b[-1], valeurs, eleve)}
            for ligne in b[-1].split("\n"):
                if not _sans_marqueurs(ligne) or _sans_marqueurs(ligne) not in servi:
                    continue
                for ph in vf._PHRASE.split(ligne):
                    if not ph.strip():
                        continue
                    n["phrases_servies"] += 1
                    libres = ch.libres(ph, valeurs, eleve)
                    if not libres:
                        continue
                    phrases_relevees.add(ph.strip())
                    n["phrases_relevees"] += 1
                    classes = set()
                    for c in libres:
                        n["chiffres_releves"] += 1
                        if c in vf.verifier(ch.masquer(ph), valeurs, eleve)["non_adosses"]:
                            f = edl.famille_non_adosse(c, valeurs, nombres_outils)
                            cl = f"non_adosse_{f}"
                        else:
                            juste = any(p["statut"] == "juste" and abs(p["valeur"] - c["valeur"]) < 1e-6
                                        and p["unite"] == c["unite"] and p["segment"] in ph
                                        for p in par_paire.values())
                            cl = "fiche_paire_lisible" if juste else "fiche_sans_marqueur"
                            if not juste:
                                sans_marqueur.append({"fichier": fichier, "conv": cid, "tour": x.get("turn"),
                                                      "version": x.get("version"), "valeur": c["valeur"],
                                                      "unite": c["unite"], "phrase": ph.strip()[:400],
                                                      "porteurs": sorted({p["id"] for p in c["porteurs"]})[:4],
                                                      "cles": sorted({p["cle"] for p in c["porteurs"]})[:4]})
                        n[cl] += 1
                        classes.add(cl)
                    n["phrases_" + ("+".join(sorted(classes)) if len(classes) < 3 else "melange")] += 1
            n["tours_avec_releve"] += bool(phrases_relevees)
    random.Random(20261028).shuffle(sans_marqueur)
    SORTIE.mkdir(exist_ok=True)
    (SORTIE / "resume.json").write_text(json.dumps(dict(sorted(n.items())), ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    (SORTIE / "fiche_sans_marqueur_tirage.json").write_text(json.dumps(sans_marqueur[:60], ensure_ascii=False, indent=1),
                                                            encoding="utf-8")
    print(json.dumps(dict(sorted(n.items())), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
