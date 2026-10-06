"""Banc Métiers v0.5 (contrat docs/metiers/CONTRAT-metiers.md, section 16 ; ordre 2026-10-06-0841). Questions, critères
et règle écrits AVANT le passage (`decider.py`, commité avant le premier appel).

Payant : aucun appel sans le go de Jarvis sur le coût (contrat 16.4). Hors prod : le cerveau est construit DANS ce
processus par la fonction du serveur (`src.api.v2.demarrer`, empreintes vérifiées), sur la base locale `c44cb994d85e`,
et chaque tour archive sa trace complète, sorties d'outil comprises (le flux HTTP du 05/10 ne les archivait pas).

Les clés viennent de l'environnement (`railway run`), jamais affichées ; `ORIENTIA_BASE_C_PATH` est forcé sur la base
locale. Gardes (banc final, go de Matteo 11614) : avant chaque tour, arrêt si la passe atteint 0,85 USD FACTURÉS ou le
total 2,40 USD facturés (plafond 2,50 USD facturés ; cache compté, `comptage.cout_facture`) ; un tour sans coût rendu
compte pour 0,20 USD. Le tarif plein est archivé à côté. Journal écrit après chaque tour ; `--pause-apres-premier`
attend la relecture du 1er tour (fichier `continuer` ou `arreter`).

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
# Go de Matteo 11614 (relayé par Jarvis le 06/10) : plafond 2,50 USD FACTURÉS (cache compté, comptage.cout_facture),
# gardes au prorata sur le facturé.
ARRET_PASSE_USD = 0.85
ARRET_TOTAL_USD = 2.40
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
CHAMPS_TRACE = ("substitutions_r2", "brouillons", "phrases_retirees", "garantie_adosses", "garantie_citations", "garantie_suites",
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


def _tour(i, question, r, erreur, releve, t0, cout, facture) -> dict:
    """Ligne d'archive d'un tour. Les coûts sont donnés à part : une erreur ici ne les perd pas (incident du 06/10)."""
    tr = r.get("trace") or {}
    # La latence du pipeline (filtre, cerveau, total) sous son nom : la passe 1 du 06/10 l'a archivée sous
    # « latence_s », qui écrasait le chrono du joueur.
    tr = {**tr, "latence_s_pipeline": tr.get("latence_s")}
    return {"message": i, "question": question, "reponse": r.get("reponse", ""), "erreur": erreur,
            "cout_usd": cout, "cout_facture_usd": facture, "usage": releve.par_modele(),
            "cache_par_modele": releve.cache_par_modele(), "latence_s": round(time.time() - t0, 2),
            # Relevé appel par appel, tokens en cache compris (ajouté le 06/10 ; demandes de Jarvis).
            "releve_appels": [{k: getattr(x, k, None) for k in ("modele", "type", "entree", "sortie", "cache", "drain_s")}
                              for x in releve.appels],
            "outils": [{k: o.get(k) for k in ("nom", "arguments", "execute", "erreur", "texte", "ids_rendus")}
                       for o in tr.get("outils", [])],
            "verifications": _verifications(tr), **{k: tr.get(k) for k in CHAMPS_TRACE if k in tr}}


def _attendre(dossier: Path) -> bool:
    """Pause après le 1er tour (condition de Jarvis) : attend `continuer` (True) ou `arreter` (False), au plus 1 h."""
    print(f"PAUSE : relire le journal, puis créer {dossier / 'continuer'} (ou {dossier / 'arreter'})", flush=True)
    for _ in range(1800):
        if (dossier / "arreter").exists():
            return False
        if (dossier / "continuer").exists():
            return True
        time.sleep(2)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--passes", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--prefixe", default="final", help="les fichiers de la passe de diagnostic restent intacts")
    ap.add_argument("--pause-apres-premier", action="store_true")
    ap.add_argument("--deja-facture", type=float, default=0.0,
                    help="USD facturés déjà dépensés sous le même go, comptés par la garde du total")
    a = ap.parse_args()
    if not os.environ.get("MISTRAL_API_KEY"):
        print("MISTRAL_API_KEY absente de l'environnement")
        return 1
    from src.api import v2 as sv2
    from src.eval.multiversion.comptage import cout_facture
    dossier = Path(os.environ.get("JOUER_SORTIE") or ICI)
    service = sv2.demarrer()                                 # empreintes vérifiées (code, prompt, base, corpus)
    if service.empreinte["base_sha_fichier"] != BASE_ATTENDUE:
        print(f"base {service.empreinte['base_sha_fichier']} au lieu de {BASE_ATTENDUE}")
        return 1
    total, joues = a.deja_facture, 0
    for passe in a.passes:
        sortie = dossier / f"reponses_{a.prefixe}_passe{passe}.json"
        rapport = {"version": sv2.VERSION, "passe": passe, "empreinte": service.empreinte,
                   "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
                   "cout_total_usd": 0.0, "cout_total_facture_usd": 0.0, "arret": None,
                   "gardes": {"passe_facture_usd": ARRET_PASSE_USD, "total_facture_usd": ARRET_TOTAL_USD,
                              "deja_facture_usd": a.deja_facture}}
        cumul = cumul_plein = 0.0

        def ecrire():
            rapport["cout_total_usd"], rapport["cout_total_facture_usd"] = round(cumul_plein, 6), round(cumul, 6)
            rapport["fin"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

        for qid, messages in PLAN:
            cid = f"metiers-v05-{a.prefixe}-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
            conv = {"id": qid, "conversation_id": cid, "tours": []}
            rapport["conversations"].append(conv)
            etat = service.memoire.etat(cid)
            for i, question in enumerate(messages, 1):
                if cumul >= ARRET_PASSE_USD or total >= ARRET_TOTAL_USD:
                    rapport["arret"] = f"garde avant {qid}.{i} : passe {cumul:.4f}, total {total:.4f} USD facturés"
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
                compte = facture if facture is not None else COUT_INCONNU_USD
                cumul, total = cumul + compte, total + compte
                cumul_plein += cout or 0.0
                try:
                    ligne = _tour(i, question, r, erreur, releve, t0, cout, facture)
                except Exception as e:                       # le coût reste écrit (incident du 06/10)
                    ligne = {"message": i, "question": question, "cout_usd": cout, "cout_facture_usd": facture,
                             "erreur": f"mise en forme : {type(e).__name__}: {e}"[:300]}
                conv["tours"].append(ligne)
                ecrire()                                     # après CHAQUE tour
                joues += 1
                print(f"passe {passe} {qid}.{i} : {facture} USD facturés ({cout} au tarif plein), "
                      f"{round(time.time() - t0, 1)} s" + (f", ERREUR {erreur}" if erreur else ""), flush=True)
                if a.pause_apres_premier and joues == 1 and not _attendre(dossier):
                    rapport["arret"] = "arrêt demandé après la relecture du 1er tour"
                    ecrire()
                    print(rapport["arret"])
                    return 2
            if rapport["arret"]:
                break
        ecrire()
        print(f"passe {passe} : {cumul:.4f} USD facturés ({cumul_plein:.4f} au tarif plein) -> {sortie.name}", flush=True)
        if rapport["arret"]:
            print(rapport["arret"])
            return 2
    print(f"total : {total:.4f} USD facturés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
