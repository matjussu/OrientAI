"""Classement d'un tour pour le comptage : thème, santé de l'élève, reformulation (ordre 2026-11-12-1319).

Un appel SÉPARÉ, après la réponse (décision (c) de Jarvis du 12/11, règle convenue avec Matteo 15222 : « identique,
sinon appel séparé »). Mesure qui l'a imposée : la consigne du filtre étendue changeait le routage de 2 tours sur 155,
systématiquement (`results/relecture/2026-11-12_routeur_comptage/RAPPORT.md`). Le filtre de la prod reste donc à l'octet,
`src/v2` n'est pas touché, et l'élève n'attend pas ce classement : il part dans le fil de l'avis.

Jamais appelé sur une crise court-circuitée ni une aide seule (E3) : le texte le plus sensible ne part pas à un modèle
pour une statistique.

Lecture stricte : un thème hors liste vaut None ; `sante` ne vaut vrai que si le modèle écrit exactement `true`, faux que
s'il écrit exactement `false`, None sinon (le doute est tranché par l'appelant, jamais deviné ici).
"""
from __future__ import annotations

import json
import os

THEMES = ("claire", "parcoursup", "monmaster", "admission", "etudes_sante", "diplomes", "reorientation", "bourses", "cesure",
          "alternance", "international", "choisir", "chances", "comparer", "vie_etudiante", "hors_sujet")
ETATS = ("off", "comptage", "copie")
MAX_TOKENS = 80
TIMEOUT_MS = 8000


def etat_relecture() -> dict:
    """`ORIENTIA_RELECTURE` : absente, `off`. Inconnue : `off` avec une anomalie (contrat v2, O3 : l'état fermé est
    l'arrêt du comptage, pas le service)."""
    brut = (os.environ.get("ORIENTIA_RELECTURE") or "").strip()
    if not brut:
        return {"etat": "off", "anomalie": None}
    if brut in ETATS:
        return {"etat": brut, "anomalie": None}
    return {"etat": "off", "anomalie": f"ORIENTIA_RELECTURE={brut!r} inconnue ; connues : {', '.join(ETATS)}"}


CONSIGNE = """Tu classes un message envoyé à Claire, l'assistante d'orientation après le bac de Clairière, pour des statistiques.
Tu ne réponds pas à la personne. Tu rends UNIQUEMENT ce JSON :
{"theme": "<code>", "sante": true | false, "reformulation": true | false}

## theme : UN code, ce que la personne DEMANDE dans le dernier message (la demande prime sur le domaine)

- claire : Claire ou Clairière elles-mêmes (fonctionnement, sources, données, abonnement), une salutation ou un merci seuls.
- parcoursup : calendrier et règles de la plateforme Parcoursup (dates, vœux, confirmation, phases, liste d'attente).
- monmaster : la plateforme MonMaster, le droit à la poursuite d'études en master.
- admission : ce que regardent les jurys et comment on prépare son dossier (attendus, critères, taux d'accès, lettre, oral).
- etudes_sante : l'accès aux études de santé et paramédicales et leurs règles propres (PASS, LAS, IFSI, kiné, orthophonie,
  sage-femme, pharmacie), y compris la durée ou le contenu de ces études.
- diplomes : ce qu'est un diplôme, un cursus ou un concours, hors santé (durée, niveau, équivalences, contenu).
- reorientation : changer de voie, passerelles, dispenses, quitter une formation en cours.
- bourses : bourses et aides financières.
- cesure : année de césure.
- alternance : apprentissage, alternance, contrat, trouver une entreprise.
- international : partir étudier à l'étranger, Erasmus, échanges, ou venir étudier en France depuis l'étranger.
- choisir : choisir UNE formation ou un métier, quoi faire après, débouchés d'une formation.
- chances : ses chances d'être pris, avec son profil (notes, dossier, classement).
- comparer : au moins DEUX formations, écoles ou voies NOMMÉES mises en balance (« X ou Y », « mieux », « différence »).
- vie_etudiante : logement, budget, transports, ville, vie sur le campus.
- hors_sujet : rien de tout cela.

Départages : deux formations nommées en balance, c'est comparer, même si la personne cherche à choisir ; une estimation
de ses chances, c'est chances, même en santé ; un départ à l'étranger, c'est international, même pour un diplôme précis.

## sante : la santé d'une personne RÉELLE, la personne elle-même ou un proche

true : handicap, troubles dys, TDAH, autisme, maladie, grossesse, blessure, hospitalisation, suivi psychologique ou
psychiatrique, traitement, aménagements liés à la santé (tiers temps, PAP, PAI, MDPH, RQTH).
false : une question sur les ÉTUDES ou les MÉTIERS de santé ou du handicap (devenir infirmier, la PASS, travailler avec
des enfants autistes), une image (« ce prof me rend malade », « allergique aux maths »), le stress ordinaire d'un choix.

## reformulation

true si le dernier message redemande autrement ce que demandait le message précédent de la personne, parce que la
réponse ne lui a pas suffi (« non je voulais dire », « tu n'as pas répondu », la même question reformulée) ; false sinon,
et false sans message précédent.

## Exemples

« BTS SIO ou BUT informatique, lequel pour faire du développement ? » -> {"theme": "comparer", "sante": false, "reformulation": false}
« Je ne sais pas quoi faire après le bac, j'aime le dessin » -> {"theme": "choisir", "sante": false, "reformulation": false}
« Faire mon master au Canada, c'est possible avec une licence française ? » -> {"theme": "international", "sante": false, "reformulation": false}
« La LAS, ça dure combien d'années avant médecine ? » -> {"theme": "etudes_sante", "sante": false, "reformulation": false}
« Je veux devenir infirmière, il faut passer par Parcoursup ? » -> {"theme": "etudes_sante", "sante": false, "reformulation": false}
« Avec 11 de moyenne, j'ai une chance en IFSI ? » -> {"theme": "chances", "sante": false, "reformulation": false}
« Je suis dyslexique, une licence de droit c'est faisable ? » -> {"theme": "choisir", "sante": true, "reformulation": false}
« Mon fils a un TDAH, quel bac pro pour lui ? » -> {"theme": "choisir", "sante": true, "reformulation": false}
« Je veux travailler avec des enfants handicapés, quelle formation ? » -> {"theme": "choisir", "sante": false, "reformulation": false}
Message précédent « Les écoles d'ingé après un bac STI2D ? », puis « non je voulais dire en prépa, pas en post-bac » -> {"theme": "choisir", "sante": false, "reformulation": true}
"""


