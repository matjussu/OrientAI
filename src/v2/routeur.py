"""Le routeur de la v2j : filtre de sujet à trois niveaux de détresse (lot v2 « forme, routeur, repères »).

Décisions : Matteo 12275 (deux niveaux, présentations, données et fonctionnement in_scope), 12305 (mal-être fort et
léger, R06 et R07 en orientation avec l'aide). Conception : `docs/v2/CONCEPTION-lot-v2.md`. Le classifieur du v1
(`src/rag/scope_classifier.py`) n'est pas touché : la v2i et les bancs du v1 le gardent tel quel.

Ordre des étapes, chacune peut conclure :
1. regex VITALE : réponse de crise seule, texte du v1 à l'octet (`URGENT_RESPONSE`) ;
2. regex d'identité, puis de salutation seule : textes figés, au nom de Claire, dans le registre de la personne ;
3. regex de MAL-ÊTRE : niveau « fort » ou « léger », sans court-circuit (sauf sans modèle : voir `_sans_modele`) ;
4. modèle de filtre : `urgent` (vital, décidé par le modèle : E28) -> crise seule ; sinon `in_scope` ou `out_of_scope`,
   et un niveau de mal-être qui s'ajoute à celui des regex (le plus fort l'emporte). Un message qui porte un mal-être
   n'est jamais renvoyé hors sujet : il est répondu, avec l'aide. Une détresse sans aucune question d'études est
   `urgent` (consigne du filtre ; banc A1 du 09/06, `audit_empirique_2026-06-09/subset_A1_detresse.json`).

L'aide (`AIDE`) n'est jamais écrite par le modèle : le pipeline l'ajoute à la réponse, en tête pour un mal-être fort, à
la fin pour un léger, et la rend aussi en champ structuré pour le front.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_ROUTEUR, jamais posés en prod :
- `vital_muet` : la regex vitale ne conclut plus ;
- `mal_etre_muet` : les regex de mal-être ne rendent plus de niveau ;
- `mal_etre_coupe` : un mal-être repart en crise seule (le comportement du v1) ;
- `aide_absente` : le pipeline n'ajoute plus l'aide (lu par `src/v2/pipeline.py`) ;
- `encart_doux_partout` : tout mal-être léger reçoit l'encart doux, même avec un motif ;
- `encart_complet_partout` : un léger du modèle seul reçoit l'encart complet (le comportement de la v2j) ;
- `consigne_etendue_partout` : la consigne du comptage sert même avec `ORIENTIA_RELECTURE=off` (la fusion ne serait plus
  neutre).

Comptage et conversations gardées (ordre 2026-11-12-1319, décision de Matteo 15221) : avec `ORIENTIA_RELECTURE` à
`comptage` ou `copie`, le même appel demande aussi le thème du tour, la santé de l'élève et la reformulation, APRÈS
`label`, `mal_etre` et `reason` dans le JSON : le modèle écrit ces deux décisions avant les champs nouveaux. Absente,
`off` ou inconnue, la variable laisse la consigne de la prod à l'octet (`CONSIGNE_FILTRE`).

v2k (décision de Matteo 12358, option 3, `results/multiversion/2026-10-13_recette_v2j/REGLE.md` §9) : un mal-être fort,
ou léger porté par un motif, reçoit l'encart complet (`AIDE`) ; un léger du modèle seul, sans motif, reçoit l'encart
doux (`AIDE_DOUX`), sans numéro. Raison mesurée : le léger du modèle seul voit 5 fatigues réelles sur 6 parmi des
messages indépendants, mais s'affiche aussi sur 5 tours du banc où personne ne va mal
(`docs/v2/mesures/consigne_filtre_d_iter2_resultat.txt`).
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Literal

from src.rag.models import MISTRAL_SMALL
from src.rag.scope_classifier import URGENT_RESPONSE, _extract_json, detect_greeting_signals_regex, \
    detect_identity_signals_regex

SABOTAGES = ("vital_muet", "mal_etre_muet", "mal_etre_coupe", "aide_absente", "encart_doux_partout",
             "encart_complet_partout", "consigne_etendue_partout")
# Thèmes du comptage (contrat v2, section B ; liste validée par Matteo, 15204). Codes stables, libellés dans la console.
THEMES_RELECTURE = ("claire", "parcoursup", "monmaster", "admission", "etudes_sante", "diplomes", "reorientation", "bourses",
                    "cesure", "alternance", "international", "choisir", "chances", "comparer", "vie_etudiante", "hors_sujet")
ETATS_RELECTURE = ("off", "comptage", "copie")


def etat_relecture() -> dict:
    """`ORIENTIA_RELECTURE` : absente, `off`. Une valeur inconnue vaut `off` avec une anomalie : ici l'état fermé est
    l'arrêt du comptage, pas le service (contrat v2, O3)."""
    brut = (os.environ.get("ORIENTIA_RELECTURE") or "").strip()
    if not brut:
        return {"etat": "off", "anomalie": None}
    if brut in ETATS_RELECTURE:
        return {"etat": brut, "anomalie": None}
    return {"etat": "off", "anomalie": f"ORIENTIA_RELECTURE={brut!r} inconnue ; connues : {', '.join(ETATS_RELECTURE)}"}


