#!/usr/bin/env python3
"""Génère CONTRACT-vecteurs.json du contrat de reprise (CONTRACT.md, même dossier).

Aucun vecteur n'est tapé à la main : billets, signatures, suites de trames et soldes sortent de ce script. Copie à l'octet dans
les deux dépôts (moteur : docs/reprise/, site : docs/reponse-retrouvee/) ; les tests des deux côtés rejouent ce fichier.
Secrets de test seulement, ceux du contrat comptes (docs/comptes/gen_vecteurs_contrat.py) : jamais de secret réel ici.

    python3 docs/reprise/gen_vecteurs_reprise.py   # réécrit CONTRACT-vecteurs.json à côté de ce fichier
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
from pathlib import Path

SECRET_BILLET = "secret-de-test-billet-jamais-en-prod"
SECRET_SUJET = "secret-de-test-sujet-jamais-en-prod"
MAINTENANT = 1_790_000_000
DUREE_BILLET_S = 300
CID = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90"
AUTRE_CID = "7d3e2a10-9c4b-4f6e-8a1d-5b2c3e4f5a60"
ENTREE = "compte:cpt_vecteur_reprise"
AUTRE_ENTREE = "compte:cpt_vecteur_autre"
TOUR_CLE = "cleVecteurReprise0001"


def b64u(octets: bytes) -> str:
    return base64.urlsafe_b64encode(octets).rstrip(b"=").decode("ascii")


def mac(secret: str, texte: str) -> bytes:
    return hmac.new(secret.encode(), texte.encode("utf-8"), hashlib.sha256).digest()


def canonique(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def signer(charge: dict, secret: str = SECRET_BILLET) -> str:
    entete = f"v1.{b64u(canonique(charge).encode('utf-8'))}"
    return f"{entete}.{b64u(mac(secret, entete))}"


# Les mêmes fonctions que src/lib/comptes/billet.ts du site (sujetDe, tourIdDe).
def sujet_de(entree: str) -> str:
    return b64u(mac(SECRET_SUJET, entree))[:32]


def tour_id_de(sujet: str, cle: str) -> str:
    return b64u(mac(SECRET_SUJET, f"tour:{sujet}:{cle}"))[:32]


SUJET = sujet_de(ENTREE)
AUTRE_SUJET = sujet_de(AUTRE_ENTREE)
TOUR = tour_id_de(SUJET, TOUR_CLE)


def charge(usage: str | None, sujet: str = SUJET, cid: str = CID, tour: str = TOUR, iat: int = MAINTENANT) -> dict:
    c = {"v": 1, "tour_id": tour, "sujet": sujet, "cid": cid, "classe": "gratuit", "mode": "complet", "iat": iat,
         "exp": iat + DUREE_BILLET_S}
    if usage is not None:
        c["usage"] = usage
    return c


def billets() -> list[dict]:
    """Billets présentés aux routes du moteur. `tour_connu` : le tour TOUR, du sujet SUJET et de la conversation CID."""
    v = []

    def ajout(nom, route, ch, corps_cid, attendu_statut, attendu_code):
        v.append({"nom": nom, "route": route, "billet": signer(ch), "charge": ch, "corps": {"conversation_id": corps_cid},
                  "tour_connu": {"tour_id": TOUR, "sujet": SUJET, "cid": CID},
                  "attendu": {"statut": attendu_statut, "code": attendu_code}})

    ajout("R1 reprise valide", "/v2/answer/reprise", charge("reprise"), CID, 200, None)
    ajout("R2 billet du flux (sans usage) présenté à la reprise", "/v2/answer/reprise", charge(None), CID, 401, "BILLET_INVALIDE")
    ajout("R3 billet d'arrêt présenté à la reprise", "/v2/answer/reprise", charge("arret"), CID, 401, "BILLET_INVALIDE")
    ajout("R4 billet de reprise présenté au flux", "/v2/answer/stream", charge("reprise"), CID, 401, "BILLET_INVALIDE")
    ajout("R5 autre sujet, même tour_id", "/v2/answer/reprise", charge("reprise", sujet=AUTRE_SUJET), CID, 404, "TOUR_INCONNU")
    ajout("R6 cid du billet différent du corps", "/v2/answer/reprise", charge("reprise", cid=AUTRE_CID), CID, 401, "BILLET_INVALIDE")
    ajout("R7 cid du billet et du corps d'une autre conversation que le tour", "/v2/answer/reprise",
          charge("reprise", cid=AUTRE_CID), AUTRE_CID, 404, "TOUR_INCONNU")
    ajout("R8 tour inconnu", "/v2/answer/reprise", charge("reprise", tour=tour_id_de(SUJET, "cleJamaisLancee")), CID, 404, "TOUR_INCONNU")
    ajout("R9 billet expiré", "/v2/answer/reprise", charge("reprise", iat=MAINTENANT - DUREE_BILLET_S - 1), CID, 401, "BILLET_INVALIDE")
    ajout("A1 arrêt valide", "/v2/answer/arret", charge("arret"), CID, 204, None)
    ajout("A2 arrêt d'un tour inconnu : même réponse", "/v2/answer/arret",
          charge("arret", tour=tour_id_de(SUJET, "cleJamaisLancee")), CID, 204, None)
    ajout("A3 billet de reprise présenté à l'arrêt", "/v2/answer/arret", charge("reprise"), CID, 401, "BILLET_INVALIDE")
    return v


def etats_reprise() -> list[dict]:
    """Billet R1 valide ; seul l'état du tour change."""
    return [
        {"nom": "E1 interrupteur coupé", "interrupteur": "off", "tour": "fini", "attendu": {"statut": 404, "code": "REPRISE_COUPEE"}},
        {"nom": "E2 tour en cours", "interrupteur": "on", "tour": "en_cours", "attendu": {"statut": 200, "code": None}},
        {"nom": "E3 tour fini, dans la garde", "interrupteur": "on", "tour": "fini", "attendu": {"statut": 200, "code": None}},
        {"nom": "E4 tour fini, garde passée", "interrupteur": "on", "tour": "purge", "attendu": {"statut": 404, "code": "TOUR_INCONNU"}},
        {"nom": "E5 tour arrêté par l'élève", "interrupteur": "on", "tour": "arrete", "attendu": {"statut": 404, "code": "TOUR_ARRETE"}},
    ]


