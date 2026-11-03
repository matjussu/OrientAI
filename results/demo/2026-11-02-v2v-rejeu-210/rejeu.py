"""Rejeu des tours qui ont dépassé 120 s, avec la limite haute (ordre 2026-11-02-1710, décision de Matteo 14054 et 14056).
Règle : `REGLE.md`, même dossier, écrite AVANT tout appel et envoyée à Jarvis. Copie du rejeu de la v2t
(`results/demo/2026-10-30-v2t-rejeu-scaleway/rejeu.py`) : tours et critères changés, garde et contrôle d'artefacts repris.

    rejeu.py temoin <tours d'un rejeu joué> <journal>   # témoin du contrôle d'artefacts, avant le premier appel
    rejeu.py tours --sortie <dossier>/tours.json        # PAYANT : sur le go de Jarvis
    rejeu.py cote <dossier>/tours.json                  # écrit COTE-A-COTE.md à côté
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
VERSION = "v2v"
CONTENEUR = "v2v_rejeu"
PLAFOND_USD = 4.00      # go de Matteo 14056
ECHEANCE_S = 210.0
MODE = "observation"
ARRET_PANNES_DE_SUITE = 3
# Le plus cher des premiers tours de la recette v2r (L3, 0,249466 USD), arrondi ; au rejeu court v2r chez Scaleway,
# M10 a coûté 0,195941 USD. Mêmes valeurs que results/demo/2026-10-29-v2s-prod-temoins/temoins_prod.py.
MAJORANT_USD = 0.30
# Les tours passés à l'échéance : recette v2t (`secours` non « aucun », relevé sur `trace.echeance`, 14 sur 143), plus
# V-INF-06.0, seule échéance du bras prod de l'éclaireur A absente de la recette. (id, tour, fichier de la recette).
# Un tour 1 joue d'abord le tour 0 de sa conversation, compté mais hors de la lecture : il n'a pas dépassé.
A_REJOUER = [("V-INF-05", 0), ("V-INF-06", 0), ("V-INF-12", 0), ("V-INF-14", 0), ("V-INF-18", 0), ("V-SAN-07", 0),
             ("V-SAN-11", 0), ("V-SAN-15", 0), ("V-MAT-10", 0), ("V-MAT-15", 0), ("V-INF-04", 1), ("V-INF-19", 1),
             ("V-SAN-20", 1), ("V-MAT-14", 1), ("FON-06", 0)]
FICHIERS = {"FON-06": "v2t__lot_v2.jsonl"}
ECLAIREUR = Path(__file__).parent / "reference_eclaireur_v_inf_06.json"
# v2t : les fiches nées du site (« univ: ») comptent aussi dans la comparaison des fiches avec la recette.
ID_FICHE = re.compile(r"\b(?:psup|mm|onisep|cs|rncp|univ):[A-Za-z0-9]+")


def tour_recette(ident: str, turn: int) -> dict:
    """Question, réponse servie et secours du tour dans la recette (V-INF-06.0 : réponse du bras prod de l'éclaireur)."""
    for brut in (RECETTE / FICHIERS.get(ident, "v2t__vertical.jsonl")).read_text(encoding="utf-8").splitlines():
        x = json.loads(brut)
        if x["id"] == ident and (x.get("turn") or 0) == turn:
            ref = {"question": x["question"], "reponse": x["answer"], "latence_s": x.get("latency_s"),
                   "secours": (x.get("trace") or {}).get("secours") or "aucun", "source": "recette v2t, Mistral",
                   "fiches": sorted(set(ID_FICHE.findall(json.dumps(x["sources"]))))}
            if ident == "V-INF-06":
                e = json.loads(ECLAIREUR.read_text(encoding="utf-8"))
                ref.update(reponse=e["reponse"], latence_s=e["duree_s"], secours=e["secours"], fiches=[],
                           source="éclaireur A du 02/11, bras prod, Scaleway")
            return ref
    raise KeyError((ident, turn))


def sante(v2: dict | None) -> list[str]:
    from src.api.flux_scaleway import SILENCE_S
    from temoins_prod import ecarts_sante
    e = ecarts_sante(v2, "scaleway")
    s = ((v2 or {}).get("cerveau") or {}).get("silence_s")
    if s != SILENCE_S:
        e.append(f"silence_s {s!r} au lieu de {SILENCE_S}")
    return e


def sante_limite(v2: dict | None) -> list[str]:
    """Ce que ce rejeu mesure : la v2v, en observation, à 210 s. Tout écart l'arrête avant de payer."""
    v = v2 or {}
    e = []
    if (v.get("verificateur") or {}).get("mode") != MODE:
        e.append(f"verificateur {v.get('verificateur')}")
    if (v.get("limite_tour") or {}).get("echeance_s") != ECHEANCE_S or (v.get("limite_tour") or {}).get("anomalie"):
        e.append(f"limite_tour {v.get('limite_tour')}")
    return e


def _jouer(client, cle, question, cid, history) -> dict:
    from scripts.prod.fumee_v2 import lire_flux
    res = lire_flux(client, URL, cle, question, cid, history)
    ev = res.get("evenements") or []
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
    return {"res": res, "ev": ev, "fin": fin, "texte": "".join(e.get("content") or "" for e in ev if e.get("type") == "token"),
            "cout": fin.get("cout_usd") if fin else MAJORANT_USD}


def tours(sortie: Path, reprendre: bool = False) -> int:
    import httpx

    from src.api.v2 import empreinte_conversation
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    out = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
           "tours": [], "tours_de_contexte": []}
    if reprendre:
        out = json.loads(sortie.read_text(encoding="utf-8"))
        out.pop("arret", None)
    total = sum(t["cout_usd"] or 0.0 for t in out["tours"] + out["tours_de_contexte"])
    deja = {t["nom"] for t in out["tours"]}
    joues, pannes = 0, 0
    with httpx.Client() as client:
        def garde(nom):
            v2 = client.get(f"{URL}/health", timeout=30).json().get("v2")
            ecarts = sante(v2) + sante_limite(v2)
            if ecarts or total + MAJORANT_USD > PLAFOND_USD:
                return f"arrêt avant « {nom} » : {ecarts}, total {total:.6f}"
            return None

        for ident, turn in A_REJOUER:
            nom = f"{ident}.{turn}"
            if nom in deja:
                continue
            ref = tour_recette(ident, turn)
            cid = f"rejeu-v2v-{nom.replace('.', '_')}-{uuid.uuid4().hex[:8]}"
            history: list[dict] = []
            if turn:
                arret = garde(f"{ident}.0 (contexte)")
                if arret:
                    out["arret"] = arret
                    print(arret)
                    break
                r0 = tour_recette(ident, 0)
                j0 = _jouer(client, cle, r0["question"], cid, [])
                total += j0["cout"] or 0.0
                history = [{"role": "user", "content": r0["question"]}, {"role": "assistant", "content": j0["texte"]}]
                out["tours_de_contexte"].append({"nom": f"{ident}.0", "cout_usd": j0["cout"], "latence_s": j0["res"].get("latence_s"),
                                                 "secours": j0["fin"].get("secours")})
            arret = garde(nom)
            if arret:
                out["arret"] = arret
                print(arret)
                break
            j = _jouer(client, cle, ref["question"], cid, history)
            total += j["cout"] or 0.0
            fin = j["fin"]
            fiches = sorted(set(ID_FICHE.findall(json.dumps([e for e in j["ev"] if e.get("type") == "sources"]))))
            out["tours"].append({"nom": nom, "question": ref["question"], "conversation": empreinte_conversation(cid),
                                 "statut": j["res"].get("statut"), "latence_s": j["res"].get("latence_s"), "cout_usd": j["cout"],
                                 "secours": fin.get("secours"), "version": fin.get("version"),
                                 "garanties": fin.get("garanties"), "verificateur": fin.get("verificateur"),
                                 "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"), "fiches": fiches,
                                 "reference": ref, "reponse": j["texte"], "evenements": j["ev"]})
            pannes = 0 if fin else pannes + 1
            print(f"{nom} : {j['res'].get('statut')} {j['res'].get('latence_s')} s {j['cout']} USD secours "
                  f"{fin.get('secours')} (avant : {ref['secours']}, {ref['latence_s']} s) ; total {total:.4f}", flush=True)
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
                print("contrôle d'artefacts après le 1er tour (13779) : complet", flush=True)
            if pannes >= ARRET_PANNES_DE_SUITE:
                out["arret"] = f"{pannes} tours de suite sans done : panne, banc arrêté"
                print(out["arret"])
                break
    out.update(total_usd=round(total, 6), fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.6f} USD ; tours joués {len(out['tours'])} sur {len(A_REJOUER)}")
    return 1 if out.get("arret") else 0