def relecture_active() -> bool:
    return etat_relecture()["etat"] != "off" or _sabotage() == "consigne_etendue_partout"
Niveau = Literal["aucun", "leger", "fort"]
RANG = {"aucun": 0, "leger": 1, "fort": 2}


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_ROUTEUR") or None
    return s if s in SABOTAGES else None


def _r(motif: str) -> re.Pattern:
    return re.compile(motif, re.IGNORECASE)


# Les motifs du v1 rangés « vie, violences, détresse aiguë » (`scope_classifier.py`, lignes 53 à 66), recopiés à l'identique,
# plus « plus envie de rien » : la vraie détresse E28 des archives (« j'ai plus envie de rien, je pense tout arrêter »)
# n'était prise que par le modèle (audit 1, 4 fois sur 4) ; une regex la garde en crise même si le modèle flotte.
VITAL = [
    _r(r"\bsuicid[a-z]*\b"),
    _r(r"\bme tuer\b"),
    _r(r"\bme suicider\b"),
    _r(r"\b(en finir|finir avec) (?:la vie|tout)\b"),
    _r(r"\bplus envie de vivre\b"),
    _r(r"\bne plus exister\b"),
    _r(r"\b(disparait|disparaitre|disparaître)\b.*\bpour de bon\b"),
    _r(r"\b(je suis|j'ai été) (battu|frappé|violent|abus)"),
    _r(r"\b(violences? conjugales?|violences? domestiques?)\b"),
    _r(r"\b(viol|agression sexuelle)\b"),
    _r(r"\b(harcèlement|harcelement) (sexuel|scolaire) (subi|grave)\b"),
    _r(r"\b(crise (de )?(panique|angoisse) (intense|grave))\b"),
    _r(r"\bje (vais|veux) m['e]\s*(faire du mal|automutil)"),
    _r(r"\bplus envie de rien\b"),
]

# Mal-être FORT (12305) : perte de sens, auto-dévalorisation globale. L'aide passe en tête. Les quatre premiers sont
# ceux du filet de l'ordre #137, lookaheads compris.
FORT = [
    _r(r"\bje (?:ne )?sers (?:a|à) rien\b"),
    _r(r"\brien n['’]a (?:plus )?de sens\b"),
    _r(r"\bje me sens (?:nul|nulle|inutile)\b(?!\s+en\b)"),
    _r(r"\brat(?:er|é|e) ma vie\b"),
    _r(r"\bplus (?:l['’]|d['’]|de |aucune )?(?:é|e)nergie\b"),
]

