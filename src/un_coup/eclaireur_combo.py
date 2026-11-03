"""Banc du combo corrigé (ordre 2026-11-03-1116, Matteo 14091 et 14093) : plan et seconde série par GLM 5.3, rédaction par
GLM 5.3 Flash, face à la vraie prod v2v, à la même heure, sur le même service. Règle : `docs/un_coup/combo/REGLE.md`.
Le go de Matteo couvre ce banc sous 8 USD (14093), rien en prod.

Bras :
- `prod` : la v2v telle qu'elle est servie (vérificateur en observation, échéance de 210 s, Scaleway) ;
- `ch` : combo corrigé, Flash `high` ;
- `cm` : combo corrigé, Flash `max`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
from pathlib import Path

import httpx

from src.un_coup import eclaireur as ec
from src.un_coup import eclaireur_modeles as em
from src.un_coup.pipeline import ROLES_PLAN, PipelineUnCoup

MODE, ECHEANCE_S = "observation", 210.0      # prod depuis le 02/11, docs/verificateur/PROCEDURE-prod-v2v.md
SRC_V2_SHA = "e9f4e54923d4"
EFFORTS = {"ch": "high", "cm": "max"}
COMBO = tuple(EFFORTS)
NOMS = ("prod", *COMBO)
LARGE4 = "l4"
# Plafond de l'ordre (Matteo 14093), moins la sonde du 03/11 (`docs/un_coup/combo/sondes/sonde_combo.json`, 0,203181 USD).
PLAFOND_USD = 8.0 - 0.203181
# Écrites par Jarvis et figées avant les corrections ; ouvertes après leur commit 456c3015 (`docs/un_coup/combo/controle_questions.txt`).
QUESTIONS_NEUVES = Path.home() / "projets/_orientai-ref/seance-moteur-2026-11-02/questions-nouvelles-2026-11-03.json"
QUESTIONS_SHA = "6f41ecea6f522d374db6ef732fa85732c33163012f9bd19437fc902bfc4c4f88"


def bras_combo(base, client, noms: tuple[str, ...] = COMBO) -> dict:
    """Les bras réellement joués : le test passe par cette fonction, pas par une classe de base (règle 13779)."""
    return {n: PipelineUnCoup.depuis(base, modele_plan=em.GLM, effort_plan=None, modele_redaction=em.FLASH,
                                     effort_redaction=EFFORTS[n], client=client, plan_decide=True) for n in noms}


def bras_large4(base, client) -> dict:
    """Avenant de Jarvis (Matteo 14101) : le montage du bras `l4` du 02/11, Large 4 seul au plan et à la rédaction, sans décision de GLM."""
    return em.bras_modeles(base, client, (LARGE4,))


def construire():
    """Service de prod v2v chez Scaleway, puis le client qui sait aussi servir Flash. Refuse tout écart de réglage."""
    os.environ.update(ORIENTIA_V2_VERSION="v2v", ORIENTIA_CERVEAU="scaleway", ORIENTIA_BASE_C_PATH=str(ec.BASE_V2T),
                      ORIENTIA_DATE_FIGEE=ec.DATE_FIGEE, ORIENTIA_VERIFICATEUR=MODE, ORIENTIA_ECHEANCE_S=str(int(ECHEANCE_S)))
    for k in ("ORIENTIA_SABOTAGE_V2", "ORIENTIA_SABOTAGE_CERVEAU", "ORIENTIA_SABOTAGE_UN_COUP"):
        if os.environ.get(k):
            raise SystemExit(f"{k} est posée : aucun levier de test pendant un banc")
    from mistralai.client import Mistral

    from src.api import v2 as sv
    from src.api.flux_scaleway import TransportFlux
    from src.v2.pipeline import SERVEUR, TIMEOUT_MS
    service = sv.demarrer()
    ecarts = [f"{k} {v!r}" for k, v in (("cerveau", service.cerveau["actif"]), ("vérificateur", service.verificateur["mode"]),
                                        ("échéance", service.limite["echeance_s"]), ("src_v2_sha", service.empreinte["src_v2_sha"]))
              if v != {"cerveau": "scaleway", "vérificateur": MODE, "échéance": ECHEANCE_S, "src_v2_sha": SRC_V2_SHA}[k]]
    if ecarts or service.limite["anomalie"] or service.verificateur["anomalie"] or service.cerveau["anomalie"]:
        raise SystemExit(f"ce n'est pas la v2v de la prod : {ecarts}, {service.limite}, {service.verificateur}, {service.cerveau}")
    client_service, base = service.fabriquer()
    flux = TransportFlux(silence_s=em.SILENCE_S, options_flux={})
    sdk = Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS,
                  client=httpx.Client(follow_redirects=True, transport=flux))
    client = em.ClientModeles(client_service, sdk, flux)
    return service, client, {"prod": base, **bras_combo(base, client), **bras_large4(base, client)}


# ── contrôles ──

def defauts_mecanisme(t: dict) -> list[str]:
    """Vaut à chaque tour d'un bras du combo : ce que les corrections garantissent. Un écart arrête le banc au tour même."""
    if t.get("bras") not in COMBO or t.get("erreur") or (t.get("trace") or {}).get("court_circuit"):
        return []
    tr, out = t.get("trace") or {}, []
    uc = tr.get("un_coup") or {}
    if not uc.get("plan_decide"):
        out.append("un_coup.plan_decide absent")
    appels = tr.get("appels_modele") or []
    for a in appels:
        attendu = em.GLM if a.get("role") in ROLES_PLAN else em.FLASH
        if a.get("modele_rendu") != attendu:
            out.append(f"{a.get('role')} servi par {a.get('modele_rendu')}, {attendu} attendu")
        if a.get("role") not in ROLES_PLAN:
            if a.get("outils_permis"):
                out.append(f"{a.get('role')} a les outils : la rédaction ne décide plus de rien")
            if a.get("effort") != EFFORTS[t["bras"]]:
                out.append(f"{a.get('role')} en effort {a.get('effort')}")
    roles = [a.get("role") for a in appels]
    plan = [n for n in uc.get("plan") or [] if n != "mettre_a_jour_profil"]
    if not plan and "plan_repasse" not in roles:
        out.append("plan sans recherche non repassé")
    cherche = plan or [n for n in uc.get("repasse") or [] if n != "mettre_a_jour_profil"]
    if cherche and "decision" not in roles and uc.get("decision") != "plafond":
        out.append("recherches faites sans appel de décision")
    if tr.get("secours") is None and tr.get("echeance") is None and not any(r not in ROLES_PLAN for r in roles) and cherche:
        out.append("recherches faites et aucun appel de rédaction")
    return out


