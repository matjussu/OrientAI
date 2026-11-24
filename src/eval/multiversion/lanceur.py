"""Joue une version sur un banc : `<tag>/<version>__<banc>.jsonl`, un tour par ligne, reprise par conversation.

Budget (protocole section 7) : registre `<tag>/budget.json`, somme de tous les runs du tag par fournisseur. Avant
chaque conversation, le lanceur s'arrête si cumulé + coût de la conversation la plus chère déjà vue (sur ce
fournisseur) dépasse le plafond. Un tour sans usage mesuré compte « non mesuré » : si c'est le cas, le lanceur
s'arrête aussi, puisqu'il ne peut plus garantir le plafond.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import statistics
import threading
import time
import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from src.eval.battery.config import PRICES, REPO
from src.eval.battery.runner import code_state, complete_conversations, read_jsonl
from src.eval.multiversion.mesures import est_v2, vitesse_sortie

BANCS = {
    "vertical": Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json",
    "lot0": REPO / "src/eval/battery/battery.json",
    # Gate F du cerveau v2 (contrat du cerveau, section 9), écrit avant le code (étape 3).
    "gatef": REPO / "docs/cerveau/gate_f/requetes_gate_f.json",
    # Gate G6 de l'étape 6 (CONTRAT-etape6, section 6), gelé le 27/09 (6 bis.3).
    "g6": REPO / "docs/cerveau/etape6/gate_g6/questions_g6.json",
    # Gate G5 de l'étape 5 (CONTRAT-etape5, section 3), gelé le 27/09 (v0.1).
    "g5": REPO / "docs/cerveau/etape5/gate_g5/conversations_g5.json",
    # Familles neuves du lot v2 (ordre 2026-10-13-1305), attendus écrits avant le run : docs/v2/banc/REGLE-banc-v2j.md.
    "lot_v2": REPO / "docs/v2/banc/banc_lot_v2.json",
    # Mesure de fin de la mémoire (PLAN-MOTEUR 8, sélection validée par Jarvis le 14/11), générée par mesure_fin.py.
    "mesure_fin": REPO / "docs/memoire/bancs/mesure_fin.json",
    # Banc réel « supérieur, avant » (ordre 2026-11-16-1340, go Matteo 15549) : les 30 questions figées du banc à sec
    # (commit dc15f261), écrites par docs/couverture/carte_v0/banc_reel/ecrire_banc.py.
    "superieur_avant": REPO / "docs/couverture/carte_v0/banc_reel/banc_superieur_avant.json",
    # V3b couche 1 (ordre 2026-11-16-1340, D9 option A, Matteo 15709) : 10 questions figées avant la construction
    # (commit 2ade1071), jouées avant puis après ; lecture humaine, aucun juge.
    "v3b_couche1": REPO / "docs/catalogue/v3b/banc/banc_couche1.json",
    "fiches_justes": REPO / "docs/couverture/fiches_justes/banc/banc_fiches_justes.json",
    # Lot A après prépa (ordre 2026-11-21-1235, go de Jarvis du 21/11, plafond 1,50 USD) : 12 questions de la conception
    # (section 5), figées avant le banc éclaireur ; lecture humaine, aucun juge.
    "apres_prepa_lot_a": REPO / "docs/catalogue/apres-prepa/banc/banc_lot_a.json",
}
# sha256 fixés au protocole (section 3) : un banc modifié n'est pas le même instrument.
BANCS_SHA = {"vertical": "f467374be3d7", "lot0": "5b268bf34d91", "gatef": "5c78dc6e9001", "g6": "8fd481c6aeca",
             "g5": "478edc71a643", "lot_v2": "a1efb73e2b55", "mesure_fin": "2a0b2f59daca",
             "superieur_avant": "2367a55410da", "v3b_couche1": "7045f4463223", "apres_prepa_lot_a": "c1f5da68e6d3",
             "fiches_justes": "eea215cd500d"}
RESULTATS = REPO / "results/multiversion"
PLAFONDS_USD = {"openai": 9.5, "mistral": 8.0}  # protocole v0.3, plafond OpenAI date du 25/09 12h04


def fournisseur(modele: str) -> str:
    if modele.startswith(("gpt", "openai")):
        return "openai"
    if modele.startswith(("mistral", "zai", "magistral", "codestral")):
        return "mistral"
    if modele.startswith("claude"):
        return "anthropic"
    raise ValueError(f"fournisseur inconnu pour {modele}")


def cout(usage: dict) -> tuple[float, int]:
    """(coût USD au prix publié, nombre d'appels non mesurés). Un modèle sans prix connu lève une erreur."""
    total, non_mesures = 0.0, 0
    for modele, u in usage.items():
        if modele not in PRICES:
            raise ValueError(f"pas de prix publié pour {modele} : l'ajouter à config.PRICES avant de jouer")
        pin, pout = PRICES[modele]
        total += (u.get("entree", 0) * pin + u.get("sortie", 0) * pout) / 1e6
        non_mesures += u.get("non_mesures", 0)
    return total, non_mesures


def charger_banc(nom: str) -> tuple[list[dict], str]:
    p = BANCS[nom]
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if not sha.startswith(BANCS_SHA[nom]):
        raise SystemExit(f"banc {nom} modifié : sha {sha[:12]}, protocole {BANCS_SHA[nom]}")
    doc = json.loads(p.read_text(encoding="utf-8"))
    if nom in ("gatef", "g6"):
        # Les gates écrivent leurs tours sous « tours » : lus comme les « turns » des bancs, rien d'autre ne change.
        return [{"id": q["id"], "persona": "gate_f" if nom == "gatef" else "gate_g6", "domaine": q.get("domaine"),
                 "tags": [q["famille"]],
                 "turns": q["tours"]} for q in doc["questions"]], sha
    if nom == "g5":
        return [{"id": c["id"], "persona": "gate_g5", "domaine": c.get("domaine"), "tags": [c["famille"]],
                 "turns": [t["message"] for t in c["tours"]]} for c in doc["conversations"]], sha
    return doc["items"], sha


class Budget:
    def __init__(self, dossier: Path, plafonds: dict[str, float] = PLAFONDS_USD,
                 reserves: dict[str, float] | None = None):
        """`reserves` : réserve minimale par conversation et par fournisseur (banc de recette du 12/10, garde par
        conversation à 0,26 USD au moins, la plus chère du vertical au 26/09) ; le garde réserve le maximum de cette
        réserve et de la conversation la plus chère déjà vue."""
        self.chemin = dossier / "budget.json"
        self.plafonds = plafonds
        self.reserves = dict(reserves or {})
        self.verrou = threading.Lock()
        self.etat = (json.loads(self.chemin.read_text()) if self.chemin.exists()
                     else {"plafonds_usd": plafonds, "depense_usd": {}, "max_conversation_usd": {},
                           "non_mesures": 0, "runs": [], "estimations": []})

    def _ecrire(self) -> None:
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        self.chemin.write_text(json.dumps(self.etat, ensure_ascii=False, indent=1) + "\n")

    def _reserve(self, f: str) -> float:
        return max(self.etat["max_conversation_usd"].get(f, 0.0), self.reserves.get(f, 0.0))

    def cout_connu(self, fournisseurs: set[str]) -> bool:
        with self.verrou:
            return all(f in self.etat["max_conversation_usd"] or f in self.reserves
                       for f in fournisseurs if f in self.plafonds)

    def peut_jouer(self, fournisseurs: set[str], en_vol: int = 0) -> str | None:
        """None si la conversation suivante tient sous chaque plafond, les `en_vol` conversations déjà lancées
        comptées chacune au coût de la plus chère vue ; sinon la raison de l'arrêt."""
        with self.verrou:
            if self.etat["non_mesures"]:
                return f"{self.etat['non_mesures']} appel(s) sans usage mesuré : plafond non garanti"
            for f in fournisseurs:
                if f not in self.plafonds:
                    continue
                prevu = self.etat["depense_usd"].get(f, 0.0) + (en_vol + 1) * self._reserve(f)
                if prevu > self.plafonds[f]:
                    return (f"{f} : dépensé {self.etat['depense_usd'].get(f, 0.0):.3f} + conversation max "
                            f"{self._reserve(f):.3f} > plafond {self.plafonds[f]}")
        return None

    def ajouter_conversation(self, par_fournisseur: dict[str, float], non_mesures: int) -> None:
        with self.verrou:
            for f, v in par_fournisseur.items():
                self.etat["depense_usd"][f] = round(self.etat["depense_usd"].get(f, 0.0) + v, 6)
                self.etat["max_conversation_usd"][f] = max(self.etat["max_conversation_usd"].get(f, 0.0), v)
            self.etat["non_mesures"] += non_mesures
            self._ecrire()

    def ajouter_hors_tours(self, libelle: str, usage: dict) -> float:
        c, nm = cout(usage)
        par_f: dict[str, float] = {}
        for modele, u in usage.items():
            pin, pout = PRICES[modele]
            f = fournisseur(modele)
            par_f[f] = par_f.get(f, 0.0) + (u.get("entree", 0) * pin + u.get("sortie", 0) * pout) / 1e6
        with self.verrou:
            for f, v in par_f.items():
                self.etat["depense_usd"][f] = round(self.etat["depense_usd"].get(f, 0.0) + v, 6)
            self.etat["non_mesures"] += nm
            self.etat["runs"].append({"hors_tours": libelle, "usage": usage, "cout_usd": round(c, 6)})
            self._ecrire()
        return c

    def journal(self, entree: dict) -> None:
        with self.verrou:
            self.etat["runs"].append(entree)
            self._ecrire()


def _jouer_conversation(version, item: dict, banc: str) -> list[dict]:
    history: list[dict] = []
    tours = []
    # Étape 5 (CONTRAT-etape5, K4) : une version qui tient sa mémoire par conversation reçoit un identifiant, unique à
    # chaque jeu de la conversation (une conversation rejouée dans le même processus repart d'un état neuf).
    cid = f"{banc}:{item['id']}:{uuid.uuid4().hex[:8]}" if getattr(version, "PAR_CONVERSATION", False) else None
    for turn, question in enumerate(item["turns"]):
        t0 = time.time()
        try:
            if getattr(version, "MEMOIRE", False) and "memoire" in item:
                # v2w (CONTRAT-memoire, PLAN-MOTEUR 8) : la mémoire écrite à l'avance pour cette conversation, à chaque tour.
                r = version.ask(question, history, conversation=cid, memoire=item["memoire"])
            else:
                r = version.ask(question, history, conversation=cid) if cid else version.ask(question, history)
            erreur = None
            if not (r.get("reponse") or "").strip():
                # L'usage et la trace d'une réponse vide sont gardés : jetés, le coût du tour disparaissait du
                # registre (constaté au palier 0 du v2, 25/09).
                vide = RuntimeError("reponse vide")
                vide.usage, vide.trace = r.get("usage") or {}, r.get("trace") or {}
                raise vide
        except Exception as e:  # noqa: BLE001 - une panne n'arrête pas le banc, elle est gardée et comptée
            r = {"reponse": "", "sources": [], "source_positions": [], "usage": getattr(e, "usage", {}) or {},
                 "trace": getattr(e, "trace", {}) or {}, "appels": getattr(e, "appels", None),
                 "cout_facture_usd": getattr(e, "cout_facture_usd", None)}
            erreur = f"{type(e).__name__}: {e}\n{traceback.format_exc()[-800:]}"
        c, nm = cout(r.get("usage") or {})
        tours.append({"id": item["id"], "turn": turn, "persona": item["persona"], "domaine": item.get("domaine"),
                      "tags": item.get("tags", []), "question": question, "history": list(history),
                      "latency_s": round(time.time() - t0, 2), "error": erreur, "version": version.nom,
                      "banc": banc, "answer": r.get("reponse") or "", "sources": r.get("sources") or [],
                      "source_positions": r.get("source_positions") or [], "usage": r.get("usage") or {},
                      "appels": r.get("appels"), "cout_usd": round(c, 6), "non_mesures": nm,
                      "cout_facture_usd": r.get("cout_facture_usd"),
                      "trace": r.get("trace") or {}, "model": r.get("modele"), "avec_memoire": "memoire" in item})
        history = history + [{"role": "user", "content": question},
                             {"role": "assistant", "content": r.get("reponse") or "(erreur)"}]
    return tours


def _par_fournisseur(version, rec: dict) -> tuple[dict[str, float], int]:
    """(coût du tour par fournisseur, appels non mesurés) pour le garde. Une version `GARDE_FACTUREE` (v2i, banc de recette
    du 12/10) est gardée sur le coût facturé du tour (`comptage.cout_facture`, cache compté), un seul fournisseur par
    construction ; un tour sans coût facturé compte « non mesuré », ce qui arrête le lanceur. Les autres versions : prix
    publié, comme avant. Levier `ORIENTIA_SABOTAGE_LANCEUR=garde_tarif_plein` : le garde ignore le facturé (test)."""
    nm = rec["non_mesures"]
    if getattr(version, "GARDE_FACTUREE", False) and os.environ.get("ORIENTIA_SABOTAGE_LANCEUR") != "garde_tarif_plein":
        fs = {fournisseur(m) for m in version.modeles}
        if len(fs) != 1:
            raise SystemExit(f"{version.nom} : garde facturé sur plusieurs fournisseurs ({sorted(fs)})")
        if rec.get("cout_facture_usd") is None:
            return {}, nm + 1
        return {fs.pop(): rec["cout_facture_usd"]}, nm
    par_f: dict[str, float] = {}
    for modele, u in rec["usage"].items():
        pin, pout = PRICES[modele]
        f = fournisseur(modele)
        par_f[f] = par_f.get(f, 0.0) + (u.get("entree", 0) * pin + u.get("sortie", 0) * pout) / 1e6
    return par_f, nm


def jouer(version, banc: str, tag: str, limite: list[str] | None = None, log=print,
          empreinte_attendue: dict | None = None, plafonds: dict[str, float] = PLAFONDS_USD,
          budget_tag: str | None = None, reserves: dict[str, float] | None = None,
          controle_artefacts: bool = False) -> dict:
    """`budget_tag` : registre de budget d'un autre tag (l'essai à blanc compte dans le budget de la référence).
    `reserves` : réserve minimale par conversation (`Budget`). `controle_artefacts` : règle de Matteo 13779, toujours vrai
    depuis la ligne de commande (`__main__`, chemin de tout banc réel) ; faux pour les versions factices des tests."""
    items, sha = charger_banc(banc)
    dossier = RESULTATS / tag
    dossier.mkdir(parents=True, exist_ok=True)
    code = code_state()
    empreinte = version.empreinte()
    if empreinte_attendue is not None and empreinte != empreinte_attendue:
        raise SystemExit(f"empreinte de {version.nom} différente de l'attendue :\n{empreinte}\n{empreinte_attendue}")
    budget = Budget(RESULTATS / (budget_tag or tag), plafonds, reserves)
    if hasattr(version, "chauffer") and getattr(version, "chauffe", None) is None:
        budget.ajouter_hors_tours(f"chauffe {version.nom}", version.chauffer())

    sortie = dossier / f"{version.nom}__{banc}.jsonl"
    existants = read_jsonl(sortie)
    faites = complete_conversations(existants, items)
    voulues = set(limite) if limite else {it["id"] for it in items}
    todo = [it for it in items if it["id"] in voulues and it["id"] not in faites]
    rejouees = {it["id"] for it in todo}
    gardes = [r for r in existants if r["id"] not in rejouees]
    if len(gardes) < len(existants):
        sortie.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in gardes))
    fournisseurs = {fournisseur(m) for m in version.modeles}
    log(f"[{version.nom} x {banc}] {len(todo)} conversations à jouer ({len(faites)} déjà faites)")

    arret, joues, erreurs, cout_run, facture_run = None, 0, 0, 0.0, 0.0
    run_tours: list[dict] = []
    t0 = time.time()
    verrou = threading.Lock()
    with open(sortie, "a") as fh, ThreadPoolExecutor(max_workers=version.fils) as pool:
        en_cours = set()
        file = list(todo)

        def soumettre():
            nonlocal arret
            while file and len(en_cours) < version.fils and arret is None:
                # Tant qu'aucune conversation n'a donné son coût, une seule à la fois : le garde ne sait pas
                # encore combien réserver pour celles en vol.
                if en_cours and not budget.cout_connu(fournisseurs):
                    break
                raison = budget.peut_jouer(fournisseurs, en_vol=len(en_cours))
                if raison:
                    arret = raison
                    break
                it = file.pop(0)
                en_cours.add(pool.submit(_jouer_conversation, version, it, banc))

        soumettre()
        while en_cours:
            fait = next(as_completed(en_cours))
            en_cours.discard(fait)
            tours = fait.result()
            par_f: dict[str, float] = {}
            non_mesures = 0
            for rec in tours:
                fh.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
                pf, nm = _par_fournisseur(version, rec)
                non_mesures += nm
                for f, v in pf.items():
                    par_f[f] = par_f.get(f, 0.0) + v
                with verrou:
                    joues += 1
                    erreurs += bool(rec["error"])
                    cout_run += rec["cout_usd"]
                    facture_run += rec.get("cout_facture_usd") or 0.0
                log(f"  {'ERR' if rec['error'] else 'ok '} {rec['id']}.{rec['turn']} {rec['latency_s']}s "
                    f"{len(rec['answer'])}c fiches={len(rec['sources'])} {rec['cout_usd']:.4f}$")
            fh.flush()
            budget.ajouter_conversation(par_f, non_mesures)
            run_tours.extend(tours)
            # Règle de Matteo 13779 (29/10) : après la 1re conversation jouée, les artefacts lus existent et ne sont pas
            # vides ; sinon arrêt du banc (`src/eval/multiversion/artefacts.py`).
            if controle_artefacts and arret is None and len(run_tours) == len(tours):
                from src.eval.multiversion.artefacts import manques_lanceur
                m = manques_lanceur(tours, trace_v2=version.nom.startswith("v2"))
                arret = f"contrôle d'artefacts après la 1re conversation (13779) : {m}" if m else None
                log(arret or "contrôle d'artefacts après la 1re conversation (13779) : complet")
            # Arrêt propre à une version (v2 : pannes, garantie rouge ; CONTRAT-etape3 section 9).
            if arret is None and hasattr(version, "arret"):
                arret = version.arret(run_tours)
            soumettre()

    stats = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "version": version.nom,
             "banc": banc, "banc_sha256": sha, **code, "empreinte": empreinte, "tours_joues": joues,
             "erreurs": erreurs, "cout_usd": round(cout_run, 4), "secondes": round(time.time() - t0),
             **({"cout_facture_usd": round(facture_run, 6), "garde": "facture"}
                if getattr(version, "GARDE_FACTUREE", False) else {}),
             "arret": arret, "restantes": len(file) if arret else 0, "fichier": sortie.name}
    if est_v2(version.nom):
        # Amendement v1.1 du CONTRAT-etape4 : latence brute du run et vitesse de l'API, publiées ensemble.
        ok = [t for t in run_tours if not t.get("error")]
        lat = sorted(t["latency_s"] for t in ok)
        stats |= {"latence_mediane": statistics.median(lat) if lat else None,
                  "latence_p90": lat[math.ceil(0.9 * len(lat)) - 1] if lat else None,   # rang le plus proche (export._p90)
                  **vitesse_sortie(ok)}
    budget.journal(stats)
    log(json.dumps(stats, ensure_ascii=False))
    return stats
