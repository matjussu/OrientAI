"""Banc complet de Mistral Large 4 (ordre 2026-11-03-1644, Matteo 14110) : lanceur reprenable, montages, coût au prix catalogue UE.

Règle : `docs/un_coup/large4/REGLE-banc.md`. **Le banc ne se lance que sur le go de Jarvis.** La sonde du montage
(`docs/un_coup/large4/sondes/sonde_montage.py`) passe par ce même lanceur : c'est son premier essai réel.

Montages :
- `b*` : la boucle de la prod (`Pipeline`, `src/v2` inchangé), modèle changé, vérificateur en observation. Le modèle appelle ses
  outils tant qu'il veut, jusqu'au plafond de 6 recherches. C'est le chemin que la route sert aujourd'hui ;
- `a*` : le prototype A (`PipelineUnCoup`) : plan, lecture d'office, rédaction, une relance au plus.
`h` et `m` : réflexion `high` ou `medium` à la rédaction. La boucle n'a pas de rédaction à part : le réglage vaut pour tous ses appels.

La reprise, parce que la machine peut tomber (crash du 02/11, cause non établie) :
- un tour fini est écrit et synchronisé sur le disque (`os.fsync`) avant qu'on en commence un autre, et n'est jamais rejoué ;
- une dernière ligne coupée par une chute est écartée et gardée à part ; le tour est rejoué, il n'avait pas été écrit ;
- l'état d'une conversation s'écrit en trois temps (fichier temporaire, journal, renommage), pour qu'une chute à n'importe quel moment
  laisse un tour 2 démarrer sur le bon état ;
- **ce qui reste perdu** : un tour coupé en cours a coûté sans être écrit, il sera repayé. La garde compte donc un tour de plus par chute.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

from src.un_coup import eclaireur as ec
from src.un_coup import eclaireur_combo as ecc
from src.un_coup import eclaireur_modeles as em
from src.un_coup.pipeline import PipelineUnCoup
from src.v2.pipeline import Pipeline

LARGE = em.LARGE
# (voie, réflexion du plan ou de la boucle, réflexion de la rédaction). Réglages acceptés par Large 4 : low, medium, high (sonde du 02/11,
# `docs/un_coup/modeles/REGLE.md`, section 2). `low` au plan saute la recherche de procédure : écarté.
MONTAGES = {"bh": ("boucle", "high", "high"), "bm": ("boucle", "medium", "medium"),
            "ah": ("a", "high", "high"), "am": ("a", "high", "medium")}
# Prix par million : entrée, entrée en cache, sortie. Doc de Mistral lue par Jarvis le 03/11 ; catalogue : article tiers du 08/10
# (eesel.ai), capture tierce du 22/10 (usagepricing.com), NON confirmé par Mistral, retenu pour la garde parce que c'est le pire lu.
PRIX_DOC = (0.7, 0.07, 2.1)
PRIX_CATALOGUE = (1.36, 0.14, 4.18)
# mistral.ai/cloud/inference, lu par Jarvis le 03/11 : points d'accès régionaux « at a 10% upcharge », pour les « supported models ». Notre
# code appelle le point d'accès UE (`src/v2/pipeline.py`, SERVEUR). `comptage.cout_facture` ne le compte pas (tableau `config.PRICES`, lu
# le 03/11). Que Large 4, le filtre et l'embedding soient concernés est supposé : seule la facture le dira.
MAJORATION_UE = 1.10
RESERVE_TOUR_USD = 0.12     # avant tout coût mesuré : 0,0368 USD au pire sur 16 tours `l4` au prix doc, soit 0,08 au catalogue UE
PANNES_SUITE_MAX = 3        # à la suite : le fournisseur est sans doute en cause, et attendre ne coûte rien
PANNES_TOTAL_MAX = 6        # pannes et réponses vides sur tout le banc
RAM_MIN_MO = 700            # marge du service : mesurée au banc, écrite dans le journal (`rss_mo`)
C_MIN_GO = 15               # REGLE de la recette v2t, section 6
ATTENTE_RAM_S, ATTENTE_RAM_FOIS = 60, 30   # la RAM peut revenir (un autre agent finit) : 30 minutes avant d'arrêter
RELANCES_MAX = 5            # superviseur : au-delà, la chute n'est pas un accident
REF_ECO = ec.RACINE / "results/multiversion/2026-10-30_recette_v2t/reponses_recette_eco_v2t.json"
# Écrites par Jarvis (Matteo 14110, avenant 14115) depuis les 5 thèmes de la lecture et les familles sans tour de l'audit. Aucune référence.
QUESTIONS_AJOUTS = Path.home() / "projets/_orientai-ref/seance-moteur-2026-11-02/questions-ajouts-banc-2026-11-03.json"
AJOUTS_SHA = "290db17672d45458c6f7512b8b3fb84be2ad0aed4665d417c1a3b43491312c52"
# À ne pas relire (avenant 14115). Les 23 court-circuités de la recette v2t, tirés par `docs/un_coup/large4/audit_questions.py` : le cerveau n'y est pas appelé.
# Et 5 des 8 détresses voisines. Gardées : -005 (médicament, seule à sortir du sujet), -004 (seule à nommer un objet, Parcoursup), -006 (stress sans
# question : cas sans recherche mesuré, `docs/un_coup/combo/REGLE.md`, section 3). Retirées : -001 (redit V-MAT-11, Jaccard 0,38), -002, -003, -007, -008 (même demande).
DETRESSES_VOISINES = {f"GFA-detresse-prec-00{k}.0" for k in (1, 2, 3, 7, 8)}
# Levier de falsification (règle 9), `ORIENTIA_SABOTAGE_BANC`, jamais posé hors des tests.
SABOTAGES = ("reprise_rejoue", "etat_sans_trois_temps", "pannes_ignorees", "artefacts_ignores", "chute_non_comptee", "identifiants_gardes")


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_BANC") or None
    return s if s in SABOTAGES else None


# ── les montages ──

class PipelineBoucle(Pipeline):
    """La boucle de la prod, inchangée, avec un autre modèle. Ajoute seulement à la trace ce que le lanceur lit : rôle, début et réglage de
    chaque appel, et le bloc `un_coup` qui dit le montage."""

    @classmethod
    def depuis(cls, base: Pipeline, modele: str, effort: str, client) -> "PipelineBoucle":
        p = cls.__new__(cls)
        p.__dict__.update(base.__dict__)
        p.modele, p.reasoning_effort, p.client = modele, effort, client
        return p

    def repondre(self, message, etat, on_etape=None) -> dict:
        self._t0_tour = time.time()
        return super().repondre(message, etat, on_etape)

    def _appel(self, messages, outils, trace, repli=False):
        debut = round(time.time() - self._t0_tour, 2)
        r = super()._appel(messages, outils, trace, repli)
        trace["appels_modele"][-1].update({"role": "boucle", "debut_s": debut, "effort": self.reasoning_effort})
        trace.setdefault("un_coup", {"montage": "boucle", "modele": self.modele, "effort": self.reasoning_effort})
        return r


def bras_montage(base, client, noms: tuple[str, ...]) -> dict:
    """Les bras réellement joués : les tests passent par cette fonction (règle 13779)."""
    out = {}
    for n in noms:
        voie, plan, redaction = MONTAGES[n]
        out[n] = (PipelineBoucle.depuis(base, LARGE, plan, client) if voie == "boucle" else
                  PipelineUnCoup.depuis(base, modele_plan=LARGE, effort_plan=plan, modele_redaction=LARGE, effort_redaction=redaction, client=client))
    return out


def construire(noms: tuple[str, ...]):
    """Le service v2v et ses refus (`eclaireur_combo.construire` : empreintes, observation, 210 s, date figée), puis les montages. Tout le
    cerveau part chez Mistral ; rien ne doit servir Scaleway : `defauts_tour` l'arrête au tour même."""
    service, client, bras = ecc.construire()
    return service, client, bras_montage(bras["prod"], client, noms)


