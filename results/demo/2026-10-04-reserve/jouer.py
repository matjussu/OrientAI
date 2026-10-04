"""Levée de la réserve sur l'insertion des masters (ordre 2026-10-04-1902 ; critère écrit et commité avant le passage :
docs/debouches/fil_maths/CONTRAT-F2.md, section 9.3).

Même requête que F3 et F3 bis (lire_flux de scripts/prod/fumee_v2.py), vers l'instance LOCALE v2g. Deux questions,
trois passes, chaque question dans sa propre conversation, jouées dans l'ordre p1 QA, p1 QB, p2 QA... Payant : sur go.
Garde avant chaque tour : arrêt à 0,37 USD (plafond 0,4, go de Jarvis du 04/10 vers 19h11). Un tour sans coût rendu compte pour 0,10 USD.

    .venv/bin/python results/demo/2026-10-04-reserve/jouer.py --choix     # sans appel : affiche le master de QB
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import time
import uuid
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from scripts.prod.fumee_v2 import lire_flux  # noqa: E402
from src.eval.format_d import INSERTION_RENDUE  # noqa: E402

URL = os.environ.get("ORIENTIA_F3_URL", "http://127.0.0.1:8799")
ICI = Path(__file__).resolve().parent
BASE = RACINE / "data/processed/base_etape_c.sqlite"
PASSES = 3
ARRET_USD = 0.37
COUT_INCONNU_USD = 0.10
QA = ("QA", "mm:1703353WK73P", "Le master Actuariat du Mans, il insère bien ?")     # texte de l'ordre
QB_ATTENDU = "mm:1501103J3WM1"
QB = ("QB", QB_ATTENDU, "Le master Mathématiques et applications de l'Université Paris-Est Créteil, il insère bien ?")


def master_sans_taux() -> list[str]:
    """Masters du fil sans taux publié, intitulé = mention seule, paire (mention, établissement) unique dans MonMaster,
    dans l'ordre des identifiants (CONTRAT-F2, 9.3)."""
    taux = [c for c, _, u in INSERTION_RENDUE if u == "%"]
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    return [r[0] for r in con.execute(f"""
        SELECT i.id FROM insertion_lue i JOIN formation f ON f.id = i.id
        WHERE i.id LIKE 'mm:%' AND {' AND '.join(f'i.{c} IS NULL' for c in taux)} AND f.intitule = f.filiere
          AND (SELECT COUNT(*) FROM formation g WHERE g.espace = 'mm' AND g.filiere = f.filiere
               AND g.etablissement = f.etablissement) = 1
        ORDER BY i.id""")]


def main() -> int:
    choix = master_sans_taux()
    if "--choix" in sys.argv:
        print(json.dumps({"candidats": len(choix), "premier": choix[0] if choix else None}, ensure_ascii=False))
        return 0
    if not choix or choix[0] != QB_ATTENDU:
        print(f"le script ne retombe pas sur {QB_ATTENDU} (premier : {choix[:1]}) : la question QB ne vaut plus")
        return 1
    if "prod" in URL or "railway.app" in URL:
        print("ce passage se joue sur une instance locale, jamais sur la prod")
        return 1
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    rapport = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "arret_usd": ARRET_USD,
               "qb_choisi": choix[0], "qb_candidats": len(choix), "conversations": [], "cout_total_usd": 0.0,
               "arret": None}
    cumul = 0.0
    sortie = ICI / "reponses.json"
    with httpx.Client() as client:
        rapport["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        if (rapport["health_avant"] or {}).get("version") != "v2g":
            print(f"l'instance ne sert pas la v2g : {rapport['health_avant']}")
            return 1
        for passe in range(1, PASSES + 1):
            for qid, fiche, question in (QA, QB):
                if cumul >= ARRET_USD:
                    rapport["arret"] = f"garde atteinte avant p{passe} {qid} : {cumul:.4f} USD"
                    break
                cid = f"reserve-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
                res = lire_flux(client, URL, cle, question, cid, [])
                ev = res.get("evenements") or []
                fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                cout = fin.get("cout_usd")
                cumul += cout if cout is not None else COUT_INCONNU_USD
                rapport["conversations"].append({
                    "id": f"{qid}-p{passe}", "question_id": qid, "fiche_attendue": fiche, "passe": passe,
                    "conversation_id": cid, "question": question, "statut": res.get("statut"),
                    "latence_client_s": res.get("latence_s"), "cout_usd": cout, "evenements": ev,
                    "corps_erreur": res.get("corps")})
                print(f"p{passe} {qid} {res.get('statut')} {res.get('latence_s')} s {cout} USD cumul {cumul:.4f}",
                      flush=True)
                sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
            if rapport["arret"]:
                break
        rapport["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    rapport |= {"cout_total_usd": round(cumul, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {cumul:.4f} USD ; {sortie}")
    return 0 if not rapport["arret"] else 2


if __name__ == "__main__":
    sys.exit(main())
