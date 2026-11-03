"""Éclaireur du prototype A (ordre 2026-11-02-1500) : 12 questions x 3 bras chez Scaleway, en série, en alternance.

Règle écrite avant le banc : `docs/un_coup/REGLE-eclaireur.md`. Aucun lancement sans go de Matteo relayé par Jarvis.

Bras, tous construits sur le MÊME pipeline de prod (`src/api/v2.py`, `demarrer()` puis `fabriquer()`), donc mêmes
empreintes, même client, même filtre, même date :
- `prod` : la v2t telle qu'elle est servie (réécriture comprise) ;
- `a1` : prototype A, rédaction avec réflexion ;
- `a2` : prototype A, rédaction sans réflexion (`reasoning_effort: "none"`).
Ordre des bras tourné d'une question à l'autre (prod, a1, a2 ; puis a1, a2, prod ; ...), pour que l'heure ne favorise
aucun bras.

Gardes :
- plafond en USD sur le coût facturé mesuré (`comptage.cout_facture`) : avant chaque tour, la dépense plus le tour le
  plus cher déjà vu (au moins RESERVE_USD) doit tenir sous le plafond, sinon arrêt ;
- contrôle d'artefacts (règle de Matteo 13779) après le premier tour de CHAQUE bras : un champ attendu manque, arrêt ;
- deux tours en panne : arrêt.

Journal, une ligne par tour (`tours.jsonl`) : la réponse affichée, le texte avant désignation (avec les [[id]]),
`etat.valeurs`, `etat.ids_rendus`, les messages de l'élève (pour le filtre B appliqué hors ligne), chaque appel au
cerveau (rôle, début, durée, jetons, réflexion, premier octet, premier texte, fournisseur), la durée du tour, le premier
mot possible, le coût facturé, la trace complète.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
import traceback
from pathlib import Path
from typing import Callable

BRAS = ("prod", "a1", "a2")
QUESTIONS = ["V-INF-01.0", "V-SAN-03.0", "V-INF-17.0", "V-INF-08.0", "V-MAT-15.0", "V-SAN-07.0", "V-INF-20.0",
             "V-INF-06.0", "V-SAN-20.0", "V-MAT-14.0", "V-INF-05.0", "V-MAT-09.0"]
PLAFOND_USD = 6.0
# Réserve du premier tour, avant tout coût mesuré : au-dessus du tour le plus cher de l'éclaireur L2 chez Scaleway
# (0,152 USD en moyenne, étude du 02/11 section 5 ; le rejeu du fil rouge du 02/11 a coûté 0,187 USD).
RESERVE_USD = 0.40
PANNES_MAX = 2
DATE_FIGEE = "2026-10-13"     # celle du rejeu du fil rouge du 02/11 (`_orientai-ref/seance-moteur-2026-11-02`)
RACINE = Path(__file__).resolve().parents[2]
BASE_V2T = RACINE / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"
ENV = Path.home() / "projets/OrientIA/.env"
CLES = ("MISTRAL_API_KEY", "SCALEWAY_API_KEY")


def ordre(k: int, noms: tuple[str, ...] = BRAS) -> list[str]:
    """Bras de la k-ième question, tournés d'un cran à chaque question."""
    return [noms[(k + i) % len(noms)] for i in range(len(noms))]


def questions() -> list[dict]:
    """Les 12 questions, lues dans le banc vertical dont le lanceur vérifie l'empreinte (`charger_banc`)."""
    from src.eval.multiversion.lanceur import charger_banc
    items, _ = charger_banc("vertical")
    par_id = {it["id"]: it for it in items}
    out = []
    for q in QUESTIONS:
        iid, tour = q.rsplit(".", 1)
        out.append({"id": q, "question": par_id[iid]["turns"][int(tour)]})
    return out


# ── un tour ──

def appels_du_tour(trace: dict, fournisseurs: list[dict]) -> tuple[list[dict], bool]:
    """Chaque appel abouti de la trace, apparié dans l'ordre à l'entrée aboutie du journal du client (jetons, premier
    octet, premier texte, fournisseur). Rend (appels, appariement sûr) ; un écart de longueur n'apparie rien."""
    trace_appels = trace.get("appels_modele") or []
    aboutis = [f for f in fournisseurs if "echec" not in f]
    if len(aboutis) != len(trace_appels):
        return [dict(a) for a in trace_appels], False
    return [{**a, **{k: v for k, v in f.items() if k != "secondes"}, "secondes_client": f.get("secondes")}
            for a, f in zip(trace_appels, aboutis)], True


