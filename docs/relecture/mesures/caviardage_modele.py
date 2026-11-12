"""Caviardage règles puis modèle, sur le banc témoin JAMAIS lu (ordre 2026-11-12-1319) ; payant, sur go de Jarvis.

Une passe : `caviardage_temoin.jsonl` (150 cas), par `caviarder_avec_modele` (modèle de filtre de la prod). Puis, si le
go le couvre, `caviardage.jsonl` (300 cas, partiellement lu : chiffre secondaire). Les cibles de l'ordre : 0 fuite sur
e-mail, téléphone, adresse, numéro, nom ; prénom <= 2 % ; formations perdues <= 5 %.

Gardes (dans le code) : plafond dur `--plafond` USD, vérifié avant chaque appel ; arrêt après la première passe si son
artefact manque ou est incomplet, ou si elle a coûté plus de `--plafond-p1` USD. Une panne du modèle sur un cas compte
comme un cas sans modèle (le caviardage des règles), et le nombre de pannes est rapporté.

Usage : railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env PYTHONPATH=. \\
  ~/projets/OrientIA-wt-vitesse2/.venv/bin/python docs/relecture/mesures/caviardage_modele.py --plafond X --plafond-p1 Y \\
  --sortie results/relecture/<date>_caviardage_modele [--banc1]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.relecture import bancs  # noqa: E402
from src.relecture.caviardage_modele import caviarder_avec_modele  # noqa: E402


class Plafond(RuntimeError):
    pass


class Doublure:
    def __init__(self):
        self.chat = self
        self.releve = SimpleNamespace(appels=[])

    def complete(self, **kw):
        self.releve.appels.append(None)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"retirer": []}'))])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True, type=Path)
    ap.add_argument("--plafond", required=True, type=float)
    ap.add_argument("--plafond-p1", required=True, type=float)
    ap.add_argument("--banc1", action="store_true")
    ap.add_argument("--sec", action="store_true")
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    from src.v2.pipeline import MODELE_FILTRE
    if a.sec:
        client, cout = Doublure(), (lambda: 0.0)
    else:
        from mistralai.client import Mistral

        from src.eval.multiversion.comptage import ClientCompte, cout_facture
        from src.v2.pipeline import SERVEUR, TIMEOUT_MS
        client = ClientCompte(Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
        cout = lambda: cout_facture(client.releve) or 0.0  # noqa: E731
    etat = {"max_appel": 0.0, "pannes": 0, "journal": []}

    def fonction(question, reponse):
        avant = cout()
        if avant + max(etat["max_appel"], 0.0005) > a.plafond:
            raise Plafond(f"plafond {a.plafond} USD : {avant:.4f} dépensés")
        j = []
        r, ok = caviarder_avec_modele(client, MODELE_FILTRE, question, reponse, journal=j)
        etat["journal"].append({"question": question[:80], **(j[0] if j else {"brut": None, "gardes": []})})
        etat["max_appel"] = max(etat["max_appel"], cout() - avant)
        etat["pannes"] += not ok
        return r

    rapport = {"modele": MODELE_FILTRE, "plafond_usd": a.plafond, "passes": {}, "arret": None}

    def fin(arret=None) -> int:
        rapport["arret"], rapport["cout_total_usd"] = arret, round(cout(), 5)
        (a.sortie / "RAPPORT.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in rapport.items() if k != "detail"}, ensure_ascii=False, indent=1))
        return 0 if arret is None else 2

    passes = [("P1_temoin", "caviardage_temoin.jsonl")] + ([("P2_banc1", "caviardage.jsonl")] if a.banc1 else [])
    for nom, fichier in passes:
        debut, etat["pannes"], etat["journal"] = cout(), 0, []
        try:
            m = bancs.mesurer_caviardage(bancs.lire(fichier), fonction)
        except Plafond as e:
            return fin(str(e))
        detail = m.pop("detail")
        proposes = sum(len((json.loads(x["brut"]) if x["brut"] else {}).get("retirer", []) or []) for x in etat["journal"]
                       if x["brut"] and x["brut"].strip().startswith("{"))
        res = {**m, "pannes_modele": etat["pannes"], "cout_usd": round(cout() - debut, 5),
               "passages_proposes": proposes, "passages_gardes": sum(len(x["gardes"]) for x in etat["journal"])}
        (a.sortie / f"{nom}_journal.json").write_text(json.dumps(etat["journal"], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        if res["passages_gardes"] == 0 and not a.sec:
            rapport["passes"][nom] = res
            return fin(f"{nom} : le modèle n'a rien apporté ({proposes} passages proposés, 0 gardé) : instrument ou consigne à revoir")
        (a.sortie / f"{nom}.json").write_text(json.dumps({**res, "detail": detail}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        rapport["passes"][nom] = res
        if nom == "P1_temoin":
            if not (a.sortie / "P1_temoin.json").exists():
                return fin("P1 : artefact absent")
            if res["cout_usd"] > a.plafond_p1:
                return fin(f"P1 a coûté {res['cout_usd']} USD, au-delà de {a.plafond_p1}")
    return fin()


if __name__ == "__main__":
    sys.exit(main())