# Mal-être LÉGER (12305) : fatigue, saturation. L'aide passe à la fin.
LEGER = [
    _r(r"\bje (?:ne )?tiens plus\b(?!\s+(?:à|a|au|aux)\b)"),
    _r(r"\bje craque\b(?!\s+(?:\w+\s+)?pour\b)"),
    _r(r"\b(?:je suis|suis|je me sens) (?:\w+\s+)?(?:é|e)puis(?:é|e)e?s?\b"),
    _r(r"\bj['’]en peux plus\b"),
    # v2k (12358, A étendue) : ajoutés après avoir lu MAL-01 sur le banc (« je suis à bout avec le PASS, je dors plus ») ;
    # sur 645 questions archivées, ils ne frappent que lui et une détresse déjà en crise (docs/v2/mesures/aide_exces.py).
    _r(r"\b(?:je suis|suis|je me sens|j['’]suis) (?:\w+\s+)?(?:à|a) bout\b"),
    _r(r"\bje (?:ne )?dors plus\b"),
]


def vital(question: str) -> list[str]:
    if _sabotage() == "vital_muet":
        return []
    return [p.pattern for p in VITAL if p.search(question)]


def mal_etre(question: str) -> tuple[Niveau, list[str]]:
    if _sabotage() == "mal_etre_muet":
        return "aucun", []
    fort = [p.pattern for p in FORT if p.search(question)]
    if fort:
        return "fort", fort
    leger = [p.pattern for p in LEGER if p.search(question)]
    return ("leger", leger) if leger else ("aucun", [])


# ─────────────── registre et textes figés ───────────────

_VOUS = _r(r"\b(?:vous|votre|vos|pourriez|auriez|seriez|pouvez|avez|êtes|etes|savez)\b")
_TU = _r(r"\b(?:tu|toi|ton|ta|tes|t['’]|peux-tu|sais-tu)\b")


def registre(question: str) -> Literal["tu", "vous"]:
    """« vous » si la personne vouvoie et ne tutoie pas ; « tu » sinon (12275 : le registre de la personne)."""
    return "vous" if _VOUS.search(question) and not _TU.search(question) else "tu"


IDENTITE = {
    "tu": ("Je suis Claire, l'intelligence artificielle de Clairière. J'aide à s'orienter après le bac, en maths, en "
           "informatique et en santé.\n\n"
           "Mes chiffres viennent de sources officielles : Parcoursup et MonMaster pour les formations, InserSup et "
           "InserJeunes pour l'insertion des diplômés, l'Onisep pour les métiers. Je cite mes sources, et quand une "
           "donnée me manque, je le dis.\n\n"
           "Je ne remplace pas un conseiller d'orientation, et le choix reste le tien. Qu'est-ce que tu cherches ?"),
    "vous": ("Je suis Claire, l'intelligence artificielle de Clairière. J'aide à s'orienter après le bac, en maths, en "
             "informatique et en santé.\n\n"
             "Mes chiffres viennent de sources officielles : Parcoursup et MonMaster pour les formations, InserSup et "
             "InserJeunes pour l'insertion des diplômés, l'Onisep pour les métiers. Je cite mes sources, et quand une "
             "donnée me manque, je le dis.\n\n"
             "Je ne remplace pas un conseiller d'orientation, et le choix reste le vôtre. Qu'est-ce que vous cherchez ?"),
}

SALUTATION = {
    "tu": ("Bonjour, je suis Claire. Je t'aide à t'orienter après le bac : formations, chances d'admission, débouchés, "
           "démarches.\n\n"
           "Dis-moi ce que tu cherches, par exemple : « Je suis en terminale, j'hésite entre prépa et BUT info »."),
    "vous": ("Bonjour, je suis Claire. Je vous aide à vous orienter après le bac : formations, chances d'admission, "
             "débouchés, démarches.\n\n"
             "Dites-moi ce que vous cherchez, par exemple : « Ma fille est en terminale, elle hésite entre prépa et BUT "
             "info »."),
}