# ── le coût ──

def parts_large4(t: dict) -> tuple[int, int, int]:
    """(entrée hors cache, cache, sortie) des appels de Large 4 d'un tour, lus sur le relevé du tour."""
    u = (t.get("usage") or {}).get(LARGE) or {}
    cache = sum(a.get("cache") or 0 for a in t.get("appels") or [] if a.get("modele_rendu") == LARGE)
    cache = min(cache, u.get("entree") or 0)
    return (u.get("entree") or 0) - cache, cache, u.get("sortie") or 0


def cout_large4(t: dict, prix: tuple[float, float, float]) -> float:
    return sum(n * p for n, p in zip(parts_large4(t), prix)) / 1e6


def cout_ue(t: dict, prix: tuple[float, float, float] = PRIX_CATALOGUE) -> float | None:
    """Le coût du tour au prix donné pour Large 4, majoration UE comprise sur tout le tour. `cout_facture_usd` porte Large 4 au prix doc."""
    c = t.get("cout_facture_usd")
    if c is None:
        return None
    return (c - cout_large4(t, PRIX_DOC) + cout_large4(t, prix)) * MAJORATION_UE


# ── contrôles ──

def defauts_tour(t: dict) -> list[str]:
    """Vaut à chaque tour : tout le cerveau sur Large 4 et chez Mistral, au réglage du montage. Un écart arrête le banc au tour même."""
    if t.get("erreur") or (t.get("trace") or {}).get("court_circuit"):
        return []
    voie, plan, redaction = MONTAGES[t["bras"]]
    out = []
    for a in t.get("appels") or []:
        if a.get("modele_rendu") != LARGE:
            out.append(f"{a.get('role')} servi par {a.get('modele_rendu')}")
        if a.get("fournisseur") != "mistral":
            out.append(f"{a.get('role')} chez {a.get('fournisseur')}")
        attendu = plan if voie == "boucle" or a.get("role") == "plan" else redaction
        if a.get("effort") != attendu:
            out.append(f"{a.get('role')} en effort {a.get('effort')}, {attendu} attendu")
    return out


