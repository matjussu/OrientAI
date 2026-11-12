"""Caviardage : mesure des deux pistes (ordre 2026-11-12-1319, go payant de Jarvis du 12/11 à 16h37, plafond dur 0,30 USD).

- piste `candidats` : question fermée sur des candidats proposés par le code (`src/relecture/caviardage_candidats.py`),
  modèle de filtre de la prod (`mistral-small-2603`) ;
- piste `fort` : la consigne actuelle (`src/relecture/caviardage_modele.py`) sur un modèle plus fort, `mistral-large-2512`
  (même point d'accès UE ; tarif du dépôt 0,5 / 1,5 USD par million de jetons, lu le 23/09, version non précisée).

Une passe = une piste sur un banc. Le registre des coûts (`--registre`) est partagé entre les passes : le plafond dur
porte sur l'ENSEMBLE ; aucun appel ne part s'il pouvait le dépasser. Après la première passe d'une piste, arrêt de cette
piste si elle a coûté plus de 0,08 USD. Journal brut par cas ; arrêt si le modèle n'a rien apporté.

Usage (une passe) : railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env PYTHONPATH=. \\
  ~/projets/OrientIA-wt-vitesse2/.venv/bin/python docs/relecture/mesures/caviardage_pistes.py --piste candidats \\
  --banc caviardage_temoin.jsonl --sortie results/relecture/<dossier> [--sec]
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path
from types import SimpleNamespace

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.relecture import bancs  # noqa: E402
from src.relecture.caviardage_candidats import caviarder_par_candidats  # noqa: E402
from src.relecture.caviardage_modele import caviarder_avec_modele  # noqa: E402

PLAFOND_USD = 0.30
PLAFOND_PREMIERE_PASSE_USD = 0.08
MODELES = {"candidats": "mistral-small-2603", "fort": "mistral-large-2512"}


class Plafond(RuntimeError):
    pass


class Doublure:
    def __init__(self):
        self.chat = self
        self.releve = SimpleNamespace(appels=[])

    def complete(self, **kw):
        self.releve.appels.append(None)
        c = '{"decisions": []}' if "CANDIDATS" in kw["messages"][-1]["content"] else '{"retirer": []}'
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=c))])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--piste", required=True, choices=tuple(MODELES))
    ap.add_argument("--banc", required=True)
    ap.add_argument("--sortie", required=True, type=Path)
    ap.add_argument("--registre", type=Path, default=RACINE / "results/relecture/2026-11-12_caviardage_pistes/registre_couts.json")
    ap.add_argument("--sec", action="store_true")
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    a.registre.parent.mkdir(parents=True, exist_ok=True)
    registre = json.loads(a.registre.read_text()) if a.registre.exists() and not a.sec else {"passes": []}
    deja = sum(p["cout_usd"] for p in registre["passes"])
    premiere = not any(p["piste"] == a.piste for p in registre["passes"])
    passes_piste = [p for p in registre["passes"] if p["piste"] == a.piste]
    if passes_piste and passes_piste[0]["cout_usd"] > PLAFOND_PREMIERE_PASSE_USD:
        print(f"REFUS : la première passe de la piste {a.piste} a coûté {passes_piste[0]['cout_usd']} USD (> {PLAFOND_PREMIERE_PASSE_USD})")
        return 3
    modele = MODELES[a.piste]
    if a.sec:
        client, cout = Doublure(), (lambda: 0.0)
    else:
        from mistralai.client import Mistral

        from src.eval.multiversion.comptage import ClientCompte, cout_facture
        from src.v2.pipeline import SERVEUR, TIMEOUT_MS
        client = ClientCompte(Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
        cout = lambda: cout_facture(client.releve) or 0.0  # noqa: E731
    etat = {"max_appel": 0.0, "pannes": 0, "journal": [], "secondes": [], "appels": 0}

    def fonction(question, reponse):
        avant = cout()
        if deja + avant + max(etat["max_appel"], 0.001) > PLAFOND_USD:
            raise Plafond(f"plafond {PLAFOND_USD} USD : {deja + avant:.4f} dépensés au total")
        j, n = [], len(client.releve.appels)
        t0 = time.perf_counter()
        if a.piste == "candidats":
            r, ok = caviarder_par_candidats(client, modele, question, reponse, journal=j)
        else:
            r, ok = caviarder_avec_modele(client, modele, question, reponse, journal=j)
        if len(client.releve.appels) > n:
            etat["secondes"].append(time.perf_counter() - t0)
            etat["appels"] += 1
        etat["max_appel"] = max(etat["max_appel"], cout() - avant)
        etat["pannes"] += not ok
        etat["journal"].append({"question": question[:80], **(j[0] if j else {})})
        return r

    arret = None
    try:
        m = bancs.mesurer_caviardage(bancs.lire(a.banc), fonction)
    except Plafond as e:
        m, arret = None, str(e)
    depense = round(cout(), 5)
    res = {"piste": a.piste, "modele": modele, "banc": a.banc, "cout_usd": depense, "arret": arret, "sec": a.sec}
    if m is not None:
        detail = m.pop("detail")
        cas = m["cas"]
        res |= {**m, "pannes_modele": etat["pannes"], "appels": etat["appels"],
                "cout_par_cas_usd": round(depense / cas, 6) if cas else None,
                "latence_s": ({"mediane": round(statistics.median(etat["secondes"]), 3),
                               "p90": round(sorted(etat["secondes"])[int(0.9 * len(etat["secondes"]))], 3)}
                              if etat["secondes"] else None),
                "oui_ou_passages_gardes": sum(len(x.get("oui") or x.get("gardes") or []) for x in etat["journal"])}
        (a.sortie / "detail.json").write_text(json.dumps(detail, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (a.sortie / "journal.json").write_text(json.dumps(etat["journal"], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (a.sortie / "RAPPORT.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not a.sec:
        registre["passes"].append({"piste": a.piste, "banc": a.banc, "sortie": str(a.sortie), "cout_usd": depense})
        a.registre.write_text(json.dumps(registre, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("detail",)}, ensure_ascii=False, indent=1))
    if arret:
        return 2
    if premiere and depense > PLAFOND_PREMIERE_PASSE_USD:
        print(f"ARRÊT de la piste {a.piste} : première passe à {depense} USD, au-delà de {PLAFOND_PREMIERE_PASSE_USD}")
        return 3
    if m is not None and res["oui_ou_passages_gardes"] == 0 and not a.sec:
        print("ARRÊT : le modèle n'a rien apporté")
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