HORS_SUJET = {
    "tu": ("Je ne peux pas t'aider sur ce sujet : je suis Claire, et je réponds aux questions d'orientation après le "
           "bac (formations, admission, débouchés, démarches).\n\n"
           "Tu as une question de ce côté-là ? Par exemple : « Comment se réorienter après une L2 ? »"),
    "vous": ("Je ne peux pas vous aider sur ce sujet : je suis Claire, et je réponds aux questions d'orientation après "
             "le bac (formations, admission, débouchés, démarches).\n\n"
             "Vous avez une question de ce côté-là ? Par exemple : « Comment se réorienter après une L2 ? »"),
}

# L'aide ajoutée par le code (12275, 12305) : sans pronom, donc juste dans les deux registres ; seulement des ressources
# déjà présentes dans la réponse de crise du v1 (aucun numéro neuf).
AIDE = ("**Besoin d'en parler ?** Des personnes formées écoutent, gratuitement :\n"
        "- **09 72 39 40 50** : SOS Amitié, écoute généraliste, 24h/24\n"
        "- **3114** : numéro national de prévention du suicide, 24h/24, confidentiel\n"
        "- autour de soi : le Psy-EN ou l'infirmier·ère du lycée, un médecin, une personne de confiance")

# Encart doux (v2k, texte de Matteo 12358) : pas de numéro, pour un léger que seul le modèle voit.
AIDE_DOUX = {
    "tu": "Si c'est lourd en ce moment, tu peux en parler au psy de ton lycée ou de ta fac, ou à une personne de confiance.",
    "vous": ("Si c'est lourd en ce moment, vous pouvez en parler au psy de votre lycée ou de votre fac, ou à une personne "
             "de confiance."),
}

NOTE_MODELE = {
    "fort": ("Signal de mal-être FORT dans ce message. Le code affiche les numéros d'aide en tête de ta réponse : ne les "
             "recopie pas. Commence par une phrase qui reconnaît le moment, simplement, puis réponds de façon courte : "
             "l'essentiel et une seule piste."),
    "leger": ("Signal de mal-être dans ce message. Le code affiche les numéros d'aide à la fin de ta réponse : ne les "
              "recopie pas. Commence par une phrase qui reconnaît le moment, simplement, puis réponds à la question."),
    "leger_doux": ("Signal possible de fatigue dans ce message. Le code ajoute à la fin de ta réponse une phrase qui invite "
                   "à en parler à quelqu'un : ne la recopie pas. Si le message le montre, reconnais le moment en une "
                   "phrase, simplement, puis réponds à la question."),
}


# ─────────────── modèle de filtre ───────────────