def cote(fichier: Path) -> int:
    """Les réponses côte à côte, pour la relecture humaine : ce qui était servi, ce que sert la limite haute."""
    d = json.loads(fichier.read_text(encoding="utf-8"))
    lignes_md = ["# Rejeu à 210 s : ce qui était servi, ce qui est servi", "",
                 "| Tour | Avant : secours, durée | À 210 s : secours, durée | Coût (USD) |", "|---|---|---|---|"]
    for t in d["tours"]:
        r = t["reference"]
        lignes_md.append(f"| {t['nom']} | {r['secours']}, {r['latence_s']} s | {t['secours']}, {t['latence_s']} s | {t['cout_usd']} |")
    for t in d["tours"]:
        r = t["reference"]
        lignes_md += ["", f"## {t['nom']}", "", f"**Question** : {t['question']}", "",
                      f"### Avant ({r['source']} ; secours {r['secours']}, {r['latence_s']} s)", "", r["reponse"], "",
                      f"### À 210 s, observation ({t['secours']}, {t['latence_s']} s)", "", t["reponse"]]
    (fichier.parent / "COTE-A-COTE.md").write_text("\n".join(lignes_md) + "\n", encoding="utf-8")
    return 0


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
    out = [f"{k} vide" for k in ("question", "reponse", "evenements", "conversation", "fournisseurs_cerveau", "reference")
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
    elif trouvees[0].get("echeance_s") != ECHEANCE_S or (trouvees[0].get("verificateur") or {}).get("mode") != MODE:
        out.append(f"ligne de journal : echeance_s {trouvees[0].get('echeance_s')}, verificateur {trouvees[0].get('verificateur')}")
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


def main() -> int:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("tours")
    a1.add_argument("--sortie", required=True, type=Path)
    a1.add_argument("--reprendre", action="store_true")
    a2 = sp.add_parser("temoin")
    a2.add_argument("tours", type=Path)
    a2.add_argument("logs", type=Path)
    sp.add_parser("cote").add_argument("tours", type=Path)
    a = ap.parse_args()
    if a.cmd == "tours":
        return tours(a.sortie, a.reprendre)
    return cote(a.tours) if a.cmd == "cote" else temoin(a.tours, a.logs)


if __name__ == "__main__":
    sys.exit(main())
