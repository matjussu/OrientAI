"""Rejeu court de la v2t chez Scaleway avant la prod (procédure `docs/prod/PROCEDURE-prod-v2t.md`, section 3.2) : écrit
AVANT tout appel. Copie du rejeu de la v2s (`results/demo/2026-10-29-v2s-rejeu-scaleway/rejeu.py`), versions décalées.

La recette v2t a mesuré la v2t chez Mistral (`results/multiversion/2026-10-30_recette_v2t/`). La combinaison servie
(v2t, filets B172 et B174, cerveau Scaleway avec secours Mistral) n'a encore aucun tour. Ce rejeu joue 5 premiers tours
de la recette (Q1, Q6, Q8 de R1bis ; E12 de l'éco ; V-SAN-13.0 du vertical) sur l'IMAGE de la tête (orientia-v2t:d94d9ffb,
ou celle de la tête au moment du geste si `git diff --name-only d94d9ffb <tête> -- src/ data/ docs/cerveau/ Dockerfile
.dockerignore requirements.lock` n'est pas vide), base v2t 2e86c1b31161 montée au futur chemin `base_c_20261030_v2t/`.

    # serveur : l'image, réseau ouvert, port 8001, clés passées par NOM (moyen de passer SCALEWAY_API_KEY : décision
    # de Jarvis au moment du geste ; le 29/10, `railway run`)
    docker run -d --name v2t_rejeu -p 127.0.0.1:8001:8000 -e MISTRAL_API_KEY -e SCALEWAY_API_KEY -e ORIENTIA_API_KEY \
        -e ORIENTIA_CERVEAU=scaleway -e ORIENTIA_DATE_FIGEE=2026-10-13 \
        -e ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite \
        -v <base>:/app/data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite:ro -v <manifeste>:...manifest.json:ro \
        orientia-v2t:d94d9ffb
    ../OrientIA/.venv/bin/python results/demo/2026-10-30-v2t-rejeu-scaleway/rejeu.py tours --sortie <dossier>/tours.json
    docker logs v2t_rejeu > <dossier>/logs_conteneur.txt 2>&1
    ../OrientIA/.venv/bin/python results/demo/2026-10-30-v2t-rejeu-scaleway/rejeu.py lignes <dossier>/tours.json <dossier>/logs_conteneur.txt

Critères (VERT par tour, tous exigés) :
1. avant chaque tour, `/health` local égal aux 9 clés de `docs/prod/empreintes_attendues.json` (v2t) et cerveau Scaleway
   avec secours, sans anomalie ni levier ; `silence_s` égal à `SILENCE_S` du code (B172 sert) ;
2. `verdict()` des témoins Scaleway (`results/demo/2026-10-20-eclaireur-scaleway/temoins_prod.py`) VERT : tour abouti,
   aucun secours de l'échéance, garanties toutes vraies, chaque appel servi par Scaleway (ORANGE si une bascule a joué :
   rapporté tel quel, pas corrigé) ; `done.version` v2t ;
3. fond : au moins une fiche de la trame `sources` est aussi dans les sources du même tour de la recette (mêmes fiches
   trouvées) ; la réponse est relue en entier contre celle de la recette (chiffres des fiches communes) ;
4. `lignes` : une ligne de journal par tour, clé `garde_rendu` présente et nulle (B174 sert), chaque appel Scaleway
   porte `premier_octet_s` et `silence_max_s` sous `SILENCE_S` (critère de `results/demo/2026-10-28-filets-prod-temoins/
   temoins_filets.py`) ; version v2t, secours « aucun ».
Contrôle d'artefacts (règle de Matteo 13779) : `tours.json` est écrit après CHAQUE tour ; après le 1er, il est relu sur
le disque et le banc s'arrête si ce que lisent `tours` et `lignes` manque ou est vide (réponse, événements, `done` avec
coût, version et fournisseurs, fiches, empreinte de conversation), ou si la ligne de journal du tour est absente de
`docker logs` (conteneur `CONTENEUR`). Témoin de ce contrôle : `rejeu.py temoin` (rouge sur un tour vidé, vert sur un
tour complet), joué avant le premier appel.
Non attendu : un texte identique (le modèle n'est pas déterministe ; la recette a joué chez Mistral, ce rejeu chez
Scaleway, même modèle glm 5.3). Date figée au 13/10 comme la recette (REGLE.md, variable posée sur le conteneur local
seulement). Plafond 1,00 USD : arrêt avant un tour si total + MAJORANT_USD le dépasse.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-20-eclaireur-scaleway"))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-28-filets-prod-temoins"))

URL = "http://127.0.0.1:8001"
RECETTE = RACINE / "results/multiversion/2026-10-30_recette_v2t"
VERSION = "v2t"
CONTENEUR = "v2t_rejeu"
PLAFOND_USD = 1.00
# Le plus cher des premiers tours de la recette v2r (L3, 0,249466 USD), arrondi ; au rejeu court v2r chez Scaleway,
# M10 a coûté 0,195941 USD. Mêmes valeurs que results/demo/2026-10-29-v2s-prod-temoins/temoins_prod.py.
MAJORANT_USD = 0.30
# (nom, fichier de la recette, id de la conversation, message) : premiers tours, sans historique.
TOURS = [
    ("Q1", "reponses_r1bis_dauphine_v2t.json", "Q1"),          # témoin de Matteo, suites du site (K-T1)
    ("Q6", "reponses_r1bis_dauphine_v2t.json", "Q6"),          # capacité du site à côté de MonMaster (K-T4, D-R1-1)
    ("Q8", "reponses_r1bis_dauphine_v2t.json", "Q8"),          # métiers cités par l'université (K-T8, D-R1-3)
    ("E12", "reponses_recette_eco_v2t.json", "E12"),           # campus à l'étranger (B240), déjà servi en v2s
    ("V-SAN-13.0", "v2t__vertical.jsonl", "V-SAN-13"),         # domaine ancien (vertical), comme au rejeu v2s
]
# v2t : les fiches nées du site (« univ: ») comptent aussi dans la comparaison des fiches avec la recette.
ID_FICHE = re.compile(r"\b(?:psup|mm|onisep|cs|rncp|univ):[A-Za-z0-9]+")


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
    return {"question": t["question"], "reponse": t["reponse_rendue"],
            "fiches": sorted(set(ID_FICHE.findall(json.dumps(t["sources_front"]))))}


def sante(v2: dict | None) -> list[str]:
    from src.api.flux_scaleway import SILENCE_S
    from temoins_prod import ecarts_sante
    e = ecarts_sante(v2, "scaleway")
    s = ((v2 or {}).get("cerveau") or {}).get("silence_s")
    if s != SILENCE_S:
        e.append(f"silence_s {s!r} au lieu de {SILENCE_S}")
    return e


def tours(sortie: Path, reprendre: bool = False) -> int:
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
    if reprendre:
        # Garde les tours déjà écrits (verdicts compris) et joue les suivants ; le contrôle d'artefacts porte sur le
        # 1er tour joué par CE lancement.
        out = json.loads(sortie.read_text(encoding="utf-8"))
        out.pop("arret", None)
        total = sum(t["cout_usd"] or 0.0 for t in out["tours"])
        pire = max([t["verdict"] for t in out["tours"]] + ["VERT"], key=("VERT", "ORANGE", "ROUGE").index)
    deja = {t["nom"] for t in out["tours"]}
    joues = 0
    with httpx.Client() as client:
        for nom, fichier, ident in TOURS:
            if nom in deja:
                continue
            ref = tour_recette(fichier, ident)
            ecarts = sante(client.get(f"{URL}/health", timeout=30).json().get("v2"))
            if ecarts or total + MAJORANT_USD > PLAFOND_USD:
                out["arret"] = f"arrêt avant « {nom} » : {ecarts}, total {total:.6f}"
                print(out["arret"])
                pire = "ROUGE"
                break
            # Le schéma n'accepte que [A-Za-z0-9_-] (src/api/schemas.py) : « V-SAN-13.0 » rendait un 422 (29/10).
            cid = f"rejeu-v2t-{nom.replace('.', '_')}-{uuid.uuid4().hex[:8]}"
            res = lire_flux(client, URL, cle, ref["question"], cid, [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MAJORANT_USD
            total += cout or 0.0
            v, motifs = verdict(ev, "scaleway")
            if fin.get("version") != VERSION:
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
            out["total_usd"] = round(total, 6)
            sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
            joues += 1
            if joues == 1:
                m = manques_artefacts(sortie, journal_conteneur())
                if m:
                    out["arret"] = f"contrôle d'artefacts après le 1er tour (13779) : {m} ; banc arrêté"
                    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
                    print(out["arret"])
                    return 1
                print("contrôle d'artefacts après le 1er tour (13779) : complet")
        out["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    apres = sante(out["health_apres"])
    out.update(total_usd=round(total, 6), verdict=pire, fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verdict {pire} ; total {total:.6f} USD ; health après : {apres or 'conforme'}")
    return 0 if pire == "VERT" and not apres else 1


def journal_conteneur() -> str:
    r = subprocess.run(["docker", "logs", CONTENEUR], capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr


def lignes_journal(texte: str) -> list[dict]:
    """Lignes de tour de la sortie brute de `docker logs` (pas le JSON de Railway)."""
    journal = []
    for brut in texte.splitlines():
        i = brut.find("{")
        if i >= 0 and '"route"' in brut:
            try:
                journal.append(json.loads(brut[i:]))
            except json.JSONDecodeError:
                continue
    return journal


def manques_artefacts(fichier: Path, logs: str) -> list[str]:
    """Ce que `tours` et `lignes` lisent du dernier tour écrit et qui manque (vide : rien ne manque)."""
    if not fichier.exists() or fichier.stat().st_size == 0:
        return [f"{fichier.name} absent ou vide"]
    d = json.loads(fichier.read_text(encoding="utf-8"))
    if not d.get("tours"):
        return ["aucun tour écrit"]
    t = d["tours"][-1]
    out = [f"{k} vide" for k in ("question", "reponse", "evenements", "conversation", "fournisseurs_cerveau")
           if not t.get(k)]
    # `fiches` peut être vide (S1 et P3 : aucune fiche dans la recette ; arrêt à tort du 29/10, tours_arret_faux_rouge.json)
    # mais doit exister.
    if "fiches" not in t:
        out.append("fiches absent")
    fin = (t.get("evenements") or [{}])[-1]
    if fin.get("type") != "done":
        out.append("pas d'événement done")
    else:
        out += [f"done.{k} absent" for k in ("cout_usd", "version", "fournisseurs_cerveau") if fin.get(k) is None]
    if t.get("cout_usd") is None:
        out.append("cout_usd absent")
    trouvees = [x for x in lignes_journal(logs) if x.get("conversation") == t.get("conversation") and "latence_s" in x]
    if len(trouvees) != 1:
        out.append(f"{len(trouvees)} ligne(s) de journal pour le tour")
    elif "garde_rendu" not in trouvees[0] or not trouvees[0].get("appels"):
        out.append("ligne de journal sans garde_rendu ou sans appels")
    return out


def temoin(fichier: Path, logs: Path) -> int:
    """Témoin du contrôle d'artefacts sur un tour réel (`tours.json` et journal d'un rejeu joué) : vert sur le tour
    complet, rouge sur le même tour vidé de sa réponse, sans sa ligne de journal, et sur un fichier absent."""
    import tempfile
    texte = logs.read_text(encoding="utf-8")
    d = json.loads(fichier.read_text(encoding="utf-8"))
    d["tours"] = d["tours"][:1]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "tours.json"
        p.write_text(json.dumps(d), encoding="utf-8")
        complet = manques_artefacts(p, texte)
        vide = json.loads(json.dumps(d))
        vide["tours"][0]["reponse"] = ""
        p.write_text(json.dumps(vide), encoding="utf-8")
        sans_reponse = manques_artefacts(p, texte)
        p.write_text(json.dumps(d), encoding="utf-8")
        sans_ligne = manques_artefacts(p, "")
        absent = manques_artefacts(Path(tmp) / "absent.json", texte)
    print(f"complet : {complet or 'rien ne manque'}\nréponse vidée : {sans_reponse}\nsans journal : {sans_ligne}\n"
          f"fichier absent : {absent}")
    return 0 if not complet and sans_reponse and sans_ligne and absent else 1


def lignes(fichier: Path, logs: Path) -> int:
    """Lignes du journal du conteneur (sortie brute de `docker logs`, pas le JSON de Railway)."""
    from src.api.flux_scaleway import SILENCE_S
    from temoins_filets import juger
    journal = lignes_journal(logs.read_text(encoding="utf-8"))
    pire = 0
    for tour in json.loads(fichier.read_text(encoding="utf-8"))["tours"]:
        trouvees = [x for x in journal if x.get("conversation") == tour["conversation"] and "latence_s" in x]
        if len(trouvees) != 1:
            print(f"{tour['nom']} : ROUGE, {len(trouvees)} ligne(s)")
            pire = 1
            continue
        x = trouvees[0]
        motifs = juger(x, SILENCE_S)
        if x.get("version") != VERSION:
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
    a1 = sp.add_parser("tours")
    a1.add_argument("--sortie", required=True, type=Path)
    a1.add_argument("--reprendre", action="store_true")
    for nom in ("lignes", "temoin"):
        a2 = sp.add_parser(nom)
        a2.add_argument("tours", type=Path)
        a2.add_argument("logs", type=Path)
    a = ap.parse_args()
    if a.cmd == "tours":
        return tours(a.sortie, a.reprendre)
    return lignes(a.tours, a.logs) if a.cmd == "lignes" else temoin(a.tours, a.logs)


if __name__ == "__main__":
    sys.exit(main())