# Les trames d'un tour type, dans l'ordre du producteur (contrat d'interface v2, section 3).
TRAMES = [
    {"type": "etape", "texte": "Je cherche les formations", "n": 1, "outil": "chercher_formations"},
    {"type": "etape_fin", "n": 1, "trouve": 3, "erreur": None, "texte": ""},
    {"type": "etape", "texte": "Je lis les fiches", "n": 2, "outil": "lire_fiche"},
    {"type": "etape_fin", "n": 2, "trouve": 1, "erreur": None, "texte": ""},
    {"type": "sources", "sources": []},
    {"type": "token", "content": "Réponse de vecteur."},
    {"type": "done", "latency_ms": 1000.0, "conversation_id": CID, "version": "v2w", "secours": "aucun", "court_circuit": False,
     "verification": None, "tour_id": TOUR},
]


def lectures() -> list[dict]:
    """`ouvert_apres` : nombre de trames déjà rangées quand le lecteur s'ouvre ; la lecture rend toujours tout depuis 0."""
    return [
        {"nom": "L1 premier lecteur, du début à la fin", "ouvert_apres": 0, "attendu": TRAMES},
        {"nom": "L2 reprise au milieu du tour", "ouvert_apres": 3, "attendu": TRAMES},
        {"nom": "L3 reprise après la fin", "ouvert_apres": len(TRAMES), "attendu": TRAMES},
        {"nom": "L4 tour arrêté pendant la lecture, après 2 trames", "ouvert_apres": 0, "arret_apres": 2,
         "attendu": TRAMES[:2] + [{"type": "error", "error": "Arrêté.", "code": "ARRETE", "request_id": TOUR}]},
    ]


def solde(fin: str, texte_envoye: bool) -> dict:
    """La règle 4.3 du contrat comptes (src/lib/comptes/compteur.ts, `solde`), pour un tour sans court-circuit ni secours."""
    recue = fin == "normale" or (fin == "quitte" and texte_envoye)
    return {"commercial": 1 if recue else 0, "cout": 0 if fin in ("mur", "aide_seule") else 1}


