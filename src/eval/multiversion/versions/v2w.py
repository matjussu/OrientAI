"""La v2w (mémoire de l'élève, ordre 2026-11-14-1900, CONTRAT-memoire v1.5) jouée par le lanceur multi-version, pour le
scénario de Matteo en réel et la mesure de fin (PLAN-MOTEUR v1.1, section 8). Même construction que la v2v ; `demarrer()`
refuse si une empreinte diffère d'`ATTENDU_V2W`.

Ce que le banc ajoute au service :
- `memoire` (écrite à l'avance, figée dans le dossier du banc avant le premier tour) passe par la même lecture que la
  route (`src/api/memoire.lire`, classe `gratuit`, billet présent, puis `pour_le_cerveau`) ; sans `memoire` (A), le tour
  est celui d'un compte sans mémoire ;
- la fin du tour comme le service (`finir_tour` : propositions en attente, dernier tour servi, échéances dites) ;
- l'avis du tour est compté « sûr » quand le tour n'est pas sensible : le banc ne joue pas le classement (supposé, écrit
  dans la REGLE du banc ; un tour classé santé en prod rendrait le oui écrit du tour suivant impossible) ;
- `trace["memoire"]` : départ, changements, propositions, journal, Ma liste, et `done` tel que le site le recevrait.
Arrêt automatique après la 1re conversation jouée si une conversation avec `memoire` n'a pas `trace.memoire` ou
`trace.profil_avant` (leçon de l'incident du 29/10, règle de Matteo 13779). Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2v import V2V


class V2W(V2V):
    nom = "v2w"
    version_exigee = "v2w"
    MEMOIRE = True          # le lanceur passe `item["memoire"]` à `ask`

    def ask(self, question: str, history: list[dict], conversation: str | None = None, memoire=None) -> dict:
        from src.api import memoire as mem
        from src.eval.multiversion.comptage import cout_facture
        from src.v2 import memoire as vm
        from src.v2.pipeline import EtatConversation
        client, pipeline = self._fil()
        releve = client.nouveau_releve()
        etat = (self.service.memoire.etat(conversation) if conversation
                else EtatConversation(historique=list(history)))
        lecture = mem.lire(memoire, classe="gratuit", avec_billet=True) if memoire is not None else None
        try:
            r = pipeline.repondre(question, etat, memoire=mem.pour_le_cerveau(lecture))
        except Exception as e:
            e.usage, e.appels = releve.par_modele(), [vars(a) for a in releve.appels]
            e.cout_facture_usd = cout_facture(releve)
            raise
        tour = etat.tour_memoire
        trace = r["trace"]
        if tour is not None:
            sensible = bool(tour.sensible)
            trace["memoire"] = {"lue": bool(lecture and lecture.lue), "depart": tour.depart.regle,
                                "changements": tour.liste_changements(), "propositions": list(tour.propositions),
                                "journal": list(tour.journal), "liste_ajouts": list(tour.liste_ajouts),
                                "liste_retraits": list(tour.liste_retraits),
                                "done": mem.done_memoire(lecture, tour, sensible) if lecture is not None else None}
            tour_id = f"t{len(etat.messages_eleve):03d}{(conversation or 'x')[-12:]}"
            vm.finir_tour(tour, etat, tour_id, r["reponse"])
            if not sensible:
                etat.avis_surs.append(tour_id)
        return {"reponse": r["reponse"], "aide": r.get("aide"), "sources": [
                    {"titre": s["id"], "etablissement": None, "ville": None, "source": s["source_id"], "score": None,
                     "texte": ""} for s in r["sources"]],
                "source_positions": [], "usage": releve.par_modele(), "appels": [vars(a) for a in releve.appels],
                "cout_facture_usd": cout_facture(releve), "cache": releve.cache_par_modele(),
                "trace": trace, "modele": self.modele}

    @staticmethod
    def arret(run_tours: list[dict]) -> str | None:
        """PLAN-MOTEUR 8.3 : l'artefact attendu manque dès un tour avec mémoire : arrêt du banc."""
        for t in run_tours:
            if t.get("avec_memoire") and not t.get("error"):
                tr = t.get("trace") or {}
                if "memoire" not in tr or "profil_avant" not in tr:
                    return f"{t.get('id')}.{t.get('turn')} : trace.memoire ou trace.profil_avant absent (PLAN-MOTEUR 8.3)"
        return None


VERSION = V2W
