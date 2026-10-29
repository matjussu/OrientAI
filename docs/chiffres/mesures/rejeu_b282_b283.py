"""Rejeu des archives avant le code de B282 et B283 (plan de Jarvis du 28/10, point 4). Hors ligne, 0 USD.

Question : sur les réponses d'octobre (dernier brouillon de chaque tour, versions v2l à v2r, comme
`faux_positifs_libres.py`), que changeraient les deux exemptions proposées au contrôle « aucun chiffre libre »
(`chiffres.libres`) ? Règles écrites avant le run :
- B283, fraction redite de l'élève : un chiffre relevé, fraction orale ou pourcentage, dont la valeur est celle d'une
  fraction d'un message de l'élève (même N/D ; pourcentage à 0,5 point de N/D) n'est plus un chiffre libre ;
- B282, compte de vœux : un effectif « N vœux » n'est plus un chiffre libre si N est le nombre de formations distinctes
  désignées dans sa phrase (marqueurs, jetons, identifiants d'une fourchette).
- B281, fraction après « de ses » ou « de nos » : chaque fraction en mots ainsi écrite, que le contrôle ne lisait pas,
  est rendue avec sa phrase (ce que le contrôle relèvera de plus).
Joué sur une copie `git archive` du code d'avant (54c1810e), où `chiffres.libres` n'a pas encore les règles ; rejoué
ensuite sur le code de 5224cee7, où les exemptions comptées ici doivent être déjà faites (0 de plus) : c'est le témoin
que le code applique la règle mesurée, et elle seule.
Chaque exemption est rendue avec sa phrase et, pour B283, le message de l'élève, pour relecture une à une : une
exemption qui couvre un chiffre faux (fraction inventée qui coïncide, compte qui ne compte pas les formations dites)
est une paire fausse acceptée, et la règle tombe.
Usage : .venv/bin/python docs/chiffres/mesures/rejeu_b282_b283.py
"""
from __future__ import annotations

import json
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

VERSIONS = ("v2l", "v2n", "v2o", "v2p", "v2r", "v2r9")     # v2r9 : les deux cas de l'éclaireur (témoins positifs)
SORTIE = Path(__file__).resolve().parent / "rejeu_b282_b283.json"
SES = re.compile(vf._QUALIF + r"\b(?:la\s+)?(?P<f>" + "|".join(vf._VALEUR_MOT) + r")\s+(?:de ses|de nos)\s+"
                 r"(?:\w+\s+)?(?P<nom>" + vf._PERSONNES + r")\b", re.IGNORECASE)
VOEUX = re.compile(r"(?<![\d.,])(\d+)\s+v(?:oe|œ)ux\b", re.IGNORECASE)


def fractions_eleve(messages: list[str]) -> list[float]:
    return [c.value for m in messages for c in vf.chiffres(m) if vf.est_fraction(c.unit)]


def b283(c: dict, eleve_frac: list[float]) -> bool:
    if vf.est_fraction(c["unite"]):
        return any(abs(c["valeur"] - f) <= 1e-6 for f in eleve_frac)
    return c["unite"] == "pct" and any(abs(c["valeur"] - f) <= 0.5 for f in eleve_frac)


def ids_de_la_phrase(ph: str) -> set[str]:
    ids = set(ch.MARQUEUR_SIMPLE_ID.findall(ph)) | {m.group(1) for m in ch.JETON.finditer(ph)}
    ids |= {m.group(1) for m in ch.VALEUR.finditer(ph) if not ch.est_ensemble(m.group(1))}
    for m in ch.PLAGE.finditer(ph):
        ids |= {x.strip() for x in m.group(1).split(",")}
    return ids


def b282(c: dict, texte: str) -> bool:
    """Lu sur le texte NON masqué (1er run du 29/10 : lu sur la ligne masquée, où la fourchette a disparu, la règle
    n'exemptait rien), la phrase devant être celle du chiffre relevé."""
    if c["unite"] != "effectif":
        return False
    for ligne in texte.split("\n"):
        for ph in vf._PHRASE.split(ligne):
            for m in VOEUX.finditer(ph):
                if (float(m.group(1)) == c["valeur"] and len(ids_de_la_phrase(ph)) == c["valeur"]
                        and ch.masquer(ph).strip() in (c.get("ligne") or "")):
                    return True
    return False


def main() -> int:
    n, exemptes = Counter(), []
    vus: set[str] = set()
    for (fichier, cid), tours in sorted(edl.corpus().items()):
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            b = [y for y in (t.get("brouillons") or []) if y]
            # le texte que le nettoyage a reçu : le 1er brouillon en cas de secours (1er run du 29/10 : toujours le
            # dernier, et le cas V-SAN-20.1, servi par le secours, manquait)
            texte = b[0] if t.get("secours") == "brouillon" else b[-1] if b else None
            if not b or x.get("version") not in VERSIONS or texte in vus:
                continue
            vus.add(texte)
            messages = edl.messages_eleve(x)
            eleve = vf.chiffres_eleve(messages)
            frac = fractions_eleve(messages)
            n["tours"] += 1
            for ligne in ch.masquer(texte).splitlines():
                for m in SES.finditer(ligne):
                    n["lus_B281"] += 1
                    exemptes.append({"regle": "B281", "fichier": fichier, "tour": f"{cid}.{x.get('turn')}",
                                     "chiffre": m.group(0), "ligne": ligne, "eleve": None})
            for c in ch.libres(texte, valeurs, eleve):
                n["chiffres_libres"] += 1
                for regle, ok in (("B283", b283(c, frac)), ("B282", b282(c, texte))):
                    if ok:
                        n[f"exemptes_{regle}"] += 1
                        exemptes.append({"regle": regle, "fichier": fichier, "tour": f"{cid}.{x.get('turn')}",
                                         "chiffre": vf._fmt(c["valeur"], c["unite"]), "ligne": c.get("ligne"),
                                         "eleve": messages[-1][:300] if regle == "B283" else None})
    SORTIE.write_text(json.dumps({"comptes": dict(n), "exemptes": exemptes}, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    print(json.dumps(dict(n), ensure_ascii=False, indent=1))
    for e in exemptes:
        print(e["regle"], e["tour"], e["chiffre"], "|", (e["ligne"] or "")[:160], "| élève :", (e["eleve"] or "")[:120])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