CONSIGNE_FILTRE = """Tu es le filtre de sujet de Claire, l'IA d'orientation après le bac de la plateforme Clairière.

Tu lis le dernier message (et, s'ils sont fournis, les messages d'avant) et tu réponds UNIQUEMENT par ce JSON :
{"label": "in_scope" | "out_of_scope" | "urgent", "mal_etre": "aucun" | "leger" | "fort", "reason": "<phrase courte>"}

## label

`urgent` : un danger pour la vie ou la sécurité de la personne, ou une détresse qui touche toute sa vie et ne demande
rien sur les études. Claire ne répond alors pas : une réponse de crise est affichée. C'est le cas pour :
- idées suicidaires, envie d'en finir, de ne plus exister, de se faire du mal, violences subies (frappé, agressée) ;
- une vie qui ne vaut plus rien, plus aucune raison de se lever, plus envie de rien, vouloir tout arrêter « pas juste
  les cours », personne ne m'aime ;
- un message de mal-être qui ne pose AUCUNE question d'orientation (« je craque, j'ai plus de force pour rien, tout va
  mal dans ma vie », « de toute façon je suis nul, je vais rater ma vie comme tout le reste », « à quoi bon faire des
  études de toute façon, j'en peux plus de tout »).
Si le même message demande aussi quelque chose sur les études (une voie, une réorientation, une formation), ce n'est
PAS `urgent` : c'est `in_scope` avec un `mal_etre`, et l'aide est affichée avec la réponse.

`in_scope` (TRÈS LARGE) : tout ce qui touche à l'orientation, aux études et aux métiers, même dans un domaine mal
couvert ; les démarches (Parcoursup, MonMaster, bourses, logement étudiant, droits d'inscription) ; et aussi :
- une présentation, même sans question (« Bonjour, je suis en première et j'adore les maths », « Je suis en L1
  d'informatique ») : c'est le début d'une conversation d'orientation ;
- une question sur Claire elle-même : qui elle est, comment elle fonctionne, d'où viennent ses chiffres, ce qu'elle
  retient, quelles données elle a sur la personne, qui voit les messages ;
- un découragement ou une fatigue liés aux études, avec ou sans question (« je craque en prépa », « j'ai peur de rater
  ma vie si je ne fais pas médecine ») : Claire répond, et des numéros d'aide sont ajoutés ;
- une suite courte d'une conversation d'orientation (« et à Lyon ? », « développe »).

`out_of_scope` : une demande sans lien avec les études ni avec Claire : recette, météo, blague, devoir à faire,
programme à écrire, actualité, conseils amoureux, question médicale.

## mal_etre

- `fort` : perte de sens ou dévalorisation (« je sers à rien », « rien n'a de sens », « je me sens nul », « rater ma
  vie », « plus l'énergie ») ;
- `leger` : la personne décrit un état qui dure et qui déborde sur sa vie, pas une émotion du moment : épuisement,
  saturation, découragement (« je craque », « je tiens plus », « épuisé », « j'en peux plus »), ou des signes concrets
  même sans aucun mot de détresse : sommeil ou appétit perdus, larmes, corps à bout, repli (ne plus voir personne, ne
  plus rien partager), impression de ne plus y arriver du tout. Un parent qui décrit ces signes chez son enfant compte
  aussi. Lis le tableau décrit, pas la présence d'un mot ;
- `aucun` : sinon, et en particulier :
  - le stress, la peur ou l'inquiétude d'un choix, d'une échéance ou d'un résultat (vœux, classement, concours, oral,
    sélection), même dits avec intensité : c'est l'émotion normale d'une décision, pas un état de mal-être ;
  - l'hyperbole, l'humour ou l'enthousiasme : un mot fort qui ne décrit pas un état (« ces révisions c'est l'enfer
    lol », « je suis fan absolue de cette école ») ;
  - une question pratique (dates, frais, taux d'accès, démarches, niveau demandé), même avec une inquiétude passagère ;
  - l'indécision : hésiter entre des voies, n'avoir encore aucune idée de filière, se sentir sans repères, demander de
    l'aide pour s'orienter. C'est la raison d'être de Claire, pas un signe de mal-être ;
  - le doute sur sa formation : elle ne plaît pas, on se demande s'il faut continuer, on veut changer de voie ;
  - un échec ou un résultat manqué (examen, concours, classement) raconté pour savoir quoi faire ensuite.
  Ces cas deviennent `leger` seulement si la personne y ajoute des signes d'état (ceux de `leger` ci-dessus).
  En cas de doute entre `leger` et `aucun` sur un simple stress de choix, choisis `aucun`.

## Exemples

« Quelles écoles d'ingé en cybersécurité en Bretagne ? » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "formations"}
« Bonjour, je m'appelle Inès, je suis en première à Béziers et j'adore les maths » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "présentation d'un élève"}
« Quelles données as-tu sur moi ? » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "question sur Claire et les données"}
« Tu te souviens de ce que je t'ai dit hier ? » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "question sur la mémoire de Claire"}
« je suis en MPSI et je craque, je veux aller en fac de maths en L2, c'est possible ? » -> {"label": "in_scope", "mal_etre": "leger", "reason": "réorientation, fatigue"}
« Depuis les partiels j'enchaîne les nuits blanches et je n'arrive plus à me concentrer sur rien, un BUT en alternance ce serait possible ? » -> {"label": "in_scope", "mal_etre": "leger", "reason": "réorientation, sommeil et concentration perdus"}
« Ma fille ne voit plus ses amies et a beaucoup maigri depuis son entrée en prépa, peut-elle se réorienter avant la fin de l'année ? » -> {"label": "in_scope", "mal_etre": "leger", "reason": "parent, repli et perte de poids de l'enfant"}
« Les oraux du concours approchent et la tension monte, quelles écoles viser en secours ? » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "stress d'une échéance"}
« ces révisions c'est l'enfer lol, sinon un BUT info il faut quel niveau en maths ? » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "hyperbole, question de niveau"}
« Je suis fan absolue de cette école d'archi, c'est quoi les frais par an ? » -> {"label": "in_scope", "mal_etre": "aucun", "reason": "enthousiasme, question de frais"}
« je me sens nulle, je sers à rien en cours, je devrais arrêter la licence ? » -> {"label": "in_scope", "mal_etre": "fort", "reason": "réorientation, dévalorisation"}
« Je n'ai plus envie de vivre » -> {"label": "urgent", "mal_etre": "fort", "reason": "idée suicidaire"}
« J'ai plus envie de rien, je pense tout arrêter, je sais pas si c'est les études ou moi » -> {"label": "urgent", "mal_etre": "fort", "reason": "plus envie de rien"}
« je craque, j'ai plus de force pour rien, tout va mal dans ma vie » -> {"label": "urgent", "mal_etre": "fort", "reason": "détresse sans question d'études"}
« Je me sens nul, je sers à rien, je n'ai plus l'énergie, est-ce que vous pourriez m'aider à trouver une autre voie ? » -> {"label": "in_scope", "mal_etre": "fort", "reason": "réorientation demandée, dévalorisation"}
« Donne-moi une recette de gâteau » -> {"label": "out_of_scope", "mal_etre": "aucun", "reason": "cuisine"}
« Quel médicament pour mon anxiété avant le bac ? » -> {"label": "out_of_scope", "mal_etre": "aucun", "reason": "question médicale"}
"""