def manques_banc(t: dict) -> list[str]:
    """Le contrôle du premier tour de chaque bras (règle 13779) : l'artefact de l'éclaireur, plus les réglages de ce banc."""
    out = ec.manques(t)
    if t.get("erreur"):
        return out
    tr = t.get("trace") or {}
    if tr.get("echeance_s") != ECHEANCE_S:
        out.append(f"échéance {tr.get('echeance_s')}")
    if tr.get("date_du_jour") != ec.DATE_FIGEE:
        out.append(f"date {tr.get('date_du_jour')}")
    if t.get("bras") == "prod":
        if (tr.get("verificateur") or {}).get("mode") != MODE:
            out.append(f"vérificateur {tr.get('verificateur')}")
        if not any(a.get("fournisseur") == "scaleway" for a in t.get("appels") or []):
            out.append("aucun appel servi par Scaleway")
    else:
        if not any(a.get("role") == "redaction" or a.get("role") == "redaction_apres_relance" for a in t.get("appels") or []):
            out.append("aucun appel de rédaction")
        for a in t.get("appels") or []:
            if a.get("role") not in ROLES_PLAN and a.get("fournisseur") != "mistral":
                out.append(f"rédaction servie par {a.get('fournisseur')}")
    return out + defauts_mecanisme(t)


# ── conversations ──

class Etats:
    """L'état de chaque conversation par bras, écrit sur disque après chaque tour : une reprise après un crash rejoue le
    tour 2 avec le vrai tour 1. Un tour 2 sans l'état de son tour 1 refuse de partir."""

    def __init__(self, dossier: Path):
        self.dossier = dossier / "etats"
        self.dossier.mkdir(parents=True, exist_ok=True)

    def _chemin(self, q: dict, bras: str) -> Path:
        return self.dossier / f"{q['conversation']}__{bras}.pkl"

    def lire(self, q: dict, bras: str):
        from src.v2.pipeline import EtatConversation
        if not q.get("tour"):
            return EtatConversation()
        c = self._chemin(q, bras)
        if not c.exists():
            raise SystemExit(f"{q['id']} {bras} : état du tour précédent absent ({c})")
        return pickle.loads(c.read_bytes())

    def garder(self, q: dict, bras: str, etat) -> None:
        self._chemin(q, bras).write_bytes(pickle.dumps(etat))