def premier_mot(bras: str, appels: list[dict], latence: float) -> float | None:
    """Premier mot que l'élève pourrait lire. Prod : la réponse part entière à la fin du tour (rejeu du fil rouge du
    02/11, une seule trame `token`), donc la durée du tour. A : début de l'appel qui a écrit le texte final, plus
    l'arrivée de son premier texte ; None si ce temps n'est pas mesuré (appel servi sans flux, par exemple)."""
    if bras == "prod":
        return latence
    if not appels or appels[-1].get("debut_s") is None or appels[-1].get("premier_texte_s") is None:
        return None
    return round(appels[-1]["debut_s"] + appels[-1]["premier_texte_s"], 2)


def jouer_tour(client, pipeline, bras: str, q: dict, rang: int, etat=None) -> dict:
    """`etat` : celui de la conversation en cours (ordre 2026-11-03-1116, un tour 2 se joue avec l'historique de son tour 1) ;
    None : une conversation neuve."""
    from src.eval.multiversion.comptage import cout_facture
    from src.v2.pipeline import EtatConversation
    releve = client.nouveau_releve()
    etat = EtatConversation() if etat is None else etat
    historique = list(etat.historique)
    t0 = time.time()
    r, erreur, trace_panne = None, None, None
    try:
        r = pipeline.repondre(q["question"], etat)
    except Exception as e:  # noqa: BLE001 - une panne est gardée et comptée, le garde décide de l'arrêt
        erreur = f"{type(e).__name__}: {e}\n{traceback.format_exc()[-800:]}"
        trace_panne = getattr(e, "trace", None)      # PanneModele porte la trace du tour (lot C, section 1.1)
    latence = round(time.time() - t0, 2)
    trace = (r or {}).get("trace") or trace_panne or {}
    appels, sur = appels_du_tour(trace, list(getattr(releve, "fournisseurs", []) or []))
    return {"id": q["id"], "bras": bras, "rang": rang, "question": q["question"], "history": historique,
            "messages_eleve": list(etat.messages_eleve), "erreur": erreur,
            "reponse": (r or {}).get("reponse") or "", "reponse_citee": trace.get("reponse_citee"),
            "reponse_designee": trace.get("reponse_designee"), "valeurs": list(etat.valeurs),
            "ids_rendus": list(etat.ids_rendus), "ids_lus": list(etat.ids_lus), "latence_s": latence,
            "premier_mot_s": premier_mot(bras, appels, latence) if r else None, "appels": appels,
            "appariement_sur": sur, "usage": releve.par_modele(), "cout_facture_usd": cout_facture(releve),
            "fournisseurs": list(getattr(releve, "fournisseurs", []) or []), "trace": trace}


# ── artefacts (règle 13779) ──

def manques(t: dict) -> list[str]:
    """Ce qui manque à un tour pour la lecture du rapport et le filtre B ; vide : complet."""
    out = []
    if t.get("erreur"):
        return [f"tour en panne : {t['erreur'][:200]}"]
    for k in ("reponse", "reponse_designee", "messages_eleve", "appels"):
        if not t.get(k) or (isinstance(t[k], str) and not t[k].strip()):
            out.append(f"{k} vide")
    for k in ("valeurs", "ids_rendus"):
        if not isinstance(t.get(k), list):
            out.append(f"{k} absent")
    if t.get("cout_facture_usd") is None:
        out.append("cout_facture_usd absent")
    if not t.get("appariement_sur"):
        out.append("appels de la trace non appariés au journal du client")
    for a in t.get("appels") or []:
        for k in ("entree", "sortie", "fournisseur"):
            if a.get(k) is None:
                out.append(f"appel sans {k}")
                break
    if t.get("bras") != "prod":
        if not (t.get("trace") or {}).get("un_coup"):
            out.append("trace.un_coup absente")
        if any(a.get("role") is None for a in t.get("appels") or []):
            out.append("appel sans rôle")
        appels = t.get("appels") or []
        # `premier_octet_s` : le dernier appel est passé par le transport en flux, qui mesure aussi le premier texte.
        if t.get("premier_mot_s") is None and (all(a.get("fournisseur") == "scaleway" for a in appels)
                                               or (appels and appels[-1].get("premier_octet_s") is not None)):
            out.append("premier mot non mesuré alors que tout est servi en flux")
    return out


# ── le banc ──