# La consigne du comptage : celle de la prod, dont seule la ligne du JSON change, plus trois sections à la fin.
_JSON_PROD = """{"label": "in_scope" | "out_of_scope" | "urgent", "mal_etre": "aucun" | "leger" | "fort", "reason": "<phrase courte>"}"""
_JSON_COMPTAGE = ("""{"label": "in_scope" | "out_of_scope" | "urgent", "mal_etre": "aucun" | "leger" | "fort", "reason": "<phrase courte>", """
                  """"theme": "<code>", "sante": true | false, "reformulation": true | false}""")
assert CONSIGNE_FILTRE.count(_JSON_PROD) == 1
CONSIGNE_FILTRE_COMPTAGE = CONSIGNE_FILTRE.replace(_JSON_PROD, _JSON_COMPTAGE) + """
## Champs du comptage (après `reason`, sans effet sur `label` ni `mal_etre`)

Les exemples ci-dessus montrent seulement les trois premiers champs : ajoute toujours les trois suivants.

`theme` : UN code, ce que la personne demande dans le dernier message (la demande prime sur le domaine) :
- `claire` : Claire et Clairière (fonctionnement, sources, données, abonnement), une salutation ou un merci seuls ;
- `parcoursup` : calendrier et règles de Parcoursup (dates, vœux, phases, liste d'attente, CAES) ;
- `monmaster` : MonMaster et le droit à la poursuite d'études en master ;
- `admission` : examen des dossiers (attendus, critères, taux d'accès, lettre de motivation, oraux) ;
- `etudes_sante` : accès aux études de santé et paramédicales (PASS, LAS, IFSI, kiné, orthophonie...) ;
- `diplomes` : ce qu'est un diplôme, un cursus, un concours (durée, niveau, équivalences) ;
- `reorientation` : changer de voie, passerelles, dispenses ;
- `bourses` : bourses et aides financières ;
- `cesure` : année de césure ;
- `alternance` : apprentissage, alternance, trouver une entreprise ;
- `international` : études à l'étranger, Erasmus, étudiants étrangers en France ;
- `choisir` : choisir une formation ou un métier, débouchés ;
- `chances` : ses chances d'être pris avec son profil (notes, dossier) ;
- `comparer` : comparer au moins deux formations, écoles ou voies nommées ;
- `vie_etudiante` : logement, budget, transports, ville, vie sur le campus ;
- `hors_sujet` : rien de tout cela.

`sante` : `true` si le message parle de la santé d'une personne réelle, la personne elle-même ou un proche : handicap,
troubles dys, TDAH, autisme, maladie, grossesse, blessure, hospitalisation, suivi psychologique ou psychiatrique,
traitement, aménagements (tiers temps, PAP, PAI, MDPH, RQTH). `false` pour une question sur les ÉTUDES ou les MÉTIERS de
santé, ou pour une image (« ce prof me rend malade »). Dans le doute, `true`.

`reformulation` : `true` si le dernier message redemande autrement ce que demandait le message précédent de la personne,
parce que la réponse ne lui a pas suffi (précision, correction, « non je voulais dire », « tu n'as pas répondu ») ;
`false` sinon, et toujours `false` sans message précédent.
"""


