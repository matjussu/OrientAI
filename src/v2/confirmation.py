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


OUI = re.compile(r"\b(?:ou+i+|ouais|ouaip|oue|yes|yep|ok|oki|okay|dac|dacc|d'acc|d'accord|daccord|exact|exactement|c'est ca|"
                 r"c'est bien ca|vas-y|vas y|mets a jour|met a jour|tu peux mettre a jour|je confirme|confirme|bien sur|"
                 r"tout a fait|effectivement|carrement|absolument|volontiers|c'est bon|voila)\b")
# Une négation n'importe où : refus (le message ne commence pas forcément par « non »).
NEGATION = re.compile(r"\b(?:non|nan|nope|pas|ne change|laisse|garde|annule|enfin non|je sais pas|je sais plus|peut-etre|"
                      r"bof|oui et non)\b")
# Autrui, règle de STRUCTURE et pas liste (option A de Jarvis, 14/11, après le témoin figé 2 : « ma meilleure amie » et
# « mon coloc » passaient la liste fermée, 2 faux oui sur 12). Un faux oui est l'erreur grave, un refus à tort est sans
# danger (règle de Matteo) : dans le doute, ce message parle de quelqu'un d'autre.
_POSSESSIF = r"(?:mon|ma|mes|ton|ta|tes|son|sa|ses|notre|nos|votre|vos|leur|leurs)"
_ROLE = (r"(?:frere|freres|soeur|soeurs|fils|fille|filles|enfant|enfants|cousin|cousins|cousine|cousines|copain|copains|"
         r"copine|copines|ami|amis|amie|amies|pote|potes|coloc\w*|neveu|neveux|niece|nieces|eleve|eleves|etudiant\w*|"
         r"parent|parents|pere|mere|papa|maman|oncle|tante|grand-pere|grand-mere|grands-parents|mari|femme|conjoint\w*|"
         r"voisin\w*|filleul\w*|collegue\w*|camarade\w*|cadet\w*|aine\w*|jumeau\w*|jumelle\w*|fiance\w*|marraine|parrain|"
         r"tuteur|tutrice|patron\w*|client\w*|mec|meuf|gamin\w*|petit|petite|proche\w*|beau-frere|belle-soeur|"
         r"demi-frere|demi-soeur|belle-fille|beau-fils)")
AUTRUI = re.compile(
    r"\bpour (?:" + _POSSESSIF + r"|un|une|des|le|la|les|l'|lui|elle|eux|elles|quelqu'un)\b"     # « pour ma cousine », « pour lui »
    r"|\bc'est pour (?!moi\b)"                                                                   # « c'est pour mon coloc »
    r"|\b" + _POSSESSIF + r"\s+(?:[\w'-]+\s+){0,2}" + _ROLE + r"\b"                              # « ma meilleure amie »
    r"|\b(?:il|elle|ils|elles) (?:est|sont|veut|veulent|fait|font|va|vont|cherche\w*|vise\w*|aimerai\w*|voudrai\w*|"
    r"etudie\w*|habite\w*|a|ont)\b"                                                              # « elle est en BTS »
    r"|\b(?:quelqu'un d'autre|une autre personne|un ami|une amie|un camarade|une camarade)\b"
    # Témoin 3 (« ouais je demandais pour Léa », 1 faux oui sur 15) : toute demande faite « pour » quelqu'un.
    r"|\bje (?:demande|demandais|me renseigne|me renseignais|pose la question|posais la question|cherche|cherchais)\w* pour\b")
# « pour Léa », « c'est Inès » : un mot à majuscule après « pour » ou « c'est », lu sur le message d'origine (le pliage
# efface la casse). Refuse aussi « pour Bordeaux » : un refus à tort, sans danger (décision de Jarvis du 14/11).
PRENOM = re.compile(r"\b(?:pour|[Cc]['\u2019]est)\s+[A-ZÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ][a-zà-ÿ'-]+")


def lire(message: str) -> str | None:
    """None : le message vaut un oui à la proposition. Sinon le motif du refus, `sans_oui` ou `autrui` (5.5.3, journal)."""
    if os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") == "confirmation_libre":
        return None          # levier de falsification (PLAN-MOTEUR 7) : tout vaut oui ; jamais en prod
    t = _plier(message or "")
    # Dans l'ordre du contrat : condition 2 (un oui, sans négation, ne commence pas par « non »), puis condition 3.
    if not t or t.startswith(("non", "nan")) or NEGATION.search(t) or not OUI.search(t):
        return "sans_oui"
    if AUTRUI.search(t) or PRENOM.search(message):
        return "autrui"
    return None
