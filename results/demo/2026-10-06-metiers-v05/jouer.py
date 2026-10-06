"""Banc Métiers v0.5 (contrat docs/metiers/CONTRAT-metiers.md, section 16 ; ordre 2026-10-06-0841). Questions, critères
et règle écrits AVANT le passage (`decider.py`, commité avant le premier appel).

Payant : aucun appel sans le go de Jarvis sur le coût (contrat 16.4). Hors prod : le cerveau est construit DANS ce
processus par la fonction du serveur (`src.api.v2.demarrer`, empreintes vérifiées), sur la base locale `c44cb994d85e`,
et chaque tour archive sa trace complète, sorties d'outil comprises (le flux HTTP du 05/10 ne les archivait pas).

Les clés viennent de l'environnement (`railway run`), jamais affichées ; `ORIENTIA_BASE_C_PATH` est forcé sur la base
locale. Gardes : avant chaque tour, arrêt si la passe atteint 1,15 USD ou le total 3,30 USD (plafond 3,50 USD) ; un tour
sans coût rendu compte pour 0,20 USD.

    railway run env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        python results/demo/2026-10-06-metiers-v05/jouer.py [--passes 1 2 3]
"""
from __future__ import annotations

import argparse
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
ARRET_PASSE_USD = 1.15
ARRET_TOTAL_USD = 3.30
COUT_INCONNU_USD = 0.20

# Les 10 questions du banc de A à Z (contrat Métiers, section 10), mêmes messages.
PLAN = [
    ("Q1", ["Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.",
            "Et concrètement pour devenir actuaire ?"]),
    ("Q2", ["Je veux devenir actuaire, quel parcours depuis le bac ?"]),
    ("Q3", ["Quels métiers après un master Mathématiques appliquées, statistique ?"]),
    ("Q4", ["Je veux être prof de maths au lycée, je fais quoi ?"]),
    ("Q5", ["Data scientist, c'est possible après une licence MIASHS ?"]),
    ("Q6", ["Combien gagne un statisticien ?"]),
    ("Q7", ["Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ?"]),
    ("Q8", ["Quels métiers avec une prépa MPSI ?"]),
    ("Q9", ["Je veux devenir infirmière, quelle formation ?"]),
    ("Q10", ["Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.",
             "Il faut un doctorat ?"]),
]
CHAMPS_TRACE = ("brouillons", "phrases_retirees", "garantie_adosses", "garantie_citations", "garantie_suites",
                "garantie_metiers", "c4_declenche", "c4_seul", "c5_declenche", "attribution_ajoutee", "sens_ajoute",
                "metiers_nommes", "suites_nommees", "plafond_atteint", "echeance", "latence_s_pipeline", "appels_modele",
                "etapes")


def _verifications(trace: dict) -> list[dict]:
    """Relevés de chaque contrôle, réduits aux listes non vides (phrases et noms), pour la lecture."""
    out = []
    for v in trace.get("verifications", []):
        out.append({k: [x.get("phrase") or x.get("mention") or x.get("metier") or str(x) for x in val]
                    for k, val in v.items() if isinstance(val, list) and val and isinstance(val[0], dict)})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--passes", type=int, nargs="+", default=[1, 2, 3])
    a = ap.parse_args()
    if not os.environ.get("MISTRAL_API_KEY"):
        print("MISTRAL_API_KEY absente de l'environnement")
        return 1
    from src.api import v2 as sv2
    service = sv2.demarrer()                                 # empreintes vérifiées (code, prompt, base, corpus)
    if service.empreinte["base_sha_fichier"] != BASE_ATTENDUE:
        print(f"base {service.empreinte['base_sha_fichier']} au lieu de {BASE_ATTENDUE}")
        return 1
    total = 0.0
    for passe in a.passes:
        sortie = ICI / f"reponses_passe{passe}.json"
        rapport = {"version": sv2.VERSION, "passe": passe, "empreinte": service.empreinte,
                   "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
                   "cout_total_usd": 0.0, "arret": None}
        cumul = 0.0
        for qid, messages in PLAN:
            cid = f"metiers-v05-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
            conv = {"id": qid, "conversation_id": cid, "tours": []}
            rapport["conversations"].append(conv)
            etat = service.memoire.etat(cid)
            for i, question in enumerate(messages, 1):
                if cumul >= ARRET_PASSE_USD or total >= ARRET_TOTAL_USD:
                    rapport["arret"] = f"garde avant {qid}.{i} : passe {cumul:.4f}, total {total:.4f} USD"
                    break
                client, pipeline = service.fil()
                releve = client.nouveau_releve()
                t0 = time.time()
                try:
                    r = pipeline.repondre(question, etat)
                    erreur = None
                except Exception as e:                       # une panne se garde, avec ce qu'elle a consommé
                    r, erreur = {"reponse": "", "trace": getattr(e, "trace", {})}, f"{type(e).__name__}: {e}"[:400]
                usage = releve.par_modele()
                cout = sv2.cout_usd(usage)
                compte = cout if cout is not None else COUT_INCONNU_USD
                cumul += compte
                total += compte
                tr = r.get("trace") or {}
                # La latence du pipeline (filtre, cerveau, total) sous son nom : la passe 1 du 06/10 l'a archivée sous
                # « latence_s », qui écrasait le chrono du joueur.
                tr = {**tr, "latence_s_pipeline": tr.get("latence_s")}
                conv["tours"].append({
                    "message": i, "question": question, "reponse": r.get("reponse", ""), "erreur": erreur,
                    "cout_usd": cout, "usage": usage, "latence_s": round(time.time() - t0, 2),
                    # Relevé appel par appel (ajouté le 06/10 après la passe 1 : l'agrégat par modèle ne dit pas quel
                    # appel coûte, et `appels_modele` n'était pas archivé ; demande de Jarvis).
                    "releve_appels": [{k: getattr(x, k, None) for k in ("modele", "type", "entree", "sortie", "drain_s")}
                                      for x in releve.appels],
                    "outils": [{k: o.get(k) for k in ("nom", "arguments", "execute", "erreur", "texte", "ids_rendus")}
                               for o in tr.get("outils", [])],
                    "verifications": _verifications(tr), **{k: tr.get(k) for k in CHAMPS_TRACE if k in tr}})
                print(f"passe {passe} {qid}.{i} : {cout} USD, {round(time.time() - t0, 1)} s"
                      + (f", ERREUR {erreur}" if erreur else ""), flush=True)
            if rapport["arret"]:
                break
        rapport["cout_total_usd"] = round(cumul, 6)
        rapport["fin"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        print(f"passe {passe} : {cumul:.4f} USD -> {sortie.name}", flush=True)
        if rapport["arret"]:
            print(rapport["arret"])
            return 2
    print(f"total : {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
