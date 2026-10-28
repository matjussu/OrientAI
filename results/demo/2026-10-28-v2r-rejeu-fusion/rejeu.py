"""Rejeu court de la v2r fusionnée avec `main` (ordre 2026-10-28-0720, étape 5) : écrit AVANT tout appel.

La recette P1 a mesuré la v2r SANS les filets B172 et B174 (branche sans `main` fd84ccac, `docs/couverture/p1/
REPRISE-P1.md`, section 3). Ce rejeu joue 5 premiers tours de la recette sur l'IMAGE du code fusionné (7d012276), cerveau
Scaleway avec secours Mistral comme en prod, base L3 montée, pour montrer que la fusion ne change pas les réponses.

    # serveur : l'image orientia-v2r:7d012276, réseau ouvert, port 8001, clés passées par nom depuis `railway run`
    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- \
        .venv/bin/python results/demo/2026-10-28-v2r-rejeu-fusion/rejeu.py tours --sortie <dossier>/tours.json
    docker logs v2r_rejeu > <dossier>/logs_conteneur.txt 2>&1
    .venv/bin/python results/demo/2026-10-28-v2r-rejeu-fusion/rejeu.py lignes <dossier>/tours.json <dossier>/logs_conteneur.txt

Critères (VERT par tour, tous exigés) :
1. avant chaque tour, `/health` local égal aux 9 clés de `docs/prod/empreintes_attendues.json` (v2r) et cerveau Scaleway
   avec secours, sans anomalie ni levier ; `silence_s` égal à `SILENCE_S` du code (B172 sert) ;
2. `verdict()` des témoins Scaleway (`results/demo/2026-10-20-eclaireur-scaleway/temoins_prod.py`) VERT : tour abouti,
   aucun secours de l'échéance, garanties toutes vraies, chaque appel servi par Scaleway (ORANGE si une bascule a joué :
   rapporté tel quel, pas corrigé) ; `done.version` v2r ;
3. fond : au moins une fiche de la trame `sources` est aussi dans les sources du même tour de la recette (mêmes fiches
   trouvées) ; la réponse est relue en entier contre celle de la recette (chiffres des fiches communes) ;
4. `lignes` : une ligne de journal par tour, clé `garde_rendu` présente et nulle (B174 sert), chaque appel Scaleway
   porte `premier_octet_s` et `silence_max_s` sous `SILENCE_S` (critère de `results/demo/2026-10-28-filets-prod-temoins/
   temoins_filets.py`).
Non attendu : un texte identique (le modèle n'est pas déterministe ; la recette a joué chez Mistral, ce rejeu chez
Scaleway, même modèle glm 5.3). Date figée au 13/10 comme la recette (variable posée sur le conteneur local seulement).
Plafond 1,50 USD : arrêt avant un tour si total + MAJORANT_USD le dépasse.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-20-eclaireur-scaleway"))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-28-filets-prod-temoins"))

URL = "http://127.0.0.1:8001"
RECETTE = RACINE / "results/multiversion/2026-10-28_recette_v2r"
PLAFOND_USD = 1.50
# Le plus cher des premiers tours de la recette v2r (L3, 0,249466 USD, reponses_recette_neuves_v2r.json), arrondi.
MAJORANT_USD = 0.30
# (nom, fichier de la recette, id de la conversation, message) : premiers tours, sans historique.
TOURS = [
    ("T9", "reponses_recette_neuves_v2r.json", "T9"),
    ("M10", "reponses_recette_neuves_v2r.json", "M10"),
    ("L6", "reponses_recette_neuves_v2r.json", "L6"),
    ("E5", "reponses_recette_eco_v2r.json", "E5"),
    ("V-INF-02", "v2r__vertical.jsonl", "V-INF-02"),
]
ID_FICHE = re.compile(r"\b(?:psup|mm|onisep|cs|rncp):[A-Za-z0-9]+")


def tour_recette(fichier: str, ident: str) -> dict:
    """Question et identifiants des fiches du premier tour de la recette."""
    if fichier.endswith(".jsonl"):
        for brut in (RECETTE / fichier).read_text(encoding="utf-8").splitlines():
            x = json.loads(brut)
            if x["id"] == ident and not x["history"]:
                return {"question": x["question"], "reponse": x["answer"],
                        "fiches": sorted(set(ID_FICHE.findall(json.dumps(x["sources"]))))}
        raise KeyError(ident)
    d = json.loads((RECETTE / fichier).read_text(encoding="utf-8"))
    t = next(c for c in d["conversations"] if c["id"] == ident)["tours"][0]
    return {"question": t["question"], "reponse": t["reponse"],
            "fiches": sorted(set(ID_FICHE.findall(json.dumps(t["sources_front"]))))}


def sante(v2: dict | None) -> list[str]:
    from src.api.flux_scaleway import SILENCE_S
    from temoins_prod import ecarts_sante
    e = ecarts_sante(v2, "scaleway")
    s = ((v2 or {}).get("cerveau") or {}).get("silence_s")
    if s != SILENCE_S:
        e.append(f"silence_s {s!r} au lieu de {SILENCE_S}")
    return e


def tours(sortie: Path) -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    from src.api.v2 import empreinte_conversation
    from temoins_prod import verdict
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    out = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
           "tours": []}
    total, pire = 0.0, "VERT"
    with httpx.Client() as client:
        for nom, fichier, ident in TOURS:
            ref = tour_recette(fichier, ident)
            ecarts = sante(client.get(f"{URL}/health", timeout=30).json().get("v2"))
            if ecarts or total + MAJORANT_USD > PLAFOND_USD:
                out["arret"] = f"arrêt avant « {nom} » : {ecarts}, total {total:.6f}"
                print(out["arret"])
                pire = "ROUGE"
                break
            cid = f"rejeu-v2r-{nom}-{uuid.uuid4().hex[:8]}"
            res = lire_flux(client, URL, cle, ref["question"], cid, [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MAJORANT_USD
            total += cout or 0.0
            v, motifs = verdict(ev, "scaleway")
            if fin.get("version") != "v2r":
                v, motifs = "ROUGE", motifs + [f"version servie {fin.get('version')}"]
            fiches = sorted(set(ID_FICHE.findall(json.dumps([e for e in ev if e.get("type") == "sources"]))))
            communes = sorted(set(fiches) & set(ref["fiches"]))
            if ref["fiches"] and not communes:
                v, motifs = "ROUGE", motifs + ["aucune fiche commune avec la recette"]
            texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
            pire = max(pire, v, key=("VERT", "ORANGE", "ROUGE").index)
            out["tours"].append({"nom": nom, "question": ref["question"], "conversation": empreinte_conversation(cid),
                                 "statut": res.get("statut"), "latence_s": res.get("latence_s"), "cout_usd": cout,
                                 "verdict": v, "motifs": motifs, "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"),
                                 "fiches": fiches, "fiches_recette": ref["fiches"], "fiches_communes": communes,
                                 "reponse": texte, "reponse_recette": ref["reponse"], "evenements": ev})
            print(f"{nom} : {res.get('statut')} {res.get('latence_s')} s {cout} USD {v} {motifs} ; fiches communes "
                  f"{len(communes)} sur {len(ref['fiches'])} de la recette ({len(fiches)} rendues)")
        out["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    apres = sante(out["health_apres"])
    out.update(total_usd=round(total, 6), verdict=pire, fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verdict {pire} ; total {total:.6f} USD ; health après : {apres or 'conforme'}")
    return 0 if pire == "VERT" and not apres else 1


def lignes(fichier: Path, logs: Path) -> int:
    """Lignes du journal du conteneur (sortie brute de `docker logs`, pas le JSON de Railway)."""
    from src.api.flux_scaleway import SILENCE_S
    from temoins_filets import juger
    journal = []
    for brut in logs.read_text(encoding="utf-8").splitlines():
        i = brut.find("{")
        if i >= 0 and '"route"' in brut:
            try:
                journal.append(json.loads(brut[i:]))
            except json.JSONDecodeError:
                continue
    pire = 0
    for tour in json.loads(fichier.read_text(encoding="utf-8"))["tours"]:
        trouvees = [x for x in journal if x.get("conversation") == tour["conversation"] and "latence_s" in x]
        if len(trouvees) != 1:
            print(f"{tour['nom']} : ROUGE, {len(trouvees)} ligne(s)")
            pire = 1
            continue
        x = trouvees[0]
        motifs = juger(x, SILENCE_S)
        if x.get("version") != "v2r":
            motifs.append(f"version {x.get('version')}")
        if x.get("secours") != "aucun":
            motifs.append(f"secours {x.get('secours')}")
        octets = [a.get("premier_octet_s") for a in x.get("appels") or []]
        print(f"{tour['nom']} : {'VERT' if not motifs else 'ROUGE : ' + str(motifs)} ; garde_rendu "
              f"{x.get('garde_rendu')!r} ; premiers octets {octets}")
        pire = pire or bool(motifs)
    return pire


def main() -> int:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("tours").add_argument("--sortie", required=True, type=Path)
    a2 = sp.add_parser("lignes")
    a2.add_argument("tours", type=Path)
    a2.add_argument("logs", type=Path)
    a = ap.parse_args()
    return tours(a.sortie) if a.cmd == "tours" else lignes(a.tours, a.logs)


if __name__ == "__main__":
    sys.exit(main())
