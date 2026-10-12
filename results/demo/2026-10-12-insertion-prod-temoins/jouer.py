"""Témoins réels en PROD après la mise en prod du lot insertion (ordre 2026-10-12-1120) : 4 conversations d'un message
(`docs/couverture/PROCEDURE-prod-insertion.md`, section 6.3). Forme reprise de 2026-10-12-pass-las-prod-temoins/jouer.py.

    cd ~/projets/OrientIA && railway run python <worktree>/results/demo/2026-10-12-insertion-prod-temoins/jouer.py

Arrêts :
- avant tout tour, si le bloc `v2` de `/health` diffère d'une seule clé de `docs/prod/empreintes_attendues.json` ;
- avant chaque tour, si le total + MARGE_USD dépasse PLAFOND_USD. MARGE_USD = 0,145593, le plus cher des 51 tours du
  rebanc du lot au tarif plein (N10, passe 1) ; le `cout_usd` de `done` est au tarif plein (`src/api/v2.cout_usd`).
  Un tour sans `done` (erreur, coupure) compte pour MARGE_USD : son coût réel n'est pas connu.

Écrit `reponses.json` : /health avant et après, les événements de chaque tour, son coût, les outils appelés. Le
témoin 3 est marqué NON MESURÉ si `lire_fiche` n'a pas été appelé (le chiffre national n'est servi que par la fiche ;
3 réponses sur 21 au rebanc ne l'ont pas lu, R-1). La lecture des réponses reste à la main, question par question.

Testé à sec par `tester_a_sec.py` (aucun réseau, aucune clé). Leviers, jamais posés en prod :
`ORIENTIA_SABOTAGE_TEMOINS=garde_inerte` (la garde ne s'arrête jamais), `=health_ignoree` (l'écart d'empreinte ne
bloque plus).
"""
from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from scripts.prod.fumee_v2 import lire_flux  # noqa: E402

ICI = Path(__file__).resolve().parent
URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.40
MARGE_USD = 0.145593
ATTENDU = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]
# Questions du banc (N2, N6, N13, N16), dans l'ordre : les trois premières sont exigées, la quatrième est la première
# sacrifiée par la garde.
TEMOINS = [
    ("bts-sante-predecesseur", "Le BTS analyses de biologie médicale au lycée Marie Curie de Versailles, ça débouche sur "
                               "un emploi ?"),
    ("bts-sio-cfa", "BTS SIO en apprentissage à Sciences-U Lyon, ils deviennent quoi après ?"),
    ("but-calais-national", "BUT informatique à Calais, les diplômés trouvent du travail ?"),
    ("master-rouen-raison", "Master science des données à Rouen, taux d'emploi ?"),
]
TEMOIN_FICHE = "but-calais-national"


def _levier() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_TEMOINS") or None


def ecarts_health(v2: dict | None) -> dict:
    if _levier() == "health_ignoree":
        return {}
    v2 = v2 or {}
    return {k: {"attendu": v, "servi": v2.get(k)} for k, v in ATTENDU.items() if v2.get(k) != v}


def garde_franchie(total: float) -> bool:
    if _levier() == "garde_inerte":
        return False
    return total + MARGE_USD > PLAFOND_USD


def main(client: httpx.Client | None = None, flux=lire_flux, cle: str | None = None,
         sortie_chemin: Path = ICI / "reponses.json") -> int:
    cle = cle or os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total = 0.0
    sortie = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
              "marge_usd": MARGE_USD, "tours": []}
    propre = client is None
    client = client or httpx.Client()
    try:
        sortie["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        ecarts = ecarts_health(sortie["health_avant"])
        if ecarts:
            sortie["arret"] = f"la prod ne sert pas les empreintes du lot : {ecarts}"
            print(sortie["arret"])
            sortie_chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
            return 1
        for nom, question in TEMOINS:
            if garde_franchie(total):
                sortie["arret"] = f"garde avant {nom} : {total:.4f} + {MARGE_USD} > {PLAFOND_USD} USD"
                print(sortie["arret"])
                break
            res = flux(client, URL, cle, question, f"prod-insertion-{nom}-{uuid.uuid4().hex[:8]}", [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd")
            total += cout if cout is not None else MARGE_USD
            outils = [e.get("outil") for e in ev if e.get("type") == "etape" and e.get("outil")]
            tour = {"temoin": nom, "question": question, "statut": res.get("statut"),
                    "latence_s": res.get("latence_s"), "cout_usd": cout, "outils": outils, "evenements": ev}
            if nom == TEMOIN_FICHE and "lire_fiche" not in outils:
                tour["mesure"] = "NON MESURÉ : lire_fiche non appelé, le chiffre national n'a pas été servi"
            sortie["tours"].append(tour)
            print(nom, res.get("statut"), res.get("latence_s"), "s", cout, "USD", outils, tour.get("mesure", ""),
                  flush=True)
        sortie["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    finally:
        if propre:
            client.close()
    sortie |= {"cout_total_usd": round(total, 6), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    sortie_chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