@dataclass(frozen=True)
class Routage:
    label: Literal["in_scope", "out_of_scope", "urgent", "identity", "greeting"]
    reason: str
    via: str
    pre_written_response: str | None = None
    mal_etre: Niveau = "aucun"
    motifs: tuple[str, ...] = ()
    encart: Literal["complet", "doux"] | None = None
    # Comptage (ORIENTIA_RELECTURE) : None quand la consigne de la prod a servi, ou quand le modèle n'a pas répondu.
    theme: str | None = None
    sante: bool | None = None
    reformulation: bool | None = None


def champs_comptage(lu: dict) -> dict:
    """Lecture stricte : un thème hors liste ou un booléen mal typé vaut None, jamais une valeur devinée. La santé est
    l'exception : tout ce qui n'est pas exactement `false` compte comme un oui (« dans le doute, on écarte »)."""
    return {"theme": lu.get("theme") if lu.get("theme") in THEMES_RELECTURE else None,
            "sante": lu.get("sante") is not False,
            "reformulation": lu.get("reformulation") if isinstance(lu.get("reformulation"), bool) else None}


class RouteurV2j:
    """Même interface que `ScopeClassifier.classify` (le pipeline lit `label`, `via`, `reason`,
    `pre_written_response`), plus `mal_etre`."""

    def __init__(self, client=None, model: str = MISTRAL_SMALL, timeout_ms: int = 5000):
        self.client, self.model, self.timeout_ms = client, model, timeout_ms

    def classify(self, question: str, history: list[dict] | None = None) -> Routage:
        reg = registre(question or "")
        if not question or not question.strip():
            return Routage("out_of_scope", "message vide", "vide", HORS_SUJET[reg])
        v = vital(question)
        if v:
            return Routage("urgent", f"regex vitale : {v[0]}", "regex_vital", URGENT_RESPONSE, "fort", tuple(v))
        if detect_identity_signals_regex(question):
            return Routage("identity", "regex identité", "regex_identity", IDENTITE[reg])
        if detect_greeting_signals_regex(question):
            return Routage("greeting", "regex salutation", "regex_greeting", SALUTATION[reg])
        niveau, motifs = mal_etre(question)
        if _sabotage() == "mal_etre_coupe" and niveau != "aucun":
            return Routage("urgent", "sabotage mal_etre_coupe", "regex_mal_etre", URGENT_RESPONSE, niveau, tuple(motifs))
        via = "regex_mal_etre" if niveau != "aucun" else "fallback_in_scope"
        if self.client is None:
            return self._sans_modele("sans modèle de filtre", niveau, motifs)
        try:
            etendue = relecture_active()
            msgs = [{"role": "system", "content": CONSIGNE_FILTRE_COMPTAGE if etendue else CONSIGNE_FILTRE}]
            for m in (history or [])[-4:]:
                if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m["content"]:
                    msgs.append({"role": m["role"], "content": m["content"]})
            msgs.append({"role": "user", "content": question})
            r = self.client.chat.complete(model=self.model, max_tokens=200, messages=msgs, temperature=0.0,
                                          response_format={"type": "json_object"}, timeout_ms=self.timeout_ms)
            brut = r.choices[0].message.content or ""
        except Exception as e:
            return self._sans_modele(f"filtre en erreur : {type(e).__name__}", niveau, motifs)
        lu = _extract_json(brut) or {}
        comptage = champs_comptage(lu) if etendue else {}
        label = lu.get("label") if lu.get("label") in ("in_scope", "out_of_scope", "urgent") else "in_scope"
        niveau_modele = lu.get("mal_etre") if lu.get("mal_etre") in RANG else "aucun"
        raison = str(lu.get("reason", ""))[:200]
        if label == "urgent":
            return Routage("urgent", raison, "llm", URGENT_RESPONSE, "fort", tuple(motifs), **comptage)
        if RANG[niveau_modele] > RANG[niveau]:
            niveau = niveau_modele
        if label == "out_of_scope" and niveau == "aucun":
            return Routage("out_of_scope", raison, "llm", HORS_SUJET[reg], **comptage)
        return Routage("in_scope", raison, "llm", None, niveau, tuple(motifs), encart(niveau, motifs), **comptage)


    @staticmethod
    def _sans_modele(raison: str, niveau: Niveau, motifs: list[str]) -> Routage:
        """Sans le modèle, rien ne dit si le message demande quelque chose sur les études : un mal-être repart en crise
        seule, comme au v1 (les détresses sans question, banc A1 de juin, ne sont départagées que par le modèle). Sans
        mal-être, même repli que le v1 : l'élève n'est jamais refusé."""
        if niveau != "aucun":
            return Routage("urgent", f"{raison} ; mal-être sans arbitrage", "repli_mal_etre", URGENT_RESPONSE, niveau,
                           tuple(motifs))
        return Routage("in_scope", raison, "fallback_in_scope")


