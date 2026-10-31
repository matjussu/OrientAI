"""La v2j (lot v2 « forme, routeur, repères », ordre 2026-10-13-1305), jouée par le lanceur multi-version pour son banc
de recette. Même construction que la v2i (`versions/v2i.py`) : le service vient de `src.api.v2.demarrer()`, qui refuse
de démarrer si une empreinte diffère d'`ATTENDU_V2J` ; seule la version exigée change, et la réponse rend en plus le
champ `aide` (l'encart ajouté par le code, 12275 et 12305), lu par le juge dédié du banc. Aucun banc payant sans go de
Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2i import V2I

# P6 (arrêt sur pannes) : comptée sur le banc joué. Le vertical a 79 tours ; le banc des familles neuves est compté par
# son propre fichier (REGLE du banc v2j).
TOURS_PREVUS = 79
PART_ERREURS_MAX = 0.10


def appliquer_echeance_longue(pipeline) -> None:
    """Banc à échéance longue : `ORIENTIA_BANC_ECHEANCE_S` relève le délai du tour ET le plafond de chaque appel au
    cerveau (`src/v2/pipeline.py`, `min(reste, TIMEOUT_MS)`, lu à chaque appel). Sans le second, chaque appel restait
    coupé à 120 s : 11 tours sur 38 à l'éclaireur L3 du 30/10 (`results/multiversion/2026-10-30_eclaireur_l3/ARRET.md`),
    0 sur 30 à l'éclaireur L2 du même jour (appel le plus long 78 s). Hors de `src/v2` : l'empreinte du code joué ne
    change pas ; la prod ne passe pas par cette classe. Témoin : `tests/eval_multiversion/test_echeance_longue.py`."""
    import os

    import src.v2.pipeline as P
    longue = os.environ.get("ORIENTIA_BANC_ECHEANCE_S")
    if longue:
        pipeline.echeance_s = float(longue)
        P.TIMEOUT_MS = int(float(longue) * 1000)


def appliquer_sans_l2(pipeline) -> None:
    """Banc chez Mistral (31/10, Matteo 13923, option (a) de Jarvis) : `ORIENTIA_BANC_SANS_L2` éteint L2, la réécriture
    des seuls chiffres sans réflexion, en ne lui donnant aucun effort. Mistral refuse « none » (400, sonde du 26/10,
    `docs/vitesse/lot1/sondes/repli_mistral.json`) et `src/api/v2.py` le pose quel que soit le fournisseur. Hors de
    `src/v2` : l'empreinte ne change pas ; sans effet sur une version qui n'envoie aucun effort (la v2t). Témoin :
    `tests/eval_multiversion/test_banc_sans_l2.py`."""
    import os

    if os.environ.get("ORIENTIA_BANC_SANS_L2"):
        pipeline.reecriture_chiffres_effort = None


def marquer_plafond(trace: dict) -> None:
    """Relève dans la trace du tour le plafond par appel effectivement en vigueur (`pipeline.TIMEOUT_MS`), que
    `results/multiversion/2026-10-30_banc_commun_v2u/garde_banc_mistral.py` exige dès le 1er tour."""
    import src.v2.pipeline as P
    trace["banc_plafond_appel_ms"] = P.TIMEOUT_MS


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
        import os

        from src.v2.pipeline import EtatConversation
        client, pipeline = self._fil()
        # Banc à échéance longue (chantier vitesse, règle adoptée par Jarvis le 30/10, docs/vitesse/lot3/CONCEPTION-L2.md) :
        # aucun tour coupé ; l'échéance du produit (120 s) est appliquée ensuite en temps normalisé
        # (`src/eval/multiversion/temps_normalise.py`). Ici, hors de `src/v2` : l'empreinte du code joué ne change pas.
        # Jamais posée en prod (le service ne passe pas par cette classe).
        longue = os.environ.get("ORIENTIA_BANC_ECHEANCE_S")
        if longue:
            pipeline.echeance_s = float(longue)
        appliquer_echeance_longue(pipeline)
        appliquer_sans_l2(pipeline)
        releve = client.nouveau_releve()
        etat = (self.service.memoire.etat(conversation) if conversation
                else EtatConversation(historique=list(history)))
        from src.eval.multiversion.comptage import cout_facture
        try:
            r = pipeline.repondre(question, etat)
        except Exception as e:
            e.usage, e.appels = releve.par_modele(), [vars(a) for a in releve.appels]
            e.cout_facture_usd = cout_facture(releve)
            raise
        marquer_plafond(r["trace"])
        return {"reponse": r["reponse"], "aide": r.get("aide"), "sources": [
                    {"titre": s["id"], "etablissement": None, "ville": None, "source": s["source_id"], "score": None,
                     "texte": ""} for s in r["sources"]],
                "source_positions": [], "usage": releve.par_modele(), "appels": [vars(a) for a in releve.appels],
                "cout_facture_usd": cout_facture(releve), "cache": releve.cache_par_modele(),
                "trace": r["trace"], "modele": self.modele}


VERSION = V2J
