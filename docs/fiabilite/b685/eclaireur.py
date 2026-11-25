"""Éclaireur B685 : 3 tours réels en local sur le chemin de prod du cerveau (Mistral principal en flux, Scaleway en
secours), go de Jarvis du 24/11 (plafond 0,30 USD), APRÈS la suite complète verte, sous `/tmp/clairiere-lourd.lock`.

usage : .venv/bin/python docs/fiabilite/b685/eclaireur.py <base_etape_c.sqlite> <dossier de sortie> [ID,ID,...]

Passe par la fabrique du service (`src.api.v2.demarrer`, puis `service.fabriquer`) : c'est elle qui pose
`TransportFluxMistral` sous le SDK de Mistral. Le lanceur des bancs ne garde pas la mesure du flux par fournisseur
(`releve.fournisseurs`) ; ce script l'écrit pour chaque tour, avec la réponse et le coût facturé. Mêmes conditions que
le banc fiches justes du 24/11 (`results/multiversion/2026-11-24_fiches_justes/REGLE.md`, section 2), plus les deux
variables du cerveau de la prod. Clés : MISTRAL_API_KEY et SCALEWAY_API_KEY, lues seules dans `.env` par dotenv, jamais
affichées.

Témoins attendus : chaque appel à Mistral porte `premier_octet_s` ; ceux de plus de 20 s actives portent
`fenetre_min_car` ; une bascule n'est attendue que si Mistral est lent ou muet au moment du tour.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

RACINE = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))            # lancé depuis docs/ : le paquet `src` est à la racine du dépôt
PLAFOND_USD, RESERVE_USD = 0.30, 0.10      # go de Jarvis ; réserve : le tour le plus cher du banc du 24/11, 0,05, x 2
IDS_DEFAUT = "FJ-02,FJ-05,FJ-03"           # les trois questions les plus lentes du banc du 24/11 (MESURE.md, section 2)


def main() -> int:
    base, sortie = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    ids = (sys.argv[3] if len(sys.argv) > 3 else IDS_DEFAUT).split(",")
    if not base.is_file():
        raise SystemExit(f"base {base} absente")
    from dotenv import dotenv_values
    cles = dotenv_values(RACINE / ".env")
    for nom in ("MISTRAL_API_KEY", "SCALEWAY_API_KEY"):
        if not os.environ.get(nom):
            if not cles.get(nom):
                raise SystemExit(f"{nom} absente de l'environnement et du .env")
            os.environ[nom] = cles[nom]
    os.environ.update({"ORIENTIA_V2_VERSION": "v2w", "ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "comptage",
                       "ORIENTIA_VERIFICATEUR": "observation", "ORIENTIA_ECHEANCE_S": "210",
                       "ORIENTIA_DATE_FIGEE": "2026-11-18", "ORIENTIA_BASE_C_PATH": str(base),
                       "ORIENTIA_CERVEAU": "mistral", "ORIENTIA_CERVEAU_SECOURS": "scaleway"})
    for nom in ("ORIENTIA_SABOTAGE_CERVEAU", "ORIENTIA_SABOTAGE_C", "ORIENTIA_SABOTAGE_V2"):
        os.environ.pop(nom, None)

    from src.api import v2 as sv2
    from src.api.flux_mistral import TransportFluxMistral
    from src.eval.multiversion.comptage import cout_facture
    from src.v2.pipeline import EtatConversation

    banc = json.loads((RACINE / "docs/couverture/fiches_justes/banc/banc_fiches_justes.json").read_text())
    questions = {it["id"]: it["turns"][0] for it in banc["items"]}
    service = sv2.demarrer()
    client, pipeline = service.fabriquer()
    if not isinstance(getattr(client, "flux_mistral", None), TransportFluxMistral):
        raise SystemExit("le client du service n'a pas de TransportFluxMistral : rien ne serait mesuré")
    sortie.mkdir(parents=True, exist_ok=True)
    cumul = 0.0
    with open(sortie / "tours.jsonl", "a", encoding="utf-8") as f:
        for i in ids:
            if cumul + RESERVE_USD > PLAFOND_USD:
                print(f"arrêt avant {i} : {cumul:.4f} USD dépensés, réserve {RESERVE_USD}", flush=True)
                break
            releve = client.nouveau_releve()
            t0, erreur, r = time.monotonic(), None, {}
            try:
                r = pipeline.repondre(questions[i], EtatConversation())
            except Exception as e:  # noqa: BLE001 - relevé tel quel, le tour suivant part quand même
                erreur = f"{type(e).__name__}: {e}"[:300]
            cout = cout_facture(releve) or 0.0
            cumul += cout
            ligne = {"id": i, "question": questions[i], "secondes": round(time.monotonic() - t0, 2), "erreur": erreur,
                     "cout_facture_usd": cout, "cumul_usd": round(cumul, 6), "fournisseurs": list(releve.fournisseurs),
                     "secours": (r.get("trace") or {}).get("secours"), "reponse": r.get("reponse")}
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            f.flush()
            appels = [(a["fournisseur"], a["secondes"], a.get("echec"), a.get("premier_octet_s"),
                       a.get("fenetre_min_car")) for a in releve.fournisseurs]
            print(f"{i} {ligne['secondes']} s {cout:.4f} USD erreur={erreur} appels={appels}", flush=True)
    print(f"cumul {cumul:.4f} USD", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