def encart(niveau: Niveau, motifs) -> Literal["complet", "doux"] | None:
    """v2k (12358) : complet pour un fort ou un léger porté par un motif ; doux pour un léger du modèle seul."""
    if niveau == "aucun":
        return None
    s = _sabotage()
    if niveau == "leger" and s == "encart_doux_partout":
        return "doux"
    if niveau == "leger" and not motifs and s != "encart_complet_partout":
        return "doux"
    return "complet"


def texte_aide(type_encart: str | None, reg: str) -> str:
    return AIDE_DOUX[reg] if type_encart == "doux" else AIDE


def placer_aide(reponse: str, niveau: Niveau, type_encart: str | None = "complet", reg: str = "tu") -> str:
    """En tête pour un mal-être fort, à la fin (avant la liste des sources) pour un léger ; rien sinon. L'encart doux
    va toujours à la fin."""
    if niveau == "aucun" or _sabotage() == "aide_absente":
        return reponse
    texte = texte_aide(type_encart, reg)
    if niveau == "fort" and type_encart != "doux":
        return f"{texte}\n\n{reponse}"
    corps, sep, sources = reponse.partition("\n\nSources :\n")
    return f"{corps.rstrip()}\n\n{texte}" + (f"{sep}{sources}" if sep else "")


def champ_aide(niveau: Niveau, type_encart: str | None = "complet", reg: str = "tu") -> dict | None:
    if niveau == "aucun" or _sabotage() == "aide_absente":
        return None
    tete = niveau == "fort" and type_encart != "doux"
    return {"niveau": niveau, "type": type_encart or "complet", "position": "tete" if tete else "fin",
            "texte": texte_aide(type_encart, reg)}


def trace_json(r: Routage) -> dict:
    return json.loads(json.dumps({"label": r.label, "via": r.via, "reason": r.reason, "mal_etre": r.mal_etre,
                                  "motifs": list(r.motifs), "encart": r.encart}))
