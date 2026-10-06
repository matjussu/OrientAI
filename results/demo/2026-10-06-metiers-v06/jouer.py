"""Tours réels du contrat Métiers v0.6 (docs/metiers/CONTRAT-metiers-v06.md, 8.2 et 8.5). Hors prod : le cerveau est
construit DANS ce processus par la fonction du serveur (`src.api.v2.demarrer`, empreintes vérifiées), sur la base
locale `c44cb994d85e`, avec la version demandée (`--version v2i` ou `v2h`, posée avant l'import du serveur).

Payant : aucun appel sans le go de Jarvis. Go du 06/10 (Matteo 11645, relayé par Jarvis) : prototype, 3 tours (Q1
tour 1, Q5, Q4), plafond 0,20 USD FACTURÉS ; passe de référence v2h (12 tours), plafond 0,60 USD facturés. La garde
s'arrête AVANT un tour si le total facturé plus la marge d'un tour dépasse le plafond ; un tour sans coût rendu compte
pour 0,20 USD. Chaque tour archive : réponse brute (citée, avant rendu), réponse rendue, sources du front, brouillons,
sorties d'outil, relevés, coût facturé (cache compté) et au tarif plein.

    railway run env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        python results/demo/2026-10-06-metiers-v06/jouer.py --version v2i --plan prototype --plafond 0.20
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
import uuid
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))

BASE_ATTENDUE = "c44cb994d85e"
MARGE_TOUR_USD = 0.06          # tour le plus cher du banc final hors réécriture vide : 0,0626 facturé (audit F, 7)
COUT_INCONNU_USD = 0.20

_spec = importlib.util.spec_from_file_location("jouer_v05", RACINE / "results/demo/2026-10-06-metiers-v05/jouer.py")
_v05 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v05)
PLAN_COMPLET = _v05.PLAN                       # les 10 questions du banc (contrat Métiers, 10), mêmes messages
_Q = dict(PLAN_COMPLET)
PLANS = {"prototype": [("Q1", _Q["Q1"][:1]), ("Q5", _Q["Q5"]), ("Q4", _Q["Q4"])], "banc": PLAN_COMPLET}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=("v2i", "v2h"), required=True)
    ap.add_argument("--plan", choices=tuple(PLANS), required=True)
    ap.add_argument("--plafond", type=float, required=True, help="USD facturés, go de Jarvis")
    ap.add_argument("--prefixe", default=None)
    a = ap.parse_args()
    if not os.environ.get("MISTRAL_API_KEY"):
        print("MISTRAL_API_KEY absente de l'environnement")
        return 1
    os.environ["ORIENTIA_V2_VERSION"] = a.version
    from src.api import forme
    from src.api import v2 as sv2
    from src.eval.multiversion.comptage import cout_facture
    service = sv2.demarrer()                             # empreintes vérifiées (code, prompt, base, corpus)
    if service.empreinte["base_sha_fichier"] != BASE_ATTENDUE:
        print(f"base {service.empreinte['base_sha_fichier']} au lieu de {BASE_ATTENDUE}")
        return 1
    sortie = ICI / f"reponses_{a.prefixe or a.plan}_{a.version}.json"
    rapport = {"version": sv2.VERSION, "plan": a.plan, "empreinte": service.empreinte,
               "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
               "plafond_facture_usd": a.plafond, "cout_total_usd": 0.0, "cout_total_facture_usd": 0.0, "arret": None}
    total = plein = 0.0

    def ecrire():
        rapport["cout_total_usd"], rapport["cout_total_facture_usd"] = round(plein, 6), round(total, 6)
        rapport["fin"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    for qid, messages in PLANS[a.plan]:
        cid = f"metiers-v06-{a.version}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
        conv = {"id": qid, "conversation_id": cid, "tours": []}
        rapport["conversations"].append(conv)
        etat = service.memoire.etat(cid)
        for i, question in enumerate(messages, 1):
            if total + MARGE_TOUR_USD > a.plafond:
                rapport["arret"] = f"garde avant {qid}.{i} : {total:.4f} USD facturés + marge > {a.plafond}"
                break
            client, pipeline = service.fil()
            releve = client.nouveau_releve()
            t0 = time.time()
            try:
                r = pipeline.repondre(question, etat)
                erreur = None
            except Exception as e:                       # une panne se garde, avec ce qu'elle a consommé
                r, erreur = {"reponse": "", "trace": getattr(e, "trace", {})}, f"{type(e).__name__}: {e}"[:400]
            cout, facture = sv2.cout_usd(releve.par_modele()), cout_facture(releve)
            total += facture if facture is not None else COUT_INCONNU_USD
            plein += cout or 0.0
            tr = r.get("trace") or {}
            try:
                ligne = _v05._tour(i, question, r, erreur, releve, t0, cout, facture)
                ligne.update({"reponse_brute": tr.get("reponse_citee"), "reponse_rendue": r.get("reponse", ""),
                              "sources_front": forme.sources(r, None, service.outils.corpus.sources),
                              "sources_metiers": tr.get("sources_metiers"),
                              "f06_declenche": tr.get("f06_declenche"), "citations": tr.get("citations"),
                              "verification_finale": {k: v for k, v in (tr.get("verification_finale") or {}).items()
                                                      if isinstance(v, list) and v and k != "adosses"},
                              "source_onisep_ajoutee": tr.get("source_onisep_ajoutee")})
            except Exception as e:                       # le coût reste écrit (incident du 06/10)
                ligne = {"message": i, "question": question, "cout_usd": cout, "cout_facture_usd": facture,
                         "erreur": f"mise en forme : {type(e).__name__}: {e}"[:300]}
            conv["tours"].append(ligne)
            ecrire()
            print(f"{a.version} {qid}.{i} : {facture} USD facturés ({cout} au tarif plein), "
                  f"{round(time.time() - t0, 1)} s" + (f", ERREUR {erreur}" if erreur else ""), flush=True)
        if rapport["arret"]:
            break
    ecrire()
    print(f"total : {total:.4f} USD facturés ({plein:.4f} au tarif plein) -> {sortie.name}"
          + (f" ; {rapport['arret']}" if rapport["arret"] else ""))
    return 2 if rapport["arret"] else 0


if __name__ == "__main__":
    sys.exit(main())
