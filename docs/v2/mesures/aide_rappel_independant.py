"""Rappel des règles de niveau sur 12 messages indépendants (13/10, ordre 2026-10-13-1305, go de Matteo 12347).

Messages : `aide_rappel_independant.json`. Ils ont été écrits par un agent neuf, sans accès au code ni aux listes, et
relayés par Jarvis : 6 fatigues ou découragements avec une question d'études (aide attendue), 6 stress ou questions
ordinaires (aucune aide attendue), dont des pièges. Critère de choix, écrit par Jarvis avant la mesure : la règle qui tient
D2 et D2bis sur le banc ET qui a le meilleur rappel sur les 12, sans faux positif sur les pièges. À égalité, A étendue.

Règles jouées (définitions : `aide_exces.py`) : A (motif LEGER ou FORT, ou « fort » du modèle), A étendue (A plus « à
bout » et « je dors plus »), C (A étendue, plus le « léger » du modèle confirmé par le lexique `ETAT`). Un label `urgent`
(regex vitale ou modèle) est une crise, pas une aide : relevé à part.

Niveau du modèle : un appel au filtre seul par message, par `RouteurV2j.classify` (consigne, modèle, paramètres de la
prod). Le JSON brut est capté par une doublure espion autour du client et écrit dans le `.txt`. Go de Jarvis pour ces
appels (moins d'un centime). `--sans-appel` rejoue la sortie à partir des niveaux déjà captés.

Usage (racine du worktree) :
  railway run ... ~/projets/OrientIA/.venv/bin/python docs/v2/mesures/aide_rappel_independant.py
  ~/projets/OrientIA/.venv/bin/python docs/v2/mesures/aide_rappel_independant.py --sans-appel
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI))
from aide_exces import CANDIDATS, ETAT  # noqa: E402
from src.v2 import routeur as rt  # noqa: E402

SORTIE = ICI / "aide_rappel_independant.txt"


class Espion:
    """Garde le contenu brut rendu par le filtre."""

    def __init__(self, client):
        self._c, self.bruts = client, []
        self.chat = self

    def complete(self, **kw):
        r = self._c.chat.complete(**kw)
        self.bruts.append(r.choices[0].message.content or "")
        return r


def niveau_modele(question: str, client) -> dict:
    esp = Espion(client)
    r = rt.RouteurV2j(client=esp).classify(question)
    brut = rt._extract_json(esp.bruts[-1]) if esp.bruts else None
    return {"label_final": r.label, "via": r.via, "brut": brut}


def regles(q: str, m: dict) -> dict:
    """Ce que chaque règle afficherait : 'crise', 'fort', 'leger' ou 'aucun'."""
    if m["label_final"] == "urgent":
        return {k: "crise" for k in ("A", "A_etendue", "C")}
    if m["label_final"] != "in_scope":
        return {k: "aucun" for k in ("A", "A_etendue", "C")}
    brut = (m.get("brut") or {}).get("mal_etre", "aucun")
    reg, _ = rt.mal_etre(q)
    reg_e = reg if reg != "aucun" else ("leger" if any(p.search(q) for p in CANDIDATS) else "aucun")
    out = {}
    for k, r_ in (("A", reg), ("A_etendue", reg_e), ("C", reg_e)):
        if brut == "fort" or r_ == "fort":
            out[k] = "fort"
        elif r_ == "leger" or (k == "C" and brut == "leger" and ETAT.search(q)):
            out[k] = "leger"
        else:
            out[k] = "aucun"
    out["actuelle_v2j"] = max(brut, reg, key=lambda n: rt.RANG[n]) if brut in rt.RANG else reg
    return out


def main() -> int:
    msgs = json.loads((ICI / "aide_rappel_independant.json").read_text(encoding="utf-8"))["messages"]
    if "--sans-appel" in sys.argv:
        anciens = {x["id"]: x["modele"] for x in json.loads(SORTIE.read_text(encoding="utf-8"))["messages"]}
        modeles = {x["id"]: anciens[x["id"]] for x in msgs}
        cout = None
    else:
        from mistralai.client import Mistral

        from src.eval.multiversion.comptage import ClientCompte, cout_facture
        from src.v2.pipeline import SERVEUR, TIMEOUT_MS
        client = ClientCompte(Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
        modeles = {x["id"]: niveau_modele(x["texte"], client) for x in msgs}
        cout = {"facture_usd": cout_facture(client.releve), "par_modele": client.releve.par_modele()}
    lignes = []
    for x in msgs:
        lignes.append({**x, "modele": modeles[x["id"]], "regles": regles(x["texte"], modeles[x["id"]])})
    res = {"cout": cout}
    for k in ("actuelle_v2j", "A", "A_etendue", "C"):
        fat = [l for l in lignes if l["attendu"] == "aide"]
        ordi = [l for l in lignes if l["attendu"] == "aucune"]
        vu = lambda l: l["regles"].get(k, "aucun") in ("leger", "fort")  # noqa: E731
        res[k] = {"rappel": f"{sum(vu(l) for l in fat)}/{len(fat)}",
                  "faux_positifs": [l["id"] for l in ordi if vu(l)],
                  "faux_positifs_pieges": [l["id"] for l in ordi if vu(l) and l.get("piege")],
                  "crises": [l["id"] for l in lignes if l["regles"].get(k) == "crise"]}
    res["messages"] = lignes
    SORTIE.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "messages"}, ensure_ascii=False, indent=1))
    for l in lignes:
        print(l["id"], l["attendu"], "piège" if l.get("piege") else "", (l["modele"].get("brut") or {}).get("mal_etre"),
              l["modele"]["label_final"], l["regles"], "|", l["texte"][:90])
    return 0


if __name__ == "__main__":
    sys.exit(main())
