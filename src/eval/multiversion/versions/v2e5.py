"""Le cerveau v2 de l'étape 5, la conversation (`docs/cerveau/etape5/CONTRAT-etape5.md`, décisions de Matteo 10922) :
le v2e6, plus le prompt v3 (E5-1), le schéma de profil de l'étape 5 (zone visée, niveau « seconde », descriptions :
E5-2 et E5-3), la mise à jour partielle (E5-4) et la mémoire de conversation côté serveur (E5-5), que le lanceur
interroge par identifiant de conversation au lieu de l'empreinte de l'historique."""
from __future__ import annotations

from src.eval.multiversion.versions.v2e6 import V2E6
from src.v2.conversations import Memoire


class V2E5(V2E6):
    nom = "v2e5"
    PROMPT = "v3"
    CONVERSATION = True
    PAR_CONVERSATION = True

    def __init__(self):
        super().__init__()
        self.outils.conversation = True
        self.memoire = Memoire()

    def empreinte(self) -> dict:
        return super().empreinte() | {"conversation": True, "memoire_ttl_s": self.memoire.ttl_s}

    def ask(self, question: str, history: list[dict], conversation: str | None = None) -> dict:
        if conversation is None:
            return super().ask(question, history)
        client, pipeline = self._fil()
        releve = client.nouveau_releve()
        etat = self.memoire.etat(conversation)
        try:
            r = pipeline.repondre(question, etat)
        except Exception as e:
            e.usage, e.appels = releve.par_modele(), [vars(a) for a in releve.appels]
            raise
        return {"reponse": r["reponse"], "sources": [
                    {"titre": s["id"], "etablissement": None, "ville": None, "source": s["source_id"], "score": None,
                     "texte": ""} for s in r["sources"]],
                "source_positions": [], "usage": releve.par_modele(), "appels": [vars(a) for a in releve.appels],
                "trace": r["trace"], "modele": self.modele}


VERSION = V2E5
