"""Le oui écrit de l'élève à une proposition (CONTRAT-memoire v1.4, 5.5.3, conditions 2 et 3 ; lot M1, B410).

Le code, pas le modèle, décide qu'un message de l'élève confirme une proposition du tour précédent. Deux listes fermées :
un marqueur du **oui**, et aucun marqueur d'**autrui** (« oui, c'est pour mon frère » répond à « ou tu demandes pour
quelqu'un d'autre ? », ce n'est pas un oui pour sa fiche). Une négation n'importe où refuse aussi : « ok pour la réponse mais
garde Lyon » porte un oui et n'en est pas un. Dans le doute, on refuse : un refus à tort est sans danger (rien ne change,
l'élève corrige dans Mon compte), un oui accepté à tort change sa fiche.

Banc hors ligne écrit avant ce code : `docs/memoire/bancs/oui_autrui.jsonl` (59 réponses, 14/11). Les conditions 1 et 4
(proposition en attente, avis sûr) sont tenues par l'appelant (lot M2).
"""
from __future__ import annotations

import os
import re
import unicodedata


def _plier(texte: str) -> str:
    # « œ » et « æ » n'ont pas de décomposition : sans ce remplacement, « sœur » devient « sur » et échappe au marqueur
    # d'autrui (faux oui trouvé par le banc, OA-62, 14/11).
    texte = texte.replace("’", "'").replace("œ", "oe").replace("Œ", "OE").replace("æ", "ae").replace("Æ", "AE")
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", t.lower()).strip()


OUI = re.compile(r"\b(?:ou+i+|ouais|ouaip|oue|yes|yep|ok|oki|okay|dac|dacc|d'accord|daccord|exact|exactement|c'est ca|"
                 r"c'est bien ca|vas-y|vas y|mets a jour|met a jour|tu peux mettre a jour|je confirme|confirme|bien sur|"
                 r"tout a fait|effectivement|carrement|absolument|volontiers|c'est bon|voila)\b")
# Une négation n'importe où : refus (le message ne commence pas forcément par « non »).
NEGATION = re.compile(r"\b(?:non|nan|nope|pas|ne change|laisse|garde|annule|enfin non|je sais pas|je sais plus|peut-etre|"
                      r"bof|oui et non)\b")
# « mes parents » manquait : faux oui du témoin figé du 14/11 (`oui_autrui_temoin.jsonl`, OT-30), d'où la famille entière.
AUTRUI = re.compile(r"\b(?:(?:mon|ma|mes|notre|nos) (?:petit |petite |grand |grande |demi-|beau-|belle-)?(?:frere|freres|soeur|"
                    r"soeurs|fils|fille|filles|enfant|enfants|cousin|cousins|cousine|cousines|copain|copine|ami|amis|amie|amies|"
                    r"pote|potes|neveu|niece|eleve|eleves|parents|pere|mere|papa|maman|oncle|tante|grand-pere|grand-mere|"
                    r"grands-parents|mari|femme|conjoint|conjointe|voisin|voisine|filleul|filleule|collegue)|(?:un|une) (?:ami|amie|"
                    r"pote|camarade|copain|copine|proche|connaissance)|pour lui|pour elle|pour eux|pour elles|quelqu'un d'autre|"
                    r"une autre personne)\b")


def lire(message: str) -> str | None:
    """None : le message vaut un oui à la proposition. Sinon le motif du refus, `sans_oui` ou `autrui` (5.5.3, journal)."""
    if os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") == "confirmation_libre":
        return None          # levier de falsification (PLAN-MOTEUR 7) : tout vaut oui ; jamais en prod
    t = _plier(message or "")
    if not t or t.startswith(("non", "nan")) or NEGATION.search(t) or not OUI.search(t):
        return "autrui" if AUTRUI.search(t) and OUI.search(t) and not t.startswith(("non", "nan")) else "sans_oui"
    if AUTRUI.search(t):
        return "autrui"
    return None
