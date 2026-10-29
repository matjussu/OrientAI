"""La v2i servie en prod, jouée par le lanceur multi-version (banc de recette, ordre 2026-10-12-1748, go de Matteo 12174).

Le service est construit par `src.api.v2.demarrer()`, la fonction même de la prod : mêmes outils (fil, métiers v0.6,
sources par lien), même pipeline (prompt v6, échéance 120 s, connaissance, conversation), même mémoire par
conversation, et surtout même contrôle d'empreintes : `verifier_empreintes` refuse de démarrer si `src/v2`, le prompt,
la base C ou le corpus diffère de `ATTENDU` (lève `V2Indisponible`). Aucune copie de la construction ici, donc rien qui
puisse diverger de la prod sans que la garde le voie.

La base est lue à `ORIENTIA_BASE_C_PATH` (sous `railway run`, la variable de prod pointe le volume : la poser sur la copie
locale de la base mesurée). Un seul fil (une seule conversation à la fois, comme le protocole du 25/09, section 2).
Coût : le tarif facturé (`comptage.cout_facture`, cache compté, décision de Jarvis du 06/10) est rendu à chaque tour ;
le lanceur garde le plafond sur ce chiffre (`GARDE_FACTUREE`). Aucun banc payant sans go de Matteo."""
from __future__ import annotations

import threading

from src.eval.multiversion.comptage import cout_facture

# P6 du banc de recette (RECETTE-chiffrage.md, section 5) : arrêt à plus de 10 % de tours en erreur technique, sur les
# 79 tours du banc vertical (`battery_verticale.json`, sha f467374be3d7, relu le 12/10).
TOURS_PREVUS = 79
PART_ERREURS_MAX = 0.10


def _appels_cerveau(releve) -> list[dict] | None:
    """Une entrée par appel au cerveau chez Scaleway, échecs compris (`ClientCerveau`, `releve.fournisseurs`) : ce que
    le journal du tour de la prod écrit dans `appels`. `appels` ci-dessous ne garde que les appels aboutis ; un appel
    coupé par l'échéance n'y figure pas, ni le texte de son raisonnement (drapeau `ORIENTIA_BANC_RAISONNEMENT`, ordre
    2026-10-28-0840). None avec le client Mistral seul."""
    f = getattr(releve, "fournisseurs", None)
    return None if f is None else [dict(x) for x in f]


class V2I:
    nom = "v2i"
    fils = 1
    PAR_CONVERSATION = True
    GARDE_FACTUREE = True

    def __init__(self):
        from src.api import v2 as sv2
        from src.v2 import connaissance as kn
        from src.v2.pipeline import MODELE, MODELE_FILTRE
        if sv2.VERSION != "v2i":
            raise SystemExit(f"ORIENTIA_V2_VERSION={sv2.VERSION!r} : la version v2i du lanceur ne joue que la v2i")
        self.service = sv2.demarrer()      # V2Indisponible si une empreinte diffère d'ATTENDU
        self.modele = MODELE
        self.modeles = [MODELE, MODELE_FILTRE, kn.MODELE_EMBED]
        self._local = threading.local()

    def empreinte(self) -> dict:
        return {"version": self.nom, **self.service.empreinte}

    def _fil(self):
        if getattr(self._local, "pipeline", None) is None:
            self._local.client, self._local.pipeline = self.service.fabriquer()
        return self._local.client, self._local.pipeline

    @staticmethod
    def arret(tours: list[dict]) -> str | None:
        """P6 : plus de 10 % des tours prévus en erreur technique (exception ou réponse vide). Les garanties rouges et
        les secours ne sont pas des erreurs techniques : ils sont comptés au rapport, ils n'arrêtent pas le banc."""
        pannes = [f"{t['id']}.{t['turn']}" for t in tours if t.get("error")]
        if len(pannes) > PART_ERREURS_MAX * TOURS_PREVUS:
            return f"{len(pannes)} tours en erreur technique (> 10 % de {TOURS_PREVUS}) : {', '.join(pannes[:5])}"
        return None

    def ask(self, question: str, history: list[dict], conversation: str | None = None) -> dict:
        from src.v2.pipeline import EtatConversation
        client, pipeline = self._fil()
        releve = client.nouveau_releve()
        etat = (self.service.memoire.etat(conversation) if conversation
                else EtatConversation(historique=list(history)))
        try:
            r = pipeline.repondre(question, etat)
        except Exception as e:
            e.usage, e.appels = releve.par_modele(), [vars(a) for a in releve.appels]
            e.cout_facture_usd = cout_facture(releve)
            e.appels_cerveau = _appels_cerveau(releve)
            raise
        return {"reponse": r["reponse"], "sources": [
                    {"titre": s["id"], "etablissement": None, "ville": None, "source": s["source_id"], "score": None,
                     "texte": ""} for s in r["sources"]],
                "source_positions": [], "usage": releve.par_modele(), "appels": [vars(a) for a in releve.appels],
                "cout_facture_usd": cout_facture(releve), "cache": releve.cache_par_modele(),
                "appels_cerveau": _appels_cerveau(releve), "trace": r["trace"], "modele": self.modele}


VERSION = V2I