def avis() -> list[dict]:
    lignes = [
        ("V1 élève resté jusqu'à la fin", "on", "A", "normale", True),
        ("V2 élève parti avant la fin, jamais revenu", "on", "A", "normale", False),
        ("V3 élève parti, revenu par une reprise avant la fin", "on", "A", "normale", True),
        ("V4 élève qui arrête avant le texte", "on", "A", "quitte", False),
        ("V5 interrupteur coupé, élève parti avant la fin (comportement d'avant)", "off", None, "quitte", False),
        ("V6 variante B, élève parti, revenu lire dans la garde", "on", "B", "normale", True),
        ("V7 variante B, élève parti, jamais revenu (avis à la purge)", "on", "B", "quitte", False),
    ]
    return [{"nom": n, "interrupteur": i, "variante": var, "attendu_avis": {"fin": f, "texte_envoye": t}, "attendu_solde": solde(f, t)}
            for n, i, var, f, t in lignes]


def introuvables() -> list[dict]:
    """Section 6.1 : le relais reçoit 404 TOUR_INCONNU ; ce qu'il fait selon la ligne `tours` de (sujet, tour_cle)."""
    return [
        {"nom": "I1 aucune ligne", "ligne": None, "attendu": {"action": "rien"}},
        {"nom": "I2 tour lancé, moteur redémarré pendant le tour", "ligne": {"etat": "lance"}, "attendu": {"action": "solder_en_panne"}},
        {"nom": "I3 tour réservé, pas encore lancé par le moteur (course : reprise avant l'appel du relais)", "ligne": {"etat": "reserve"},
         "attendu": {"action": "en_preparation"}},
        {"nom": "I10 tour réservé depuis plus que le délai de panne (relais mort avant le moteur)", "ligne": {"etat": "reserve"},
         "anciennete_min": 11, "attendu": {"action": "solder_en_panne"}},
        {"nom": "I8 tour lancé, reprise sous une autre conversation", "ligne": {"etat": "lance"}, "autre_conversation": True, "attendu": {"action": "rien"}},
        {"nom": "I9 fini, compté, jamais cédé, reprise sous une autre conversation", "ligne": {"etat": "solde", "commercial": 1, "texte_envoye": False,
         "rendue_introuvable_le": None}, "autre_conversation": True, "attendu": {"action": "rien"}},
        {"nom": "I4 fini et compté, jamais cédé", "ligne": {"etat": "solde", "commercial": 1, "texte_envoye": False, "rendue_introuvable_le": None},
         "attendu": {"action": "rendre_la_question"}},
        {"nom": "I5 fini et lu", "ligne": {"etat": "solde", "commercial": 1, "texte_envoye": True, "rendue_introuvable_le": None},
         "attendu": {"action": "rien"}},
        {"nom": "I6 déjà rendue (deuxième reprise introuvable)", "ligne": {"etat": "solde", "commercial": 1, "texte_envoye": False,
         "rendue_introuvable_le": "2026-11-16T12:00:00Z"}, "attendu": {"action": "rien"}},
        {"nom": "I7 non comptée (arrêtée, panne, détresse)", "ligne": {"etat": "solde", "commercial": 0, "texte_envoye": False,
         "rendue_introuvable_le": None}, "attendu": {"action": "rien"}},
    ]


def main() -> None:
    v = {
        "_": "Vecteurs du contrat de reprise (docs/reprise/CONTRACT.md). Produits par gen_vecteurs_reprise.py, jamais tapés.",
        "secrets_de_test": {"billet": SECRET_BILLET, "sujet": SECRET_SUJET},
        "maintenant": MAINTENANT,
        "identites": {"entree": ENTREE, "sujet": SUJET, "autre_entree": AUTRE_ENTREE, "autre_sujet": AUTRE_SUJET,
                      "tour_cle": TOUR_CLE, "tour_id": TOUR, "cid": CID},
        "billets": billets(),
        "etats_reprise": etats_reprise(),
        "lectures": lectures(),
        "avis": avis(),
        "introuvables": introuvables(),
    }
    sortie = Path(__file__).with_name("CONTRACT-vecteurs.json")
    sortie.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{sortie} : {len(v['billets'])} billets, {len(v['etats_reprise'])} états, {len(v['lectures'])} lectures, {len(v['avis'])} avis, {len(v['introuvables'])} introuvables")


if __name__ == "__main__":
    main()
