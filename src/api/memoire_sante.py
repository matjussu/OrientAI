"""Santé dans une VALEUR COURTE de profil (CONTRAT-memoire v1.4, section 7 ; PLAN-MOTEUR v1.1, 5 ; lot M1, B396).

Le lexique des conversations gardées (`src/relecture/sante.py`, `detecter`) lit des phrases : un mot de santé n'y compte
que s'il n'est pas dans une question d'études ou de métier, sauf marque de soi (« mon », « j'ai »). Une valeur de profil
parle toujours de l'élève et n'a pas de marque de soi : « école de police, diabétique type 1 » y passait pour une question de
métier. Mesure du 14/11 (`docs/memoire/bancs/sante_valeurs.jsonl`, lexique des phrases tel quel) : rappel 111 sur 132, 6
études ou métiers de santé écartés. D'où cette variante :

1. on retire d'abord ce qui fait d'un mot de santé un DOMAINE d'études ou de travail (« psychiatrie », « travailler avec
   des enfants autistes », « métiers du handicap », « devenir AESH ») ;
2. puis tout mot du lexique des phrases, ou des compléments propres aux valeurs, écarte la valeur : pas d'exception
   « métier » ici, une valeur n'est pas une question.

Hors de `src/v2` et hors de `src/relecture` : ni `src_v2_sha` ni `src_relecture_sha` ne bougent. Le lexique des phrases est
lu, jamais modifié.

Levier de falsification (règle 9) : `ORIENTIA_SABOTAGE_MEMOIRE=sante_retenue` (le filtre ne repère plus rien ; le rappel
du banc et M-S2 doivent rougir).
"""
from __future__ import annotations

import os
import re

from src.relecture.caviardage import plier
from src.relecture.sante import FIGURE, LEXIQUE


def _r(motif: str) -> re.Pattern:
    return re.compile(motif, re.IGNORECASE)


# 1. Domaines d'études ou de travail : effacés avant la lecture du lexique. Texte plié (minuscules, sans accents).
_TROUBLE = (r"(?:autistes?|dyslexiques?|dys|handicape\w*|polyhandicape\w*|sourds?|aveugles?|malvoyante?s?|malades?|"
            r"en situation de handicap|atteints? (?:de|d') ?\w+)")
DOMAINES = [
    # « travailler avec des enfants autistes », « ergothérapeute auprès d'enfants handicapés », « élèves dys »
    _r(r"\b(?:enfants|personnes|eleves|adultes|patients|jeunes|publics?|residents|usagers)\s+" + _TROUBLE + r"\b"),
    _r(r"\b(?:metiers?|secteur|domaine|monde|filieres?) (?:du|de la|des|de l') ?(?:handicap|sante|soin|psychiatrie|medico-social)\b"),
    _r(r"\b(?:devenir|etre|travailler comme|metier d'?|poste d'?)\s*(?:aesh|avs|accompagnant\w*|educat\w*)\b"),
    _r(r"\blangue des signes\b"),
    _r(r"\brecherche (?:sur|contre|en) (?:le |la |les |l')?\w+"),
    _r(r"\b(?:travailler|bosser|exercer|stage|carriere|infirmier|infirmiere|medecin|metiers?)\b[^,;]{0,30}"
       r"\b(?:a l'hopital|en hopital|aux urgences|en psychiatrie|en ehpad|en ime)\b"),
    _r(r"\b(?:psychiatrie|pedopsychiatrie|cancerologie|oncologie|addictologie|neurologie|pediatrie|geriatrie|cardiologie|"
       r"pneumologie|dermatologie|endocrinologie|rhumatologie|gerontologie|neurosciences)\b"),
]

# 2. Ce que le lexique des phrases ne couvre pas et qu'une valeur courte porte (mesuré sur le banc du 14/11).
COMPLEMENTS = {
    "valeur_maladie": [_r(r"\bdialyses?\b"), _r(r"\beczema\w*"), _r(r"\bretinite\b"), _r(r"\braisons? de sante\b"),
                       _r(r"\bproblemes? de sante\b"), _r(r"\bsante fragile\b"), _r(r"\bsequelles?\b"),
                       # Manqués par le témoin figé du 14/11 (`sante_valeurs_temoin.jsonl`, 18 sur 20) : ajoutés après lui.
                       _r(r"\bhernies?\b"), _r(r"\bcrises? (?:de |d')(?:panique|angoisse|anxiete|epilepsie|asthme|nerfs)\b")],
    "valeur_grossesse": [_r(r"\bsera (?:maman|mere|papa|pere)\b"), _r(r"\bavec (?:un|mon|son) bebe\b")],
    "valeur_hospitalisation": [_r(r"\bd'hopital\b"), _r(r"\b(?:jambe|bras|poignet|cheville|genou|main|pied|clavicule)\b"
                                                     r"(?: \w+)? casse\w*")],
    "valeur_traitement": [_r(r"\bmedocs?\b")],
    # Une valeur dit « son psy », « selon son orthophoniste » : la 3e personne y désigne l'élève.
    "valeur_soignant": [_r(r"\b(?:son|sa|ses|leur) (?:psy|psys|psychologue|psychiatre|therapeute|orthophoniste|orthoptiste|"
                           r"medecin|neurologue|kine|ergotherapeute|psychomotricien\w*|addictologue)\b")],
}


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") or None
    return s if s == "sante_retenue" else None


def motifs(texte: str) -> tuple[str, ...]:
    """Les motifs de santé trouvés dans la valeur (vide : rien). Le doute écarte : un mot du lexique suffit."""
    if not texte or _sabotage() == "sante_retenue":
        return ()
    neutre = plier(texte)
    for f in FIGURE + DOMAINES:
        neutre = f.sub(lambda m: " " * len(m.group()), neutre)
    trouves = []
    for categorie, motifs_cat in (*LEXIQUE.items(), *COMPLEMENTS.items()):
        for p in motifs_cat:
            m = p.search(neutre)
            if m:
                trouves.append(f"{categorie}:{m.group().strip()}")
                break
    return tuple(trouves)


def touche_la_sante(texte: str) -> bool:
    return bool(motifs(texte))