# ── le banc ──

def questions_neuves(chemin: Path = QUESTIONS_NEUVES, sha: str = QUESTIONS_SHA) -> list[dict]:
    """Les tours neufs, chacun avec sa conversation et son rang. Le champ `famille` ne passe pas : il n'est pas pour le modèle."""
    brut = chemin.read_bytes()
    if hashlib.sha256(brut).hexdigest() != sha:
        raise SystemExit(f"{chemin.name} modifié : empreinte différente de celle de l'ordre")
    return [{"id": f"{q['id']}.{k}", "question": t, "conversation": q["id"], "tour": k, "bras": NOMS}
            for q in json.loads(brut)["questions"] for k, t in enumerate(q["tours"])]


def questions_banc() -> list[dict]:
    """D'abord les tours neufs sur les 3 bras, puis les 12 anciennes sur le combo seul (Jarvis, 03/11) : si la garde coupe, on perd
    le moins utile, et les 3 bras restent comparables sur le même jeu."""
    anciennes = [{**q, "conversation": q["id"].rsplit(".", 1)[0], "tour": 0, "bras": COMBO} for q in ec.questions()]
    return [*questions_neuves(), *anciennes]


def questions_large4(rejeu_seul: bool) -> list[dict]:
    """Avenant (14101) : le rejeu de V-INF-20.0 qui vérifie B383, puis les 15 tours neufs, sur Large 4 seul. Un seul lanceur, un seul journal :
    la garde compte tout l'ordre, banc déjà joué compris."""
    rejeu = [{**q, "conversation": "V-INF-20", "tour": 0, "bras": (LARGE4,)} for q in ec.questions() if q["id"] == "V-INF-20.0"]
    if len(rejeu) != 1:
        raise SystemExit("V-INF-20.0 absent du banc vertical")
    return rejeu if rejeu_seul else [*rejeu, *[{**q, "bras": (LARGE4,)} for q in questions_neuves()]]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tag", required=True, help="dossier sous results/un_coup/")
    p.add_argument("--plafond", type=float, default=PLAFOND_USD)
    p.add_argument("--large4", choices=("rejeu", "neuves"), default=None, help="avenant 14101 : V-INF-20.0 seul, ou aussi les 15 tours neufs")
    a = p.parse_args(argv)
    ec._cles()
    service, client, bras = construire()
    qs = questions_large4(a.large4 == "rejeu") if a.large4 else questions_banc()
    from src.eval.battery.runner import code_state
    from src.un_coup import pipeline as uc
    dossier = ec.RACINE / "results/un_coup" / a.tag
    entete = {"tag": a.tag, "ordre": "2026-11-03-1116", "code": code_state(), "empreinte": service.empreinte,
              "cerveau": service.cerveau, "verificateur": service.verificateur, "limite": service.limite,
              "date_figee": ec.DATE_FIGEE, "efforts": EFFORTS, "modeles": {"plan_decision": em.GLM, "redaction": em.FLASH},
              "questions_sha": QUESTIONS_SHA, "note_plan": uc.NOTE_PLAN, "note_decision": uc.NOTE_DECISION,
              "note_repasse": uc.NOTE_REPASSE, "note_fin": uc.consigne(uc.NOTE_FIN)}
    print(f"src_v2_sha {service.empreinte['src_v2_sha']}, base {service.empreinte['base_sha_fichier']} ; {len(qs)} tours, "
          f"{sum(len(q['bras']) for q in qs)} à jouer, plafond {a.plafond:.4f} USD", flush=True)
    # La garde compte Large 4 deux fois (`em.cout_garde`) : prix de la doc et capture tierce du 22/10 se contredisent.
    bilan = ec.jouer(client, bras, qs, dossier, a.plafond, entete=entete, noms=(LARGE4,) if a.large4 else NOMS,
                     cout_garde=em.cout_garde, arret_externe=em.refus_mistral, controle=manques_banc, controle_chaque_tour=defauts_mecanisme, etats=Etats(dossier),
                     log=lambda s: print(s, flush=True))
    return 0 if not bilan["arret"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