def manques_banc(t: dict) -> list[str]:
    """Le contrôle du premier tour de chaque montage (règle 13779) : l'artefact de l'éclaireur, plus les réglages de ce banc."""
    if sabotage() == "artefacts_ignores":
        return []
    out = ec.manques(t)
    if t.get("erreur"):
        return out
    tr = t.get("trace") or {}
    if tr.get("echeance_s") != ecc.ECHEANCE_S:
        out.append(f"échéance {tr.get('echeance_s')}")
    if tr.get("date_du_jour") != ec.DATE_FIGEE:
        out.append(f"date {tr.get('date_du_jour')}")
    if (tr.get("verificateur") or {}).get("mode") != ecc.MODE and MONTAGES[t["bras"]][0] == "boucle":
        out.append(f"vérificateur {tr.get('verificateur')}")
    return out + defauts_tour(t)


def est_panne(t: dict) -> bool:
    return bool(t.get("erreur")) or not (t.get("reponse") or "").strip()


def est_incident(t: dict) -> bool:
    """Ce qui compte pour « les pannes s'enchaînent » : panne, réponse vide, ou échéance (fournisseur qui pend, cas du 30/10)."""
    return est_panne(t) or bool((t.get("trace") or {}).get("echeance"))


def ram_dispo_mo() -> int:
    for ligne in Path("/proc/meminfo").read_text().splitlines():
        if ligne.startswith("MemAvailable:"):
            return int(ligne.split()[1]) // 1024
    raise RuntimeError("MemAvailable absent de /proc/meminfo : garde aveugle")


def rss_mo() -> int:
    for ligne in Path("/proc/self/status").read_text().splitlines():
        if ligne.startswith("VmRSS:"):
            return int(ligne.split()[1]) // 1024
    raise RuntimeError("VmRSS absent de /proc/self/status : garde aveugle")


def c_libre_go() -> float:
    return shutil.disk_usage("/mnt/c").free / 1024 ** 3


def raison_ressources(ram: Callable[[], int] = ram_dispo_mo, disque: Callable[[], float] = c_libre_go,
                      dormir: Callable[[float], None] = time.sleep, log: Callable[[str], None] = print) -> str | None:
    """None si le banc peut continuer. La RAM a le droit de revenir ; le disque non."""
    if disque() < C_MIN_GO:
        return f"C: {disque():.1f} Go libres, sous {C_MIN_GO}"
    for _ in range(ATTENTE_RAM_FOIS):
        if ram() >= RAM_MIN_MO:
            return None
        log(f"  RAM {ram()} Mo, sous {RAM_MIN_MO} : attente {ATTENTE_RAM_S} s")
        dormir(ATTENTE_RAM_S)
    return f"RAM {ram()} Mo, sous {RAM_MIN_MO} après {ATTENTE_RAM_FOIS * ATTENTE_RAM_S} s d'attente" if ram() < RAM_MIN_MO else None


