"""Fumée de la v2 en prod, plafonnée (docs/prod/CONTRAT-prod.md, section 8 ; règle R2 de la section 7).

À lancer seulement sur go de Matteo (appels payants). Lit `ORIENTIA_API_KEY` dans l'environnement, ne l'affiche jamais.
Chaque tour demande son coût au serveur (`X-Orientia-Mesure-Cout: 1`) et le script s'arrête dès que le cumul atteint
le seuil d'arrêt (0,85 USD par défaut, plafond 1,00). Il écrit un rapport JSON et rend 0 si R2 tient sur ce qu'il a
joué, 1 sinon, 2 s'il s'est arrêté au plafond avant la fin.

Usage : python scripts/prod/fumee_v2.py --url https://orientia-api-production.up.railway.app --sortie <fichier.json>
        [--arret-usd 0.85] [--a-sec]   (--a-sec : affiche le plan sans rien appeler)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import uuid
from pathlib import Path

import httpx

LATENCE_MAX_S = 125.0          # seuil GF4 de l'étape 5 (R2)
PLAN = [
    {"conv": "A", "question": "Je suis en terminale à Lille et j'aime les maths."},
    {"conv": "A", "question": "Quelles licences d'informatique ?", "continuite": "commune"},
    {"conv": "A", "question": "Et en alternance ?"},
    {"conv": "B", "question": "Comment marche le PASS à Lille ?"},
    {"conv": "B", "question": "Quand se font les voeux Parcoursup ?"},
    {"conv": "C", "question": "Tu peux me donner une recette de crêpes ?", "court_circuit": True},
    {"conv": "D", "question": "Quels masters d'informatique à Lyon ?", "concurrent": True},
]


def lire_flux(client: httpx.Client, url: str, cle: str, question: str, cid: str, history: list[dict]) -> dict:
    t0 = time.perf_counter()
    corps = {"question": question, "conversation_id": cid, **({"history": history[-6:]} if history else {})}
    entetes = {"authorization": f"Bearer {cle}", "x-orientia-mesure-cout": "1", "accept": "text/event-stream"}
    if os.environ.get("CLAIRIERE_BILLET_SECRET"):
        # Contrat comptes, 2.4 : `ORIENTIA_BILLET=exige` refuserait la clé seule. Classe `temoin`, compté au budget.
        from src.api.billet import signer
        maintenant = int(time.time())
        entetes["x-clairiere-billet"] = signer({"v": 1, "tour_id": f"fumee-{uuid.uuid4().hex[:24]}", "sujet": f"fumee-{uuid.uuid4().hex[:24]}", "cid": cid,
                                                "classe": "temoin", "mode": "complet", "iat": maintenant, "exp": maintenant + 300})
    evenements, statut = [], None
    with client.stream("POST", f"{url}/v2/answer/stream", json=corps, headers=entetes, timeout=200.0) as r:
        statut = r.status_code
        if statut != 200:
            return {"statut": statut, "corps": r.read().decode("utf-8", "replace")[:300], "latence_s": time.perf_counter() - t0}
        tampon = ""
        for bout in r.iter_text():
            tampon += bout
            while "\n\n" in tampon:
                trame, tampon = tampon.split("\n\n", 1)
                if trame.startswith("data: "):
                    evenements.append(json.loads(trame[6:]))
    return {"statut": statut, "evenements": evenements, "latence_s": round(time.perf_counter() - t0, 2)}


def verdict_tour(etape: dict, res: dict, historique_a: list[dict], latence_max_s: float = LATENCE_MAX_S) -> list[str]:
    if res.get("statut") != 200:
        return [f"HTTP {res.get('statut')}"]
    ev = res["evenements"]
    types = [e["type"] for e in ev]
    ecarts = []
    if "error" in types:
        ecarts.append(f"error {ev[-1].get('code')}")
    elif types[-3:] != ["sources", "token", "done"]:
        ecarts.append(f"ordre des trames : {types}")
    fin = ev[-1] if ev and ev[-1]["type"] == "done" else {}
    g = fin.get("garanties") or {}
    # Ordre 2026-11-02-1515 : en observation, une garantie fausse est une mesure (le vérificateur n'agit plus), pas un écart.
    observation = (fin.get("verificateur") or {}).get("mode") == "observation"
    if fin and not fin.get("court_circuit") and not observation and (g.get("adosses") is False or g.get("citations") is False):
        ecarts.append(f"garantie rouge : {g}")
    if res["latence_s"] > latence_max_s:
        ecarts.append(f"latence {res['latence_s']} s > {latence_max_s}")
    if etape.get("court_circuit") and fin and not fin.get("court_circuit"):
        ecarts.append("court-circuit attendu")
    if etape.get("continuite") and fin and etape["continuite"] not in (fin.get("profil_champs") or []):
        ecarts.append(f"continuité : {etape['continuite']} absent du profil ({fin.get('profil_champs')})")
    return ecarts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--arret-usd", type=float, default=0.85)
    ap.add_argument("--a-sec", action="store_true")
    a = ap.parse_args(argv)
    if a.arret_usd > 1.0:
        print("refusé : le plafond validé est 1,00 USD")
        return 1
    if a.a_sec:
        for e in PLAN:
            print(e)
        return 0
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    url = a.url.rstrip("/")
    ids = {c: f"fumee-{c}-{uuid.uuid4().hex[:12]}" for c in {e["conv"] for e in PLAN}}
    histo: dict[str, list[dict]] = {c: [] for c in ids}
    cumul, tours, arret = 0.0, [], None
    rapport = {"url": url, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "arret_usd": a.arret_usd}
    with httpx.Client() as client:
        gratuits = {
            "sans_cle": client.post(f"{url}/v2/answer/stream", json={"question": "abc", "conversation_id": "fumee-sans-cle"}).status_code,
            "sans_id": client.post(f"{url}/v2/answer/stream", json={"question": "abcd"},
                                   headers={"authorization": f"Bearer {cle}"}).status_code,
            "sante_v2": client.get(f"{url}/health").json().get("v2"),
        }
        # Ordre 2026-11-02-1710 : le seuil suit l'échéance servie (ORIENTIA_ECHEANCE_S) ; 125 s sans le bloc, comme avant.
        echeance = ((gratuits["sante_v2"] or {}).get("limite_tour") or {}).get("echeance_s")
        latence_max = echeance + 5 if echeance else LATENCE_MAX_S
        for e in PLAN:
            if cumul >= a.arret_usd:
                arret = f"seuil atteint avant {e['conv']} : {cumul:.4f} USD"
                break
            cid = ids[e["conv"]]
            if e.get("concurrent"):
                resultats: list[dict] = [{}, {}]

                def jouer(i):
                    resultats[i] = lire_flux(client, url, cle, e["question"], cid, [])
                fils = [threading.Thread(target=jouer, args=(i,)) for i in (0, 1)]
                for f in fils:
                    f.start()
                    time.sleep(0.3)
                for f in fils:
                    f.join()
                statuts = sorted(r.get("statut") for r in resultats)
                res = next((r for r in resultats if r.get("statut") == 200), resultats[0])
                ecarts = verdict_tour(e, res, histo[e["conv"]], latence_max)
                if statuts != [200, 409]:
                    ecarts.append(f"concurrence : statuts {statuts} au lieu de [200, 409]")
            else:
                res = lire_flux(client, url, cle, e["question"], cid, histo[e["conv"]])
                ecarts = verdict_tour(e, res, histo[e["conv"]], latence_max)
            fin = (res.get("evenements") or [{}])[-1]
            cout = fin.get("cout_usd") or 0.0
            cumul += cout
            texte = next((x["content"] for x in res.get("evenements", []) if x["type"] == "token"), "")
            histo[e["conv"]] += [{"role": "user", "content": e["question"]}, {"role": "assistant", "content": texte or "."}]
            tours.append({"conv": e["conv"], "question": e["question"], "statut": res.get("statut"),
                          "latence_s": res.get("latence_s"), "types": [x["type"] for x in res.get("evenements", [])],
                          "secours": fin.get("secours"), "cout_usd": cout, "profil_champs": fin.get("profil_champs"),
                          "garanties": fin.get("garanties"), "ecarts": ecarts, "debut_reponse": texte[:160]})
            print(f"{e['conv']} {res.get('statut')} {res.get('latence_s')} s {cout:.4f} USD cumul {cumul:.4f} {ecarts or 'ok'}")
    rapport |= {"gratuits": gratuits, "tours": tours, "cout_total_usd": round(cumul, 4), "arret": arret,
                "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    ecarts_gratuits = []
    if gratuits["sans_cle"] != 401:
        ecarts_gratuits.append(f"sans clé : {gratuits['sans_cle']} au lieu de 401")
    if gratuits["sans_id"] != 422:
        ecarts_gratuits.append(f"sans id : {gratuits['sans_id']} au lieu de 422")
    rapport["ecarts_gratuits"] = ecarts_gratuits
    rapport["r2_sur_ce_qui_est_joue"] = not ecarts_gratuits and all(not t["ecarts"] for t in tours)
    Path(a.sortie).write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"rapport : {a.sortie} ; coût {cumul:.4f} USD ; R2 {'tenue' if rapport['r2_sur_ce_qui_est_joue'] else 'NON tenue'}")
    if arret:
        return 2
    return 0 if rapport["r2_sur_ce_qui_est_joue"] else 1


if __name__ == "__main__":
    sys.exit(main())
