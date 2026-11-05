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
    """En mode `complet`, elle ne fait que noter ce que le filtre a dit : un tour qui casse ensuite d'une autre façon que `PanneModele` ne laisse aucune trace
    (`pipeline.repondre`, lu le 05/11), et sa détresse ne remontait plus dans l'avis. `sans_cerveau` (billet) : en `quota`, un mal-être reçoit l'aide seule."""

    def __init__(self, classifieur, mode: str, sans_cerveau: bool = False):
        self.classifieur, self.mode, self.sans_cerveau = classifieur, mode, sans_cerveau
        self.scope = None

    def __getattr__(self, nom):
        return getattr(self.classifieur, nom)

    def classify(self, question, history=None):
        scope = self.scope = self.classifieur.classify(question, history=history)
        if self.mode == "complet":
            return scope
        niveau = getattr(scope, "mal_etre", "aucun")
        if _sabotage() == "detresse_au_mur" and (scope.label == "urgent" or niveau != "aucun"):
            raise ArretFiltre("mur", scope)
        if scope.label != "in_scope":
            return scope
        if _sabotage() == "mur_ouvert":
            return scope
        if niveau == "aucun":
            raise ArretFiltre("mur", scope)
        if self.mode == "pause" or self.sans_cerveau:
            raise ArretFiltre("aide_seule", scope)
        return scope


def _filtre_muet(scope) -> bool:
    via, raison = getattr(scope, "via", None), getattr(scope, "reason", "")
    return via == "fallback_in_scope" or (via == "llm" and not raison)


def filtre_en_panne(scope) -> bool:
    """Le filtre n'a rien pu dire : erreur ou absence du modèle, ou réponse illisible, que le routeur range en `in_scope` sans raison."""
    return _filtre_muet(scope) and _sabotage() != "panne_sans_aide"


def resultat_aide_seule(question: str, scope) -> dict:
    """D1 : au-delà du budget ou des 40 par jour, le texte d'aide, sans le cerveau."""
    from src.v2.routeur import champ_aide, placer_aide, registre
    niveau, encart = getattr(scope, "mal_etre", "fort"), getattr(scope, "encart", None) or "complet"
    reg = registre(question)
    return {"reponse": placer_aide("", niveau, encart, reg).strip(), "sources": [], "aide": champ_aide(niveau, encart, reg),
            "trace": {"court_circuit": True, "secours": None, "arret": "aide_seule", "outils": [],
                      "filtre": {"label": scope.label, "mal_etre": niveau, "encart": encart}}}


def sensible(trace: dict, scope=None) -> bool:
    """Contrat, section 4.2 (D4 : crise, fort et léger, toute la conversation). `scope` : ce que le filtre a dit, noté par la garde, quand la trace s'est perdue. Un filtre muet compte
    aussi : personne ne peut dire que ce n'était pas une détresse, et ce qu'on ignore ne va pas en base."""
    filtre = (trace or {}).get("filtre") or {}
    if filtre.get("label") == "urgent" or filtre.get("mal_etre") in ("leger", "fort"):
        return True
    if scope is None:
        return False
    return scope.label == "urgent" or getattr(scope, "mal_etre", "aucun") in ("leger", "fort") or (scope.label == "in_scope" and _filtre_muet(scope))
