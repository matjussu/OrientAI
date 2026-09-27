"""Le cerveau v2 de l'étape 6 (`docs/cerveau/etape6/CONTRAT-etape6.md`, décisions de Matteo 10878) : le v2c (lot C),
plus le corpus de procédures sourcé et l'outil `chercher_connaissance` (recherche mixte, index « page », seuil 0,82 :
6 ter.5), les contrôles C1 à C3 et le rendu des sources (E6-4 = a), avec le prompt v2 validé tel quel (E6-5)."""
from __future__ import annotations

from src.eval.multiversion.versions.v2c import V2C
from src.v2 import connaissance as kn


class V2E6(V2C):
    nom = "v2e6"
    PROMPT = "v2"
    CONNAISSANCE = True

    def __init__(self):
        # Un banc ne se joue pas avec une recherche non réglée ni un corpus en défaut (CONTRAT-etape6, 5.4 et 6 ter).
        # Contrôlé AVANT d'ouvrir la base C (relevé de Jarvis, 27/09 : sans base, le refus doit rester un refus).
        if kn.SEUIL_COSINUS is None:
            raise SystemExit("v2e6 : SEUIL_COSINUS non réglé")
        erreurs = kn.controler_corpus()
        if erreurs:
            raise SystemExit(f"v2e6 : corpus en défaut ({len(erreurs)} erreur(s)) : {erreurs[:3]}")
        super().__init__()
        self.outils.corpus.index_semantique()       # refuse un index d'une autre version du corpus
        self.modeles = [*self.modeles, kn.MODELE_EMBED]

    def empreinte(self) -> dict:
        c = self.outils.corpus
        return super().empreinte() | {"corpus_sha": c.empreinte[:12], "config_index": c.config_index,
                                      "seuil_cosinus": kn.SEUIL_COSINUS, "rrf_k": kn.RRF_K,
                                      "recherche": self.outils.recherche}


VERSION = V2E6
