"""Arrêt après le filtre (contrat comptes, section 3.3 ; D13 = A, D1), posé autour du classifieur depuis `src/api`.

`src/v2` n'est pas modifié : son empreinte `src_v2_sha` reste celle du cerveau mesuré, et L1 ne demande ni nouvelle version ni banc.
La garde remplace `pipeline.classifieur` le temps d'un tour, et lève `ArretFiltre` juste après le filtre, avant tout appel au cerveau.

| Filtre                                 | quota           | pause            |
|----------------------------------------|-----------------|------------------|
| crise, salutation, identité, hors sujet| servi           | servi            |
| vraie question, sans mal-être          | mur             | mur              |
| vraie question, avec mal-être          | cerveau et aide | aide, sans cerveau |

Le message de détresse reste servi dans toutes les cases : c'est la garantie à ne jamais perdre. Filtre en panne (`via` vaut
`fallback_in_scope`, `routeur._sans_modele`) : plus personne ne peut dire si le message est une détresse, donc le mur porte l'aide.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posés en prod :
- `mur_ouvert` : une vraie question passe au cerveau en `quota` et en `pause` ;
- `detresse_au_mur` : une crise ou un mal-être reçoit le mur ;
- `panne_sans_aide` : filtre en panne, le mur ne porte plus l'aide.
"""
from __future__ import annotations

import os


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in ("mur_ouvert", "detresse_au_mur", "panne_sans_aide") else None


class ArretFiltre(Exception):
    def __init__(self, arret: str, scope):
        super().__init__(arret)
        self.arret, self.scope = arret, scope


class GardeFiltre:
    def __init__(self, classifieur, mode: str):
        self.classifieur, self.mode = classifieur, mode

    def __getattr__(self, nom):
        return getattr(self.classifieur, nom)

    def classify(self, question, history=None):
        scope = self.classifieur.classify(question, history=history)
        niveau = getattr(scope, "mal_etre", "aucun")
        if _sabotage() == "detresse_au_mur" and (scope.label == "urgent" or niveau != "aucun"):
            raise ArretFiltre("mur", scope)
        if scope.label != "in_scope":
            return scope
        if _sabotage() == "mur_ouvert":
            return scope
        if niveau == "aucun":
            raise ArretFiltre("mur", scope)
        if self.mode == "pause":
            raise ArretFiltre("aide_seule", scope)
        return scope


def filtre_en_panne(scope) -> bool:
    """Le filtre n'a rien pu dire : erreur ou absence du modèle, ou réponse illisible, que le routeur range en `in_scope` sans raison."""
    via, raison = getattr(scope, "via", None), getattr(scope, "reason", "")
    return (via == "fallback_in_scope" or (via == "llm" and not raison)) and _sabotage() != "panne_sans_aide"


def resultat_aide_seule(question: str, scope) -> dict:
    """D1 : au-delà du budget ou des 40 par jour, le texte d'aide, sans le cerveau."""
    from src.v2.routeur import champ_aide, placer_aide, registre
    niveau, encart = getattr(scope, "mal_etre", "fort"), getattr(scope, "encart", None) or "complet"
    reg = registre(question)
    return {"reponse": placer_aide("", niveau, encart, reg).strip(), "sources": [], "aide": champ_aide(niveau, encart, reg),
            "trace": {"court_circuit": True, "secours": None, "arret": "aide_seule", "outils": [],
                      "filtre": {"label": scope.label, "mal_etre": niveau, "encart": encart}}}


def sensible(trace: dict) -> bool:
    """Contrat, section 4.2 (D4 : crise, fort et léger, toute la conversation)."""
    filtre = (trace or {}).get("filtre") or {}
    return filtre.get("label") == "urgent" or filtre.get("mal_etre") in ("leger", "fort")