class Garde:
    def __init__(self, plafond: float, reserve: float = RESERVE_USD):
        self.plafond, self.reserve = plafond, reserve
        self.depense, self.max_tour = 0.0, 0.0

    def raison(self) -> str | None:
        prevu = self.depense + max(self.max_tour, self.reserve)
        if prevu > self.plafond:
            return (f"plafond : {self.depense:.4f} USD dépensés + {max(self.max_tour, self.reserve):.4f} pour le tour "
                    f"suivant > {self.plafond:.2f}")
        return None

    def ajouter(self, cout: float | None) -> None:
        c = cout if cout is not None else self.reserve       # un tour au coût inconnu compte la réserve
        self.depense += c
        self.max_tour = max(self.max_tour, c)


def jouer(client, bras: dict, qs: list[dict], dossier: Path, plafond: float = PLAFOND_USD,
          log: Callable[[str], None] = print, entete: dict | None = None, noms: tuple[str, ...] = BRAS,
          cout_garde: Callable[[dict], float | None] | None = None,
          arret_externe: Callable[[], str | None] | None = None, controle: Callable[[dict], list[str]] | None = None,
          controle_chaque_tour: Callable[[dict], list[str]] | None = None, etats=None) -> dict:
    """Joue les tours en série ; reprend un journal existant (tours déjà joués sautés). `cout_garde` : le coût d'un tour
    pour la garde (défaut : le coût facturé) ; `arret_externe` : relu après chaque tour, une raison arrête le banc.
    Ordre 2026-11-03-1116 : `q["bras"]` restreint les bras d'une question ; `controle` remplace `manques` au premier tour
    d'un bras ; `controle_chaque_tour` arrête le banc au tour même ; `etats` (`.lire(q, bras)`, `.garder(q, bras, etat)`) porte
    les conversations. Un tour court-circuité par le filtre n'a aucun appel : le contrôle attend le tour suivant du bras."""
    verifier_premier = controle or manques
    cout = cout_garde or (lambda t: t.get("cout_facture_usd"))
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / "tours.jsonl"
    faits = {(t["id"], t["bras"]) for t in map(json.loads, chemin.read_text().splitlines())} if chemin.exists() else set()
    garde = Garde(plafond)
    if chemin.exists():
        for t in map(json.loads, chemin.read_text().splitlines()):
            garde.ajouter(cout(t))
    depense_avant = round(garde.depense, 6)
    controles = {b for b in noms if any(k[1] == b for k in faits)}
    arret, pannes, joues = None, 0, 0
    with open(chemin, "a") as fh:
        for k, q in enumerate(qs):
            noms_q = tuple(q.get("bras") or noms)
            for b in ordre(k, noms_q):
                if (q["id"], b) in faits:
                    continue
                arret = garde.raison()
                if arret:
                    break
                rang = k * len(noms) + ordre(k, noms_q).index(b)
                if etats is None:
                    t = jouer_tour(client, bras[b], b, q, rang=rang)
                else:
                    etat = etats.lire(q, b)
                    t = jouer_tour(client, bras[b], b, q, rang=rang, etat=etat)
                fh.write(json.dumps(t, ensure_ascii=False, default=str) + "\n")
                fh.flush()
                if etats is not None:      # après le journal : un tour payé n'est jamais perdu
                    etats.garder(q, b, etat)
                joues += 1
                garde.ajouter(cout(t))
                # Une réponse vide est un échec à chaque tour, pas seulement au premier (V-INF-20.0 l4 du 02/11, B383).
                pannes += bool(t["erreur"]) or t.get("reponse") == ""
                log(f"  {'ERR' if t['erreur'] else 'ok '} {q['id']} {b:4} {t['latence_s']:6.1f} s, premier mot "
                    f"{t['premier_mot_s']} s, {t['cout_facture_usd']} USD, cumul {garde.depense:.4f}")
                if b not in controles and not (t.get("trace") or {}).get("court_circuit"):
                    controles.add(b)
                    m = verifier_premier(t)
                    log(f"  contrôle d'artefacts du 1er tour de {b} (13779) : {m or 'complet'}")
                    if m:
                        arret = f"artefacts du 1er tour de {b} : {m}"
                        break
                m = controle_chaque_tour(t) if controle_chaque_tour else []
                if m:
                    arret = f"contrôle du tour {q['id']} {b} : {m}"
                    log(f"  {arret}")
                    break
                arret = arret_externe() if arret_externe else None
                if arret:
                    break
                if pannes >= PANNES_MAX:
                    arret = f"{pannes} tours en panne"
                    break
            if arret:
                break
    bilan = {**(entete or {}), "tours_deja_faits": len(faits), "depense_avant_usd": depense_avant, "tours_joues": joues,
             "depense_usd": round(garde.depense, 6), "plafond_usd": plafond,
             "arret": arret, "pannes": pannes, "fin": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    with open(dossier / "runs.jsonl", "a") as fh:
        fh.write(json.dumps(bilan, ensure_ascii=False) + "\n")
    log(json.dumps(bilan, ensure_ascii=False))
    return bilan


def _cles() -> None:
    """Les deux clés seules, lues dans le processus (jamais `.env` sourcé dans un shell, CLAUDE.md du dépôt, 6)."""
    for ligne in ENV.read_text().splitlines():
        if "=" in ligne and not ligne.startswith("#"):
            k, v = ligne.strip().split("=", 1)
            if k in CLES:
                os.environ[k] = v.strip('"')


def construire():
    """Service de prod v2t chez Scaleway, puis les trois bras sur le même pipeline. Refuse tout écart d'empreinte."""
    os.environ.update(ORIENTIA_V2_VERSION="v2t", ORIENTIA_CERVEAU="scaleway", ORIENTIA_BASE_C_PATH=str(BASE_V2T),
                      ORIENTIA_DATE_FIGEE=DATE_FIGEE)
    for k in ("ORIENTIA_SABOTAGE_V2", "ORIENTIA_SABOTAGE_CERVEAU", "ORIENTIA_SABOTAGE_UN_COUP"):
        if os.environ.get(k):
            raise SystemExit(f"{k} est posée : aucun levier de test pendant un banc")
    from src.api import v2 as sv
    from src.un_coup.pipeline import PipelineUnCoup
    service = sv.demarrer()
    if service.cerveau["actif"] != "scaleway":
        raise SystemExit(f"cerveau servi par {service.cerveau['actif']} : {service.cerveau['anomalie']}")
    if service.empreinte["src_v2_sha"] != sv.ATTENDU_V2T["src_v2_sha"]:
        raise SystemExit(f"src_v2_sha {service.empreinte['src_v2_sha']} : ce n'est pas la v2t")
    client, base = service.fabriquer()
    bras = {"prod": base, "a1": PipelineUnCoup.depuis(base, effort_redaction=None),
            "a2": PipelineUnCoup.depuis(base, effort_redaction="none")}
    return service, client, bras


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tag", required=True, help="dossier sous results/un_coup/")
    p.add_argument("--plafond", type=float, default=PLAFOND_USD)
    p.add_argument("--questions", default="", help="ids séparés par des virgules (défaut : les 12)")
    a = p.parse_args(argv)
    _cles()
    service, client, bras = construire()
    qs = questions()
    if a.questions:
        voulues = a.questions.split(",")
        qs = [q for q in qs if q["id"] in voulues]
    from src.un_coup import pipeline as uc
    from src.eval.battery.runner import code_state
    entete = {"tag": a.tag, "code": code_state(), "empreinte": service.empreinte, "cerveau": service.cerveau, "date_figee": DATE_FIGEE,
              "note_plan": uc.NOTE_PLAN, "note_redaction": uc.consigne(uc.NOTE_REDACTION),
              "note_fin": uc.consigne(uc.NOTE_FIN), "lecture": {"groupe_max": uc.LECTURE_GROUPE_MAX,
                                                                "liste_courte_max": uc.LISTE_COURTE_MAX,
                                                                "tour_max": uc.LECTURE_TOUR_MAX}}
    print(f"src_v2_sha {service.empreinte['src_v2_sha']}, base {service.empreinte['base_sha_fichier']}, cerveau "
          f"{service.cerveau['actif']} ; {len(qs)} questions x {len(BRAS)} bras, plafond {a.plafond} USD")
    bilan = jouer(client, bras, qs, RACINE / "results/un_coup" / a.tag, a.plafond, entete=entete)
    return 0 if not bilan["arret"] else 1


def medianes(tours: list[dict], cle: str) -> dict:
    """Médiane d'un champ par bras, sur les tours sans panne où il est mesuré."""
    out = {}
    for b in BRAS:
        v = [t[cle] for t in tours if t["bras"] == b and not t.get("erreur") and t.get(cle) is not None]
        out[b] = round(statistics.median(v), 2) if v else None
    return out


if __name__ == "__main__":
    raise SystemExit(main())