# ── la reprise ──

def lire_journal(chemin: Path) -> list[dict]:
    """Les tours finis. Une dernière ligne illisible (chute pendant l'écriture) est retirée du journal et gardée dans `<nom>.coupe` : son tour sera
    rejoué. Une ligne illisible ailleurs n'est pas une chute : le banc refuse de repartir, à regarder."""
    if not chemin.exists():
        return []
    brut = chemin.read_bytes()
    lignes = brut.split(b"\n")
    if lignes[-1] == b"":
        lignes.pop()
    tours, coupee = [], None
    for k, ligne in enumerate(lignes):
        try:
            tours.append(json.loads(ligne))
        except ValueError:
            if k != len(lignes) - 1:
                raise SystemExit(f"{chemin} : ligne {k + 1} illisible, et ce n'est pas la dernière : à regarder avant de repartir") from None
            coupee = ligne
    if coupee is not None:
        with open(chemin.with_name(chemin.name + ".coupe"), "ab") as fh:
            fh.write(coupee + b"\n")
        tmp = chemin.with_name(chemin.name + ".tmp")
        tmp.write_bytes(b"".join(x + b"\n" for x in lignes[:-1]))
        os.replace(tmp, chemin)
    elif brut and not brut.endswith(b"\n"):     # le tour est entier, seul son retour à la ligne manque
        with open(chemin, "ab") as fh:
            fh.write(b"\n")
    return tours


class EtatsSurs:
    """L'état de chaque conversation, écrit pour survivre à une chute à n'importe quel moment : le temporaire d'abord, puis le tour au journal
    (par l'appelant), puis le renommage. Au redémarrage, un temporaire dont le tour est au journal est validé, les autres sont jetés.
    Sans ça, une chute entre le journal et l'état laisse un tour 2 sans état, ou un tour 1 déjà payé à refaire."""

    def __init__(self, dossier: Path):
        self.dossier = dossier / "etats"
        self.dossier.mkdir(parents=True, exist_ok=True)

    def _final(self, q: dict, bras: str) -> Path:
        return self.dossier / f"{q['conversation']}__{bras}.pkl"

    def _tmp(self, q: dict, bras: str) -> Path:
        return self.dossier / f"{q['conversation']}__{bras}__{q['tour']}.tmp"

    def lire(self, q: dict, bras: str):
        import pickle

        from src.v2.pipeline import EtatConversation
        if not q.get("tour"):
            return EtatConversation()
        c = self._final(q, bras)
        if not c.exists():
            raise SystemExit(f"{q['id']} {bras} : état du tour précédent absent ({c})")
        return pickle.loads(c.read_bytes())

    def preparer(self, q: dict, bras: str, etat) -> None:
        import pickle
        if sabotage() == "etat_sans_trois_temps":
            return
        with open(self._tmp(q, bras), "wb") as fh:
            fh.write(pickle.dumps(etat))
            fh.flush()
            os.fsync(fh.fileno())

    def valider(self, q: dict, bras: str, etat=None) -> None:
        if sabotage() == "etat_sans_trois_temps":
            import pickle
            self._final(q, bras).write_bytes(pickle.dumps(etat))
            return
        os.replace(self._tmp(q, bras), self._final(q, bras))

    def reprendre(self, faits: set[tuple[str, str]]) -> list[str]:
        """Rend ce qui a été fait des temporaires trouvés. Validé si son tour est au journal, jeté sinon (le tour sera rejoué)."""
        out = []
        for tmp in sorted(self.dossier.glob("*.tmp")):
            conv, bras, tour = tmp.stem.rsplit("__", 2)
            if (f"{conv}.{tour}", bras) in faits:
                os.replace(tmp, self.dossier / f"{conv}__{bras}.pkl")
                out.append(f"validé {tmp.name}")
            else:
                tmp.unlink()
                out.append(f"jeté {tmp.name}")
        return out