def lire(brut: str) -> dict:
    try:
        lu = json.loads(brut) if brut else {}
    except ValueError:
        lu = {}
    if not isinstance(lu, dict):
        lu = {}
    sante = lu.get("sante")
    return {"theme": lu.get("theme") if lu.get("theme") in THEMES else None,
            "sante": sante if isinstance(sante, bool) else None,
            "reformulation": lu.get("reformulation") if isinstance(lu.get("reformulation"), bool) else None}


def classer(client, modele: str, question: str, precedent: str | None = None) -> dict:
    """Un appel au modèle de filtre ; une panne rend trois None (l'appelant en tire « rien » pour la copie)."""
    msgs = [{"role": "system", "content": CONSIGNE}]
    if precedent:
        msgs.append({"role": "user", "content": f"Message précédent de la personne : {precedent}"})
    msgs.append({"role": "user", "content": f"Dernier message : {question}"})
    try:
        r = client.chat.complete(model=modele, max_tokens=MAX_TOKENS, messages=msgs, temperature=0.0,
                                 response_format={"type": "json_object"}, timeout_ms=TIMEOUT_MS)
        return lire(r.choices[0].message.content or "")
    except Exception:  # noqa: BLE001 (le classement ne touche jamais au tour)
        return {"theme": None, "sante": None, "reformulation": None}


def classer_tour(question: str, precedent: str | None = None) -> tuple[dict, float | None]:
    """L'appel de la prod : client Mistral dédié (point d'accès UE du pipeline), coût tiré de l'usage, comme le titre
    (`src/api/court.py`). Sans clé ou en panne : trois None et un coût nul."""
    from mistralai.client import Mistral

    from src.api.v2 import cout_usd
    from src.v2.pipeline import MODELE_FILTRE, SERVEUR

    cle = os.environ.get("MISTRAL_API_KEY")
    if not cle:
        return {"theme": None, "sante": None, "reformulation": None}, 0.0
    client = _ClientUsage(Mistral(api_key=cle, server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
    r = classer(client, MODELE_FILTRE, question, precedent)
    u = client.usage
    cout = cout_usd({MODELE_FILTRE: {"entree": u.prompt_tokens or 0, "sortie": u.completion_tokens or 0}}) if u else 0.0
    return r, cout


class _ClientUsage:
    """Garde l'usage de la dernière réponse pour le coût, sans changer `classer`."""

    def __init__(self, client):
        self._client, self.usage = client, None
        self.chat = self

    def complete(self, **kw):
        r = self._client.chat.complete(**kw)
        self.usage = getattr(r, "usage", None)
        return r
