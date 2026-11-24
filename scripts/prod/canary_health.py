"""Canary de la prod (ordre 2026-09-28-1525, lot 1 ; CONTRAT-prod, section 6) : GET /health, sans clé, sans appel payant.

Depuis le lot 3 (retrait du v1, ordre 2026-10-01-1412), il ne vérifie plus que le v2. Rouge (code 1) si : la prod ne
répond pas 200 ; `ok` est faux ; le fichier d'empreintes (`docs/prod/empreintes_attendues.json`) n'a pas de bloc v2
(canary non armé = rouge, jamais vert), est absent ou illisible ; `/health` n'a pas de bloc v2, ou une de ses valeurs
diffère du fichier ; le contrôle de la clé Mistral, actif, dit la clé refusée ; le bloc `signalements_ecriture` dit
l'écriture impossible, ou manque alors que le fichier d'empreintes l'exige (`exige_signalements_ecriture`, à lever une
fois le moteur qui le sert déployé : avant, la prod ne l'a pas) ; le fichier d'empreintes porte `cerveaux_permis` et le
bloc `v2.cerveau` manque, sert un fournisseur hors de la liste, sert Scaleway sans secours (ou n'importe quel
fournisseur sans secours si le fichier porte `exige_secours`, ordre 2026-11-24-0720), dit une anomalie (variable
inconnue, clé Scaleway absente) ou un levier de sabotage posé (ordre 2026-10-20-1015) ; le fichier porte
`verificateurs_permis` et le bloc `v2.verificateur` manque, sert un mode hors de la liste ou dit une anomalie (variable
`ORIENTIA_VERIFICATEUR` inconnue, ordre 2026-11-02-1515) ; le fichier porte `echeances_permises` et le bloc `v2.limite_tour`
manque, sert une échéance hors de la liste, une route qui n'est pas au-dessus de l'échéance, ou dit une anomalie
(ordre 2026-11-02-1710).

Usage : python scripts/prod/canary_health.py [--url URL] [--attendu FICHIER]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
ATTENDU = RACINE / "docs/prod/empreintes_attendues.json"


def ecarts(sante: dict, attendu: dict) -> list[str]:
    e = []
    if sante.get("ok") is not True:
        e.append(f"ok={sante.get('ok')}")
    cle = sante.get("mistral_cle") or {}
    if cle.get("actif") and cle.get("ok") is False:
        e.append(f"clé Mistral refusée ({cle.get('statut')})")
    ecr = sante.get("signalements_ecriture")
    if isinstance(ecr, dict) and ecr.get("ok") is not True:
        e.append(f"écriture des signalements impossible ({ecr.get('raison')})")
    elif ecr is None and attendu.get("exige_signalements_ecriture"):
        e.append("bloc signalements_ecriture attendu, absent de /health")
    v2 = attendu.get("v2") or {}
    if not v2:
        e.append("empreintes v2 absentes du fichier attendu : canary non armé")
        return e
    servi = sante.get("v2")
    if not isinstance(servi, dict):
        e.append("bloc v2 attendu, absent de /health")
        return e
    for k, v in v2.items():
        if servi.get(k) != v:
            e.append(f"v2.{k} = {servi.get(k)} au lieu de {v}")
    e += ecarts_cerveau(servi.get("cerveau"), attendu.get("cerveaux_permis"), bool(attendu.get("exige_secours")))
    e += ecarts_verificateur(servi.get("verificateur"), attendu.get("verificateurs_permis"))
    e += ecarts_limite(servi.get("limite_tour"), attendu.get("echeances_permises"))
    e += ecarts_comptes(sante)
    return e


def ecarts_comptes(sante: dict) -> list[str]:
    """Contrat comptes, section 5 : le canary voit le budget. Blocs absents (moteur d'avant L1) : rien à dire."""
    e = []
    budget, billet = sante.get("budget"), sante.get("billet")
    if isinstance(budget, dict):
        if budget.get("anomalie"):
            e.append(f"budget : {budget['anomalie']}")
        if budget.get("sabotage"):
            e.append(f"levier de test posé : ORIENTIA_SABOTAGE_PROD={budget['sabotage']}")
        if budget.get("classes_en_pause"):
            e.append(f"budget du jour : en pause pour {', '.join(budget['classes_en_pause'])} ({budget.get('depense_usd')} USD sur {budget.get('plafond_usd')})")
    if isinstance(billet, dict):
        if billet.get("anomalie"):
            e.append(f"billet : {billet['anomalie']}")
        if billet.get("sabotage"):
            e.append(f"levier de test posé : ORIENTIA_SABOTAGE_PROD={billet['sabotage']}")
        if billet.get("etat") == "exige" and not billet.get("secret"):
            e.append("billet exigé sans secret : tout est refusé")
    return e


def ecarts_cerveau(cerveau, permis: list | None, exige_secours: bool = False) -> list[str]:
    """Le fournisseur du cerveau change par une variable (`ORIENTIA_CERVEAU`) : le canary accepte chacun des fournisseurs
    permis, mais jamais un choix dégradé ou un levier de test. `exige_secours` (fichier d'empreintes, ordre
    2026-11-24-0720) : rouge si le cerveau n'a pas de secours, quel que soit le fournisseur actif, ou si le secours est
    l'actif lui-même ; sans lui, seul Scaleway sans secours rougit, comme avant."""
    if not permis:
        return []
    if not isinstance(cerveau, dict):
        return ["bloc v2.cerveau attendu, absent de /health"]
    e = []
    actif, secours = cerveau.get("actif"), cerveau.get("secours")
    if actif not in permis:
        e.append(f"v2.cerveau.actif = {actif} hors de {permis}")
    if actif == "scaleway" and not secours:
        e.append("cerveau servi par Scaleway sans secours")
    elif exige_secours and not secours:
        e.append(f"cerveau servi par {actif} sans secours, alors que le fichier d'empreintes l'exige")
    if isinstance(secours, dict) and secours.get("fournisseur") == actif:
        e.append(f"secours du cerveau = fournisseur actif ({actif})")
    if cerveau.get("anomalie"):
        e.append(f"cerveau : {cerveau['anomalie']}")
    if cerveau.get("sabotage"):
        e.append(f"levier de test posé : ORIENTIA_SABOTAGE_CERVEAU={cerveau['sabotage']}")
    return e


def ecarts_verificateur(verificateur, permis: list | None) -> list[str]:
    """Le mode du vérificateur change par une variable (`ORIENTIA_VERIFICATEUR`, `src/api/mode_verificateur.py`) : le
    canary accepte chacun des modes permis, jamais une valeur inconnue (servie en actif, avec son anomalie)."""
    if not permis:
        return []
    if not isinstance(verificateur, dict):
        return ["bloc v2.verificateur attendu, absent de /health"]
    e = []
    if verificateur.get("mode") not in permis:
        e.append(f"v2.verificateur.mode = {verificateur.get('mode')} hors de {permis}")
    if verificateur.get("anomalie"):
        e.append(f"vérificateur : {verificateur['anomalie']}")
    return e


def ecarts_limite(limite, permises: list | None) -> list[str]:
    """L'échéance du tour change par une variable (`ORIENTIA_ECHEANCE_S`, `src/api/limite_tour.py`) : le canary accepte les
    valeurs permises, jamais une anomalie ni une route qui couperait le tour avant son échéance."""
    if not permises:
        return []
    if not isinstance(limite, dict):
        return ["bloc v2.limite_tour attendu, absent de /health"]
    e = []
    if limite.get("echeance_s") not in permises:
        e.append(f"v2.limite_tour.echeance_s = {limite.get('echeance_s')} hors de {permises}")
    if not (limite.get("route_s") or 0) > (limite.get("echeance_s") or 0):
        e.append(f"route {limite.get('route_s')} s pas au-dessus de l'échéance {limite.get('echeance_s')} s")
    if limite.get("anomalie"):
        e.append(f"limite du tour : {limite['anomalie']}")
    return e


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url")
    ap.add_argument("--attendu", default=str(ATTENDU))
    a = ap.parse_args(argv)
    try:
        attendu = json.loads(Path(a.attendu).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ROUGE : fichier d'empreintes illisible ({exc}) : canary non armé")
        return 1
    url = (a.url or attendu.get("url") or "").rstrip("/")
    if not url:
        print("ROUGE : aucune URL : canary non armé")
        return 1
    try:
        with urllib.request.urlopen(f"{url}/health", timeout=30) as r:
            statut, corps = r.status, r.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"ROUGE : {url}/health injoignable ({exc})")
        return 1
    if statut != 200:
        print(f"ROUGE : {url}/health rend {statut}")
        return 1
    try:
        sante = json.loads(corps)
    except ValueError:
        print("ROUGE : /health ne rend pas du JSON")
        return 1
    e = ecarts(sante, attendu)
    if e:
        print("ROUGE : " + " ; ".join(e))
        return 1
    print(f"VERT : {url}/health, version {sante.get('version')}, empreintes conformes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