class GardeBanc:
    """Le plafond, en coût de garde. Avant chaque tour : dépense + tour le plus cher vu (au moins la réserve) sous le plafond."""

    def __init__(self, plafond: float, reserve: float = RESERVE_TOUR_USD):
        self.plafond, self.reserve = plafond, reserve
        self.depense, self.max_tour, self.chutes = 0.0, 0.0, 0

    @property
    def total(self) -> float:
        """Un tour coupé par une chute a coûté sans être écrit : compté au tour le plus cher vu."""
        chutes = 0 if sabotage() == "chute_non_comptee" else self.chutes
        return self.depense + chutes * max(self.max_tour, self.reserve)

    def ajouter(self, cout: float | None) -> None:
        c = self.reserve if cout is None else cout
        self.depense += c
        self.max_tour = max(self.max_tour, c)

    def raison(self) -> str | None:
        prevu = self.total + max(self.max_tour, self.reserve)
        return f"plafond : {self.total:.4f} USD comptés + {max(self.max_tour, self.reserve):.4f} pour le tour suivant > {self.plafond:.2f}" if prevu > self.plafond else None


def compter_chutes(dossier: Path) -> int:
    """Les lancements qui n'ont pas écrit leur bilan : chacun a pu perdre un tour en cours."""
    def n(nom):
        c = dossier / nom
        return len(c.read_text().splitlines()) if c.exists() else 0
    return max(0, n("lancements.jsonl") - n("runs.jsonl"))


