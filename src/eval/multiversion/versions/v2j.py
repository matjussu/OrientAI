"""La v2j (lot v2 « forme, routeur, repères », ordre 2026-10-13-1305), jouée par le lanceur multi-version pour son banc
de recette. Même construction que la v2i (`versions/v2i.py`) : le service vient de `src.api.v2.demarrer()`, qui refuse
de démarrer si une empreinte diffère d'`ATTENDU_V2J` ; seule la version exigée change, et la réponse rend en plus le
champ `aide` (l'encart ajouté par le code, 12275 et 12305), lu par le juge dédié du banc. Aucun banc payant sans go de
Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2i import V2I, _appels_cerveau

# P6 (arrêt sur pannes) : comptée sur le banc joué. Le vertical a 79 tours ; le banc des familles neuves est compté par
# son propre fichier (REGLE du banc v2j).
TOURS_PREVUS = 79
PART_ERREURS_MAX = 0.10


class V2J(V2I):
    nom = "v2j"
    version_exigee = "v2j"

    def __init__(self):
        import threading

        from src.api import v2 as sv2
        from src.v2 import connaissance as kn
        from src.v2.pipeline import MODELE, MODELE_FILTRE
        if sv2.VERSION != self.version_exigee:
            raise SystemExit(f"ORIENTIA_V2_VERSION={sv2.VERSION!r} : la version {self.nom} du lanceur ne joue que la "
                             f"{self.version_exigee}")
        self.service = sv2.demarrer()      # V2Indisponible si une empreinte diffère d'ATTENDU_V2J
        self.modele = MODELE
        self.modeles = [MODELE, MODELE_FILTRE, kn.MODELE_EMBED]
        self._local = threading.local()

    def ask(self, question: str, history: list[dict], conversation: str | None = None) -> dict:
        from src.v2.pipeline import EtatConversation
        client, pipeline = self._fil()
        releve = client.nouveau_releve()
        etat = (self.service.memoire.etat(conversation) if conversation
                else EtatConversation(historique=list(history)))
        from src.eval.multiversion.comptage import cout_facture
        try:
            r = pipeline.repondre(question, etat)
        except Exception as e:
            e.usage, e.appels = releve.par_modele(), [vars(a) for a in releve.appels]
            e.cout_facture_usd = cout_facture(releve)
            e.appels_cerveau = _appels_cerveau(releve)
            raise
        return {"reponse": r["reponse"], "aide": r.get("aide"), "sources": [
                    {"titre": s["id"], "etablissement": None, "ville": None, "source": s["source_id"], "score": None,
                     "texte": ""} for s in r["sources"]],
                "source_positions": [], "usage": releve.par_modele(), "appels": [vars(a) for a in releve.appels],
                "cout_facture_usd": cout_facture(releve), "cache": releve.cache_par_modele(),
                "appels_cerveau": _appels_cerveau(releve), "trace": r["trace"], "modele": self.modele}


VERSION = V2J
