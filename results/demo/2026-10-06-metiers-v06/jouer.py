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
    # banc (07/10, go de Jarvis après Matteo 11669) : --plan banc --passes 1 2 3 --plafond-passe 0.45 --plafond 1.85
    #   --pause-apres-premier <dossier> (relecture du 1er tour : créer <dossier>/continuer ou <dossier>/arreter)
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
# Versions acceptées par --version ; un lanceur dérivé la remplace (lot 1 éco-gestion, 22/10 : ce code ne sert que la
# v2n, et « v2n » était refusé ici par argparse, vu avant le banc).
VERSIONS = ("v2i", "v2h")

_spec = importlib.util.spec_from_file_location("jouer_v05", RACINE / "results/demo/2026-10-06-metiers-v05/jouer.py")
_v05 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v05)
PLAN_COMPLET = _v05.PLAN                       # les 10 questions du banc (contrat Métiers, 10), mêmes messages
_Q = dict(PLAN_COMPLET)
PLANS = {"prototype": [("Q1", _Q["Q1"][:1]), ("Q5", _Q["Q5"]), ("Q4", _Q["Q4"])], "banc": PLAN_COMPLET}


def coupe_avant_tour(total: float, cumul: float, marge: float, plafond: float, plafond_passe: float | None) -> bool:
    """Garde lue avant chaque tour : arrêt si le total (ou la passe) plus la marge d'un tour dépasse son plafond. Elle ne
    tient le plafond que si la marge borne le tour suivant (dépassement de 0,027 USD à l'éclaireur éco du 22/10, marge
    0,1878 contre un tour à 0,344148 ; témoin : tests/test_garde_eclaireur_eco.py)."""
    return total + marge > plafond or bool(plafond_passe and cumul + marge > plafond_passe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=VERSIONS, required=True)
    ap.add_argument("--plan", choices=tuple(PLANS), required=True)
    ap.add_argument("--plafond", type=float, required=True, help="USD facturés, go de Jarvis")
    ap.add_argument("--prefixe", default=None)
    ap.add_argument("--passes", type=int, nargs="+", default=[1])
    ap.add_argument("--questions", nargs="+", default=None,
                    help="seulement ces questions du plan (ex. Q9 Q10), pour finir une série arrêtée par sa garde")
    ap.add_argument("--plafond-passe", type=float, default=None, help="USD facturés au plus par passe")
    ap.add_argument("--deja-facture", type=float, default=0.0, help="USD facturés déjà dépensés sous le même go")
    ap.add_argument("--pause-apres-premier", default=None, metavar="DOSSIER",
                    help="après le 1er tour, attendre <DOSSIER>/continuer (ou arreter) : relecture avant la suite")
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
    total, joues = a.deja_facture, 0
    for passe in a.passes:
        code = _passe(a, passe, service, sv2, forme, cout_facture, total, joues)
        total, joues, arret = code
        if arret:
            print(arret)
            return 2
    print(f"total : {total:.4f} USD facturés, dont {a.deja_facture:.4f} avant cette commande")
    return 0


def _passe(a, passe, service, sv2, forme, cout_facture, total, joues):
    suffixe = f"_passe{passe}" if len(a.passes) > 1 else ""
    sortie = ICI / f"reponses_{a.prefixe or a.plan}_{a.version}{suffixe}.json"
    rapport = {"version": sv2.VERSION, "plan": a.plan, "passe": passe, "empreinte": service.empreinte,
               "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
               "plafond_facture_usd": a.plafond, "plafond_passe_usd": a.plafond_passe,
               "deja_facture_usd": a.deja_facture, "cout_total_usd": 0.0, "cout_total_facture_usd": 0.0, "arret": None}
    cumul = plein = 0.0

    def ecrire():
        rapport["cout_total_usd"], rapport["cout_total_facture_usd"] = round(plein, 6), round(cumul, 6)
        rapport["fin"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    for qid, messages in [(q, m) for q, m in PLANS[a.plan] if not a.questions or q in a.questions]:
        cid = f"metiers-v06-{a.version}-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
        conv = {"id": qid, "conversation_id": cid, "tours": []}
        rapport["conversations"].append(conv)
        etat = service.memoire.etat(cid)
        for i, question in enumerate(messages, 1):
            if coupe_avant_tour(total, cumul, MARGE_TOUR_USD, a.plafond, a.plafond_passe):
                rapport["arret"] = (f"garde avant passe {passe} {qid}.{i} : passe {cumul:.4f}, total {total:.4f} USD "
                                    f"facturés (+ marge {MARGE_TOUR_USD}) ; plafonds {a.plafond_passe} et {a.plafond}")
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
            total, cumul = total + compte, cumul + compte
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
            joues += 1
            print(f"{a.version} passe {passe} {qid}.{i} : {facture} USD facturés ({cout} au tarif plein), "
                  f"{round(time.time() - t0, 1)} s" + (f", ERREUR {erreur}" if erreur else ""), flush=True)
            if a.pause_apres_premier and joues == 1 and not _v05._attendre(Path(a.pause_apres_premier)):
                rapport["arret"] = "arrêt demandé après la relecture du 1er tour"
                ecrire()
                return total, joues, rapport["arret"]
        if rapport["arret"]:
            break
    ecrire()
    print(f"passe {passe} : {cumul:.4f} USD facturés ({plein:.4f} au tarif plein) -> {sortie.name}", flush=True)
    return total, joues, rapport["arret"]


if __name__ == "__main__":
    sys.exit(main())
