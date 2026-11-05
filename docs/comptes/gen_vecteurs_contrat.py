#!/usr/bin/env python3
"""Génère CONTRACT-vecteurs.json : les vecteurs de test du contrat comptes et abonnements (CONTRACT.md).

Aucun vecteur n'est tapé à la main : billets, signatures et soldes sortent de ce script. Les deux dépôts en gardent une
copie à l'octet (moteur : docs/comptes/, site : docs/comptes/) et leurs tests rejouent ce fichier.

Secrets de test seulement. Jamais de secret réel ici.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
from pathlib import Path

SECRET_BILLET = "secret-de-test-billet-jamais-en-prod"
SECRET_BILLET_PRECEDENT = "ancien-secret-de-test-billet"
SECRET_AVIS = "secret-de-test-avis-jamais-en-prod"
SECRET_SUJET = "secret-de-test-sujet-jamais-en-prod"
MAINTENANT = 1_790_000_000  # horloge figée des vecteurs (secondes Unix)
CID = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90"
TOUR = "tourAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
SUJET = "sujetBBBBBBBBBBBBBBBBBBBBBBBBBBB"


def b64u(octets: bytes) -> str:
    return base64.urlsafe_b64encode(octets).rstrip(b"=").decode("ascii")


def canonique(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def signer_billet(charge, secret: str = SECRET_BILLET, version: str = "v1") -> str:
    corps = b64u((charge if isinstance(charge, str) else canonique(charge)).encode("utf-8"))
    entete = f"{version}.{corps}"
    return f"{entete}.{b64u(hmac.new(secret.encode(), entete.encode(), hashlib.sha256).digest())}"


def charge(**surcharge) -> dict:
    base = {"v": 1, "tour_id": TOUR, "sujet": SUJET, "cid": CID, "classe": "gratuit", "mode": "complet",
            "iat": MAINTENANT - 5, "exp": MAINTENANT + 295}
    base.update(surcharge)
    return {k: v for k, v in base.items() if v is not None}


def billets() -> list[dict]:
    valide = signer_billet(charge())
    corps = valide.split(".")[1]
    autre_corps = b64u(canonique(charge(classe="premium")).encode())
    sans = charge()
    sans.pop("mode")
    return [
        {"id": "B1", "cas": "valide, gratuit, complet", "billet": valide, "valide": True, "charge": charge()},
        {"id": "B2", "cas": "valide, sans compte, quota vide", "billet": signer_billet(charge(classe="sans_compte", mode="quota")), "valide": True,
         "charge": charge(classe="sans_compte", mode="quota")},
        {"id": "B3", "cas": "valide, premium en pause de 40 par jour", "billet": signer_billet(charge(classe="premium", mode="pause")), "valide": True,
         "charge": charge(classe="premium", mode="pause")},
        {"id": "B4", "cas": "valide, classe témoin", "billet": signer_billet(charge(classe="temoin")), "valide": True, "charge": charge(classe="temoin")},
        {"id": "B5", "cas": "signé avec le secret précédent (rotation)", "billet": signer_billet(charge(), SECRET_BILLET_PRECEDENT), "valide": True, "charge": charge()},
        {"id": "B6", "cas": "accents dans une valeur : la signature porte sur les octets du corps", "billet": signer_billet(charge(note="été")), "valide": True, "charge": charge(note="été")},
        {"id": "R1", "cas": "signature fausse", "billet": signer_billet(charge(), "autre-secret"), "valide": False, "motif": "signature"},
        {"id": "R2", "cas": "corps remplacé sous la signature d'un autre", "billet": f"v1.{autre_corps}.{valide.split('.')[2]}", "valide": False, "motif": "signature"},
        {"id": "R3", "cas": "expiré d'une seconde", "billet": signer_billet(charge(exp=MAINTENANT - 1)), "valide": False, "motif": "expire"},
        {"id": "R4", "cas": "émis dans le futur au-delà de 30 s", "billet": signer_billet(charge(iat=MAINTENANT + 31)), "valide": False, "motif": "horloge"},
        {"id": "R5", "cas": "durée de vie supérieure à 300 s", "billet": signer_billet(charge(exp=MAINTENANT + 400, iat=MAINTENANT - 5)), "valide": False, "motif": "duree"},
        {"id": "R6", "cas": "version inconnue", "billet": signer_billet(charge(), version="v2"), "valide": False, "motif": "forme"},
        {"id": "R7", "cas": "trois morceaux attendus", "billet": f"v1.{corps}", "valide": False, "motif": "forme"},
        {"id": "R8", "cas": "corps illisible", "billet": signer_billet("pas du json"), "valide": False, "motif": "forme"},
        {"id": "R9", "cas": "classe inconnue", "billet": signer_billet(charge(classe="vip")), "valide": False, "motif": "forme"},
        {"id": "R10", "cas": "mode absent", "billet": signer_billet(sans), "valide": False, "motif": "forme"},
        {"id": "R11", "cas": "sujet mal formé", "billet": signer_billet(charge(sujet="a b")), "valide": False, "motif": "forme"},
        {"id": "R12", "cas": "conversation différente de celle du corps de la requête", "billet": signer_billet(charge(cid="autre-conversation-000")), "valide": False, "motif": "conversation"},
    ]


def signer_avis(corps: str, horodatage: int, secret: str = SECRET_AVIS) -> str:
    return "t=%d,v1=%s" % (horodatage, hmac.new(secret.encode(), f"{horodatage}.{corps}".encode("utf-8"), hashlib.sha256).hexdigest())


def avis() -> list[dict]:
    normal = canonique({"v": 1, "tour_id": TOUR, "sujet": SUJET, "fin": "normale", "court_circuit": False, "erreur": None,
                        "secours": "aucun", "sensible": False, "texte_envoye": True, "cout_usd": 0.1834, "version": "v2v", "latence_s": 21.4})
    return [
        {"id": "A1", "cas": "valide", "corps": normal, "signature": signer_avis(normal, MAINTENANT), "valide": True},
        {"id": "A2", "cas": "corps modifié d'un octet", "corps": normal.replace("0.1834", "0.1835"), "signature": signer_avis(normal, MAINTENANT), "valide": False},
        {"id": "A3", "cas": "horodatage trop ancien (301 s)", "corps": normal, "signature": signer_avis(normal, MAINTENANT - 301), "valide": False},
        {"id": "A4", "cas": "mauvais secret", "corps": normal, "signature": signer_avis(normal, MAINTENANT, "autre"), "valide": False},
    ]


def solde(fin, court_circuit, erreur, secours, sensible, texte_envoye) -> dict:
    """La règle du contrat, section 4.3 : une vraie question dont la réponse est partie compte, même quittée ensuite (décision 14329)."""
    lance = fin != "mur" and not court_circuit and fin != "aide_seule"
    recue = fin == "normale" or (fin == "quitte" and texte_envoye)
    vraie = recue and not court_circuit and not erreur and secours == "aucun" and not sensible
    return {"commercial": 1 if vraie else 0, "cout": 1 if lance else 0}


def soldes() -> list[dict]:
    cas = [("question normale répondue", "normale", False, None, "aucun", False, True),
           ("salutation, identité, hors sujet", "normale", True, None, "aucun", False, True),
           ("crise", "normale", True, None, "aucun", True, True),
           ("détresse avec question", "normale", False, None, "aucun", True, True),
           ("panne du modèle", "erreur", False, "MODELE_EN_PANNE", "aucun", False, False),
           ("échéance, réponse de secours", "normale", False, None, "echeance", False, True),
           ("réponse vide", "erreur", False, "REPONSE_VIDE", "aucun", False, False),
           ("coupure de la route", "erreur", False, "ORIENTIA_TIMEOUT", "aucun", False, False),
           ("élève parti avant le texte", "quitte", False, None, "aucun", False, False),
           ("élève parti après le texte", "quitte", False, None, "aucun", False, True),
           ("élève parti après le texte d'une salutation", "quitte", True, None, "aucun", False, True),
           ("élève parti après le texte, détresse", "quitte", False, None, "aucun", True, True),
           ("élève parti après une réponse de secours", "quitte", False, None, "echeance", False, True),
           ("élève parti sur une salutation, avant le texte", "quitte", True, None, "aucun", False, False),
           ("arrêté au filtre, mur", "mur", False, None, "aucun", False, False),
           ("détresse en pause, aide seule sans cerveau", "aide_seule", False, None, "aucun", True, True)]
    return [{"cas": c, "fin": f, "court_circuit": k, "erreur": e, "secours": s, "sensible": x, "texte_envoye": t, **solde(f, k, e, s, x, t)}
            for c, f, k, e, s, x, t in cas]


def murs() -> list[dict]:
    """Contrat, 3.2 et 3.3 : `aide` vaut vrai si et seulement si le filtre est en panne. La détresse vue reste servie, sans mur."""
    sortie = []
    for mode in ("quota", "pause"):
        code = "QUOTA_EPUISE" if mode == "quota" else "PAUSE"
        motif = None if mode == "quota" else "budget"
        sortie.append({"mode": mode, "classe": "gratuit", "filtre": "normal", "via": "llm",
                       "trame": {"type": "mur", "code": code, "motif": motif, "aide": False}})
        sortie.append({"mode": mode, "classe": "gratuit", "filtre": "en_panne", "via": "fallback_in_scope",
                       "trame": {"type": "mur", "code": code, "motif": motif, "aide": True}})
    sortie.append({"mode": "quota", "classe": "sans_compte", "filtre": "en_panne", "via": "fallback_in_scope",
                   "trame": {"type": "mur", "code": "COMPTE_REQUIS", "motif": None, "aide": True}})
    return sortie


def sujets() -> list[dict]:
    def s(entree: str) -> str:
        return b64u(hmac.new(SECRET_SUJET.encode(), entree.encode("utf-8"), hashlib.sha256).digest())[:32]

    def t(sujet: str, cle: str) -> str:
        return b64u(hmac.new(SECRET_SUJET.encode(), f"tour:{sujet}:{cle}".encode("utf-8"), hashlib.sha256).digest())[:32]

    compte = s("compte:7f3a9c10-0000-4000-8000-000000000001")
    visiteur = s("visiteur:9d2b7e44-0000-4000-8000-000000000002")
    return [{"entree": "compte:7f3a9c10-0000-4000-8000-000000000001", "sujet": compte,
             "tour_cle": "a1b2c3d4-0000-4000-8000-00000000000a", "tour_id": t(compte, "a1b2c3d4-0000-4000-8000-00000000000a")},
            {"entree": "visiteur:9d2b7e44-0000-4000-8000-000000000002", "sujet": visiteur,
             "tour_cle": "a1b2c3d4-0000-4000-8000-00000000000a", "tour_id": t(visiteur, "a1b2c3d4-0000-4000-8000-00000000000a")}]


def main() -> None:
    sortie = {"_": "Généré par gen_vecteurs_contrat.py. Ne pas éditer à la main.",
              "secrets_de_test": {"billet": SECRET_BILLET, "billet_precedent": SECRET_BILLET_PRECEDENT, "avis": SECRET_AVIS, "sujet": SECRET_SUJET},
              "maintenant": MAINTENANT, "cid": CID, "billets": billets(), "avis": avis(), "soldes": soldes(), "sujets": sujets(), "murs": murs()}
    chemin = Path(__file__).with_name("CONTRACT-vecteurs.json")
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(chemin, hashlib.sha256(chemin.read_bytes()).hexdigest()[:12], len(sortie["billets"]), len(sortie["avis"]), len(sortie["soldes"]))


if __name__ == "__main__":
    main()