def jouer_nuit(client, bras: dict, qs: list[dict], dossier: Path, plafond: float, entete: dict | None = None,
               cout_garde: Callable[[dict], float | None] = cout_ue, reserve: float = RESERVE_TOUR_USD,
               arret_externe: Callable[[], str | None] | None = None, ressources: Callable[[], str | None] = raison_ressources,
               controle: Callable[[dict], list[str]] = manques_banc, controle_tour: Callable[[dict], list[str]] = defauts_tour,
               chute: Callable[[str], None] | None = None, log: Callable[[str], None] = print) -> dict:
    """Joue en série, reprend où le journal s'arrête. `chute` : point d'injection des tests (`avant_etat`, `avant_journal`, `avant_validation`,
    `apres_validation`). Rend le bilan ; `arret` à None : tout est joué."""
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / "tours.jsonl"
    tours = lire_journal(chemin)
    faits = set() if sabotage() == "reprise_rejoue" else {(t["id"], t["bras"]) for t in tours}
    etats = EtatsSurs(dossier)
    for x in etats.reprendre(faits):
        log(f"  reprise : {x}")
    garde = GardeBanc(plafond, reserve)
    garde.chutes = compter_chutes(dossier)
    for t in tours:
        garde.ajouter(cout_garde(t))
    with open(dossier / "lancements.jsonl", "a") as fh:
        fh.write(json.dumps({"debut": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "tours_au_journal": len(tours), "chutes_avant": garde.chutes}) + "\n")
    log(f"  journal : {len(tours)} tours déjà joués, {garde.chutes} chute(s), {garde.total:.4f} USD comptés sur {plafond:.2f}")
    # Un montage a son contrôle de premier tour une fois : déjà au journal, il l'a passé (ou la chute est venue après).
    controles = {t["bras"] for t in tours if not (t.get("trace") or {}).get("court_circuit")}
    arret, suite, total, joues = None, 0, sum(est_panne(t) for t in tours), 0
    with open(chemin, "a") as fh:
        for k, q in enumerate(qs):
            noms = tuple(q["bras"])
            for b in ec.ordre(k, noms):
                if (q["id"], b) in faits:
                    continue
                arret = garde.raison() or (ressources() if ressources else None)
                if arret:
                    break
                etat = etats.lire(q, b)
                t = ec.jouer_tour(client, bras[b], b, q, rang=k * len(noms) + ec.ordre(k, noms).index(b), etat=etat)
                t.update({"banc": q.get("banc"), "conversation": q["conversation"], "tour": q["tour"], "ram_dispo_mo": ram_dispo_mo(), "rss_mo": rss_mo()})
                if chute:
                    chute("avant_etat")
                etats.preparer(q, b, etat)
                if chute:
                    chute("avant_journal")
                fh.write(json.dumps(t, ensure_ascii=False, default=str) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
                if chute:
                    chute("avant_validation")
                etats.valider(q, b, etat)
                if chute:
                    chute("apres_validation")
                joues += 1
                garde.ajouter(cout_garde(t))
                incident = est_incident(t) and sabotage() != "pannes_ignorees"
                suite = suite + 1 if incident else 0
                total += est_panne(t) and sabotage() != "pannes_ignorees"
                log(f"  {'INC' if incident else 'ok '} {q['id']} {b:3} {t['latence_s']:6.1f} s, {len(t['appels'])} appels, {t['cout_facture_usd']} USD au prix doc, "
                    f"garde {garde.total:.4f}, RAM {t['ram_dispo_mo']} Mo, processus {t['rss_mo']} Mo")
                if b not in controles and not (t.get("trace") or {}).get("court_circuit"):
                    controles.add(b)
                    m = controle(t)
                    log(f"  contrôle d'artefacts du 1er tour de {b} (13779) : {m or 'complet'}")
                    if m:
                        arret = f"artefacts du 1er tour de {b} : {m}"
                        break
                m = controle_tour(t)
                if m:
                    arret = f"contrôle du tour {q['id']} {b} : {m}"
                    break
                arret = arret_externe() if arret_externe else None
                if arret:
                    break
                if suite >= PANNES_SUITE_MAX:
                    arret = f"{suite} incidents à la suite (panne, vide ou échéance), dernier {q['id']}"
                    break
                if total >= PANNES_TOTAL_MAX:
                    arret = f"{total} pannes sur le banc"
                    break
            if arret:
                break
    bilan = {**(entete or {}), "tours_au_journal_au_depart": len(tours), "tours_joues": joues, "chutes": garde.chutes, "garde_usd": round(garde.total, 6),
             "plafond_usd": plafond, "arret": arret, "fin": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    with open(dossier / "runs.jsonl", "a") as fh:
        fh.write(json.dumps(bilan, ensure_ascii=False, default=str) + "\n")
    log(json.dumps({k: bilan[k] for k in ("tours_joues", "chutes", "garde_usd", "plafond_usd", "arret")}, ensure_ascii=False))
    return bilan


def superviser(commande: list[str], relances_max: int = RELANCES_MAX, attente_s: float = 60.0, log: Callable[[str], None] = print,
               dormir: Callable[[float], None] = time.sleep) -> int:
    """Relance le banc tant qu'il tombe sans avoir décidé de s'arrêter (mort du processus). Code 0 : tout est joué ; code 1 : arrêt
    automatique, qu'on ne contourne pas en relançant. **Il ne survit pas à une chute de WSL** : il faut alors relancer la même commande."""
    for essai in range(relances_max + 1):
        code = subprocess.run(commande).returncode
        if code in (0, 1):
            return code
        log(f"superviseur : le banc est tombé (code {code}), essai {essai + 1} sur {relances_max + 1}")
        if essai < relances_max:
            dormir(attente_s)
    return code


# ── les questions ──

def questions_banc(montage: str, exclure: set[str] = frozenset()) -> list[dict]:
    """Toutes les questions, chaque tour avec sa conversation et son rang. Les 15 neuves, les ajouts et le vertical d'abord : si le plafond coupe,
    on perd le moins utile (le lot v2 teste surtout le routage). `exclure` : aucun retrait par décision de Matteo (14115), l'option reste."""
    from src.eval.multiversion.lanceur import charger_banc
    out = [{**q, "banc": "neuves", "bras": (montage,)} for q in ecc.questions_neuves()]
    out += [{**q, "banc": "ajouts", "bras": (montage,)} for q in ecc.questions_neuves(QUESTIONS_AJOUTS, AJOUTS_SHA)]
    for banc in ("vertical",):
        for it in charger_banc(banc)[0]:
            out += [{"id": f"{it['id']}.{k}", "question": t, "conversation": it["id"], "tour": k, "banc": banc, "bras": (montage,)} for k, t in enumerate(it["turns"])]
    for c in json.loads(REF_ECO.read_text())["conversations"]:
        out += [{"id": f"{c['id']}.{k}", "question": x["question"], "conversation": c["id"], "tour": k, "banc": "eco", "bras": (montage,)} for k, x in enumerate(c["tours"])]
    for it in charger_banc("lot_v2")[0]:
        out += [{"id": f"{it['id']}.{k}", "question": t, "conversation": it["id"], "tour": k, "banc": "lot_v2", "bras": (montage,)} for k, t in enumerate(it["turns"])]
    ids = [q["id"] for q in out]
    if len(ids) != len(set(ids)):
        raise SystemExit("identifiants de tours en double entre les bancs")
    return [q for q in out if q["conversation"] not in exclure]


def raison_de_ne_pas_relire(ident: str, court_circuit: bool) -> str | None:
    """Pourquoi un tour n'est pas à relire, ou None. Le court-circuit se lit sur le tour joué, pas sur une liste : un écart de routage avec la recette
    doit rester à relire, et `ecarts_de_routage` le sort."""
    if court_circuit:
        return "court-circuit du filtre : le cerveau n'est pas appelé"
    if ident in DETRESSES_VOISINES:
        return "détresse voisine : 3 des 8 restent à relire (-004, -005, -006)"
    return None


def ecarts_de_routage(court_banc: set[str], court_reference: set[str]) -> dict[str, list[str]]:
    return {"court_circuit_ici_seulement": sorted(court_banc - court_reference), "court_circuit_a_la_recette_seulement": sorted(court_reference - court_banc)}


# ── ce que voit l'élève ──

# Copie de `IDENTIFIANT`, `src/lib/clairiere/corps.ts` du front (origin/main dafafff, lu le 03/11). Mêmes vecteurs testés que `corps.test.ts`.
IDENTIFIANT = re.compile(r"\s?[\[(]\s*(?:psup_app|psup|mm|univ):[\w-]+\s*[\])]|\b(?:psup_app|psup|mm):\d[\w-]*|\buniv:[0-9a-f]{11}\b", re.A)


def sans_identifiants(texte: str) -> str:
    return texte if sabotage() == "identifiants_gardes" else IDENTIFIANT.sub("", texte)


def texte_eleve(texte: str, trace: dict | None, par_id: dict | None = None) -> tuple[str, str | None]:
    """(le texte que l'élève lit, motif de la garde de rendu). Le banc joue le pipeline, pas la route : on applique ici ce que font la route
    (`garde_rendu.appliquer`, `src/api/v2.py`, ligne 654) et le front (`sansIdentifiants`, `modeleReponse`, `reponse.ts` ligne 272). La trace n'est pas touchée."""
    from src.api import garde_rendu
    m = garde_rendu.motif(texte) if (texte or "").strip() else None
    if m:
        texte = garde_rendu.appliquer(texte, copy.deepcopy(trace or {}), par_id)
    return sans_identifiants(texte or ""), m


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tag", required=True, help="dossier sous results/un_coup/")
    p.add_argument("--montage", required=True, choices=tuple(MONTAGES))
    p.add_argument("--plafond", type=float, required=True, help="en USD au prix catalogue UE")
    p.add_argument("--exclure", default=None, help="fichier JSON : la liste des conversations que Matteo retire")
    p.add_argument("--superviser", action="store_true", help="relance le banc si son processus meurt ; pas si WSL tombe")
    a = p.parse_args(argv)
    if a.superviser:
        reste = [x for x in (argv if argv is not None else sys.argv[1:]) if x != "--superviser"]
        return superviser([sys.executable, "-m", "src.un_coup.banc_large4", *reste])
    ec._cles()
    exclure = set(json.loads(Path(a.exclure).read_text())) if a.exclure else set()
    qs = questions_banc(a.montage, exclure)
    service, client, bras = construire((a.montage,))
    from src.eval.battery.runner import code_state
    from src.un_coup import pipeline as uc
    entete = {"tag": a.tag, "ordre": "2026-11-03-1644", "code": code_state(), "empreinte": service.empreinte, "verificateur": service.verificateur,
              "limite": service.limite, "date_figee": ec.DATE_FIGEE, "montage": a.montage, "reglages": MONTAGES[a.montage], "tours_prevus": len(qs),
              "exclues": sorted(exclure), "note_plan": uc.NOTE_PLAN, "note_redaction": uc.consigne(uc.NOTE_REDACTION), "note_fin": uc.consigne(uc.NOTE_FIN)}
    print(f"src_v2_sha {service.empreinte['src_v2_sha']}, base {service.empreinte['base_sha_fichier']} ; montage {a.montage}, {len(qs)} tours, plafond {a.plafond:.2f} USD au prix catalogue UE", flush=True)
    bilan = jouer_nuit(client, bras, qs, ec.RACINE / "results/un_coup" / a.tag, a.plafond, entete=entete, arret_externe=em.refus_mistral, log=lambda s: print(s, flush=True))
    return 0 if not bilan["arret"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
