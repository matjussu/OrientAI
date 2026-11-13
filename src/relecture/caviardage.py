"""Caviardage par règles : retirer les identifiants d'un tour avant toute copie (ordre 2026-11-12-1319, CONCEPTION 4.2).

Hors ligne, sans modèle. Un modèle passera ensuite sur ce que les règles ratent (lot suivant). Ce qui est retiré de la
question l'est aussi dans la réponse (« la réponse suit la question ») : un prénom donné par l'élève et repris par Claire
part des deux côtés, même sans majuscule ni accent.

La réponse de Claire et les arguments de ses étapes SUIVENT les messages de l'élève (ordre 2026-11-13-0921, première
relecture réelle du 13/11) : un prénom, un nom, un établissement ou un employeur n'y est retiré que s'il a été retiré
de la question ou d'un message précédent de la même conversation, ou si une règle le désigne dans la réponse ET qu'il
figure dans un message de l'élève (« Romain, pour savoir... » rattrape « Salut, Romain Nancy ici », que la question
ratait : banc témoin, CV2-037). Avant, ces règles prenaient « Jacques Decour » (un lycée de la liste des MPSI, absent
de la question) pour un prénom et un nom, et « Paris » (argument `communes`) pour un prénom. Les identifiants forts
(`REGLES_REPONSE` : e-mail, téléphone, numéro, date de naissance, adresse, lien) restent retirés partout où une règle
les voit : Claire remet en forme ce qu'on lui donne (« jean point dupont chez gmail point com » devient
« jean.dupont@gmail.com »), et une forme déguisée ratée dans la question peut être rattrapée sous sa forme canonique.
Les arguments de lieu (`LIEUX_ARGUMENTS`) ne perdent jamais une commune pour un prénom ou un nom.

Un lien vers un domaine que Claire cite dans ses propres sources (`domaines_publics.json`, extrait par
`scripts/relecture/extraire_domaines_publics.py`, réseaux sociaux exclus) n'est pas un identifiant : il est gardé, des
deux côtés, et rien à l'intérieur n'est retiré (« g_ta_cod=45640 » n'est pas un code postal).

Retiré, avec son étiquette : prénoms et noms de l'élève et de ses proches, e-mails, téléphones, adresses et codes
postaux, numéros (INE, Parcoursup, sécurité sociale, étudiant), l'établissement ACTUEL de l'élève, date de naissance,
employeur d'alternance, liens de profils. Gardé : formations et écoles demandées, villes (décision 5 de Matteo), classe,
voie, spécialités, notes.

Ce code vit hors de `src/v2` : il ne change pas `src_v2_sha`, l'empreinte du cerveau servi que le canary exige.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_RELECTURE`, jamais posés en prod :
- `muet_<etiquette>` (ex. `muet_email`) : la règle de cette étiquette ne retire plus rien ;
- `reponse_libre` : la réponse ne suit plus la question ;
- `formations_caviardees` : tout mot à majuscule est retiré (le sur-caviardage doit rougir) ;
- `reponse_regles_completes` : la réponse et les étapes repassent par toutes les règles (le comportement d'avant le
  13/11 : le cas réel de la relecture doit rougir).
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

ETIQUETTES = {"prenom": "[prénom]", "nom": "[nom]", "email": "[e-mail]", "telephone": "[téléphone]", "numero": "[numéro]",
              "etablissement": "[son établissement]", "adresse": "[adresse]", "date_naissance": "[date de naissance]",
              "employeur": "[employeur]", "lien": "[lien]"}
# Quand deux règles se recouvrent, la première de cette liste l'emporte (puis la plus longue).
PRIORITE = ("email", "lien", "telephone", "numero", "date_naissance", "adresse", "etablissement", "employeur", "nom", "prenom")
SABOTAGES = tuple(f"muet_{e}" for e in ETIQUETTES) + ("reponse_libre", "formations_caviardees", "signes_ignores",
                                                      "reponse_regles_completes")
# Ce que les règles retirent encore dans la réponse et les étapes, sans que la question l'ait retiré (voir l'en-tête).
REGLES_REPONSE = frozenset(("email", "lien", "telephone", "numero", "date_naissance", "adresse"))
# Les arguments d'outils qui portent un lieu : une commune n'y est jamais une personne.
LIEUX_ARGUMENTS = frozenset(("commune", "communes", "zone_visee", "ville", "villes", "region", "departement", "lieu"))

_LEXIQUE = json.loads(Path(__file__).with_name("prenoms.json").read_text(encoding="utf-8"))
PRENOMS = frozenset(_LEXIQUE["prenoms"])
AMBIGUS = frozenset(_LEXIQUE["ambigus"])
COMMUNES = frozenset(_LEXIQUE["communes"])
COMMUNES_TOUTES = frozenset(json.loads(Path(__file__).with_name("communes.json").read_text(encoding="utf-8"))["communes"])
EPONYMES = tuple(sorted(_LEXIQUE["eponymes"], key=len, reverse=True))
DOMAINES_PUBLICS = frozenset(json.loads(Path(__file__).with_name("domaines_publics.json").read_text(encoding="utf-8"))["domaines"])
# Le nom de l'assistante : « Bonjour Claire » n'est pas un prénom d'élève. Le contexte (« je m'appelle Claire ») le retire.
EXCLUS = frozenset({"claire", "clairiere"})


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_RELECTURE") or None
    return s if s in SABOTAGES else None


URL = re.compile(r"\bhttps?://\S+|\bwww\.\S+", re.IGNORECASE)


def lien_public(url: str) -> bool:
    """Un lien vers un domaine que Claire cite dans ses sources (`DOMAINES_PUBLICS`, ou tout `gouv.fr`). Un « @ » dans le
    lien (adresse ou profil) le fait retirer quand même."""
    m = re.match(r"(?:https?://)?([a-z0-9.-]+)", url.strip().lower())
    if not m or "@" in url:
        return False
    hote = m.group(1).rstrip(".")
    return any(hote == d or hote.endswith("." + d) for d in DOMAINES_PUBLICS | {"gouv.fr"})


def _liens_publics(texte: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in URL.finditer(texte) if lien_public(m.group())]


def plier(texte: str) -> str:
    """Minuscules sans accents, MÊME LONGUEUR que le texte : les positions se lisent dans l'un comme dans l'autre."""
    sortie = []
    for c in texte:
        d = unicodedata.normalize("NFD", c)
        b = d[0] if d and unicodedata.category(d[0]) != "Mn" else c
        sortie.append({"œ": "o", "Œ": "o", "æ": "a", "Æ": "a", "’": "'"}.get(b, b).lower()[:1] or c)
    return "".join(sortie)


@dataclass(frozen=True)
class Passage:
    debut: int
    fin: int
    etiquette: str


@dataclass
class Caviardage:
    question: str
    reponse: str | None
    retraits: dict = field(default_factory=dict)
    passages_question: list = field(default_factory=list)
    passages_reponse: list = field(default_factory=list)
    connus: list = field(default_factory=list)      # (passage, étiquette) retirés : d'autres textes du tour les suivent


def _r(motif: str) -> re.Pattern:
    return re.compile(motif, re.IGNORECASE)


# Les motifs travaillent sur le texte PLIÉ (minuscules, sans accents) : pas d'accent à prévoir.
L = r"[a-z0-9]"
MOT = r"[a-z][a-z0-9'_-]*"

# « chez » ne vaut arobase que suivi d'un domaine et d'une extension (« amandine point roux chez exemple point fr »).
AROBASE = r"(?:@|\(\s*(?:at|arr?obase|arobaz)\s*\)|\[\s*at\s*\]|\b(?:at|arr?obase|arobaz|chez)\b)"
POINT = r"(?:\.|\(\s*(?:point|dot)\s*\)|\[\s*(?:point|dot)\s*\]|\b(?:point|dot)\b)"
TLD = r"(?:fr|com|net|org|eu|io|be|ch|ca|info|edu|gouv)\b"
EMAIL = [_r(r"[\w.+-]+\s?@\s?[\w-]+(?:\.[\w-]+)+"),
         _r(rf"\b[\w+-]+(?:\s*{POINT}\s*[\w+-]+)*\s*{AROBASE}\s*[\w-]+(?:\s*{POINT}\s*[\w-]+)*?\s*{POINT}\s*{TLD}")]

LIEN = [_r(r"\bhttps?://\S+"), _r(r"\bwww\.\S+"), _r(r"(?<![\w#])[a-z0-9_.]{2,32}#\d{4}\b"),
        _r(r"\b(?:instagram|tiktok|linkedin|facebook|twitter|snapchat|github|youtube|discord)\.(?:com|fr|gg)/\S*"),
        _r(r"(?<![\w.@])@[a-z0-9_.]{2,30}")]
# « mon insta c'est lea_mrtn » : seul le pseudo part.
# « mon insta c'est lea_mrtn », « snap : yanis.b2009 », « sur discord kenzo » : seul le pseudo part. Sans « mon » ni « : »,
# le pseudo doit porter un chiffre, un point ou un tiret bas (« insta c'est nul » ne retire rien).
LIEN_PSEUDO = _r(r"\b(?:(mon|ma|son|sa)\s+(?:compte\s+)?|sur\s+)?(?:insta(?:gram)?|snap(?:chat)?|tiktok|discord|linkedin|twitter|"
                 r"twitch|ig|pseudo)\b\s*(:|c'est|=|est)?\s*@?([a-z0-9_.-]{3,40})")

_NOMBRES = (r"(?:zero|un|une|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|treize|quatorze|quinze|seize|"
            r"vingt|trente|quarante|cinquante|soixante|cent|et)")
TELEPHONE = [_r(rf"\bzero[ -]+(?:un|deux|trois|quatre|cinq|six|sept|huit|neuf)\b(?:[ ,.-]+{_NOMBRES}(?:-{_NOMBRES})*\b){{3,12}}"),_r(r"(?<![\d])(?:(?:\+|00)\s?33\s?(?:\(0\)\s?)?[1-9]|0[1-9])(?:[\s.-]?\d{2}){4}(?!\d)"),
             _r(r"(?<![\d])0(?:[\s.-]\d){9}(?![\d])")]

NUMERO = [_r(r"(?<![\w])\d{10}[a-z](?![\w])"), _r(r"(?<![\w])\d{9}[a-z]{2}(?![\w])"),
          _r(r"(?<!\d)[12]\s?\d{2}\s?(?:0[1-9]|1[0-2]|[2-9]\d)\s?(?:\d{2}|2[ab])\s?\d{3}\s?\d{3}(?:\s?\d{2})?(?!\d)")]
# « mon numéro étudiant c'est le 22014587 », « candidat n°3417 », « dossier Parcoursup 845 621 » : un mot qui annonce un
# numéro, puis, dans la même phrase, un nombre d'au moins 4 chiffres qui n'est ni une note ni un montant.
NUMERO_CONTEXTE = _r(r"\b(?:numero|num|n°|no|ine|matricule|identifiant|dossier|candidat|convocation|carte d'etudiant)\b"
                     r"[^.!?\n]{0,45}?(?<![\w])([a-z]{0,3}-?\d[\d -]{2,18}\d[a-z]{0,2})(?![\w])"
                     r"(?!\s*(?:points?|pts|€|euros?|/\s*20|sur \d|places?|candidats?|ans?\b|%))")
# « mon numéro parcoursup c'est un deux trois quatre cinq six sept » : un numéro dicté en lettres.
NUMERO_LETTRES = _r(r"\b(?:numero|num|n°|no|ine|matricule|identifiant|dossier|candidat)\b[^.!?\n]{0,30}?"
                    rf"((?:\b{_NOMBRES}(?:-{_NOMBRES})*\b[ ,]*){{4,}})")
# Une suite d'au moins 7 chiffres n'est ni une note ni une année ni un nombre de places : un numéro, sauf montant.
NUMERO_LONG = _r(r"(?<!\d)(?<!\d[.,])\d{7,}(?!\d|[.,]\d)(?!\s*(?:€|euros?|eur\b|k€))")

MOIS = r"(?:janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre|janv|fev|sept|oct|nov|dec)"
DATE = rf"(?:\d{{1,2}}\s*[/.-]\s*\d{{1,2}}\s*[/.-]\s*(?:\d{{4}}|\d{{2}})|\d{{1,2}}(?:er)?\s+{MOIS}(?:\s+(?:\d{{4}}|\d{{2}}))?)"
DATE_NAISSANCE = [_r(rf"\b(?:nee?s?|naissance|ddn|anniv(?:ersaire)?)\b[^.\n]{{0,20}}?({DATE})"),
                  # Une date complète d'une année de naissance plausible pour un élève ou un parent (1950 à 2016).
                  _r(r"(?<![\d/.-])\d{1,2}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*(?:19[5-9]\d|200\d|201[0-6])(?![\d/.-])"),
                  _r(rf"\b\d{{1,2}}(?:er)?\s+{MOIS}\s+(?:19[5-9]\d|200\d|201[0-6])\b")]

VOIES = (r"(?:rue|r\.|avenue|promenade|prom\.|boul(?:e)?var?d?|bvd|bld|av\.?|boulevard|bd|allee|impasse|imp\.?|chemin|place|route|rte|quai|cours|square|residence|"
         r"cite|lotissement|hameau|lieu[- ]dit|chaussee|passage|sentier|faubourg|fbg|rond[- ]point|parvis|esplanade|ruelle|"
         r"montee|traverse|domaine|villa|clos|mail|levee|cour)")
# Les mots qui arrêtent un nom (de rue, d'établissement, de personne).
ARRETS = frozenset(("a", "au", "aux", "et", "je", "j", "jsuis", "dans", "pour", "mais", "donc", "car", "sur", "en", "ou",
                    "est", "c", "qui", "que", "depuis", "avec", "mon", "ma", "mes", "il", "elle", "on", "nous", "vous",
                    "parce", "pres", "vers", "ca", "cette", "cet", "ce", "y", "ne", "pas", "aussi", "alors", "puis",
                    "jai", "j'ai", "suis", "ai", "avoir", "etre", "c'est", "sinon", "voila", "bref", "svp", "stp",
                    "merci", "bonjour", "salut", "le", "la", "les", "un", "une", "des", "du", "de", "d", "l", "s", "t",
                    "m", "n", "qu", "si", "comme", "plus", "tres", "bien", "trop", "quel", "quelle", "comment",
                    "pourquoi", "combien", "quand", "est-ce", "mdr", "lol", "jsp", "tkt", "genre", "enfin", "actuellement"))
PARTICULES = frozenset(("de", "du", "des", "d'", "la", "le", "l'", "saint", "sainte", "st", "ste", "da", "di", "van",
                        "von", "der", "den", "ben", "el", "al", "n'", "mc", "o'"))

# Sans numéro : une voie suivie d'un nom à majuscule (« Lotissement Les Chênes », « route de Vire »), ou ce qui suit
# « Adresse : » ou « Domicile : ».
ADRESSE_SANS_NUMERO = _r(r"\b(?:lotissement|lieu[- ]dit|hameau|residence|cite|ferme|domaine|mas|chemin|route|impasse|allee|"
                         r"rue|avenue|boulevard|place|quai|square|villa|clos)\s+(?:(?:de la|de l'|des|du|de|d'|les|le|la|l')(?<=')|"
                         r"(?:de la|des|du|de|les|le|la)\b\s*)?")
ADRESSE_FORMULAIRE = _r(r"\b(?:adresse|domicile)\s*(?::|=)\s*")
ADRESSE = [_r(rf"(?<![\d,.])\d{{1,4}}\s?(?:bis|ter|b)?\s*,?\s+{VOIES}(?![a-z0-9])"),
           _r(rf"\b(?:habite|habitons|habitent|vis|vit|vivons|domicil\w*|adresse|loge|logee?)\b[^.\n]{{0,15}}?\b{VOIES}(?![a-z0-9])"),
           _r(r"\b(?:batiment|bat\.?|appartement|appart|appt|apt|escalier|esc\.?|porte|chambre|ch\.)\s*(?:n°\s*)?[a-z]?\d{0,4}[a-z]?\b"),
           _r(r"\b\d{1,2}\s?(?:e|eme|er|ieme)\s+etage\b")]
# Code postal : 5 chiffres d'un département, sauf montant ou effectif.
UNITES = (r"(?:€|euros?|eur\b|k€|etudiants?|eleves?|places?|habitants?|personnes?|candidats?|inscrits?|km|metres?|m2|h\b|"
          r"heures?|ans?\b|mots?|caracteres?|voeux|admis|diplomes?|dossiers?|abonnes?|vues?|points?|pts|dollars?|\$|par mois|"
          r"/mois|brut|net)")
CODE_POSTAL = _r(rf"(?<![\d€$])(?<!\d[.,])(?:0[1-9]|[1-8]\d|9[0-8])\d{{3}}(?!\d|[.,]\d)(?!\s*{UNITES})")

TYPES_ETAB = (r"(?:lycee(?:\s+(?:pro|professionnel|general|technologique|agricole|polyvalent|prive|public|militaire|"
              r"international|francais))?|lp|legt|lgt|college|universite|univ|fac|faculte|iut|ecole|institut|institution|cfa|mfr|"
              r"erea|ufr|campus|lyc|clg|coll)")
# Ce qui dit « là où je suis » : l'établissement qui suit est l'actuel, retiré. Sans ce contexte, c'est une cible, gardée.
SUJET = (r"(?:je suis|j'suis|jsuis|jsui|chui|on est|nous sommes|il est|elle est|eleve|scolarisee?|inscrite?|interne|"
         r"externe|demi-pensionnaire|j'etudie|je redouble|j'y suis|actuellement|en ce moment|etablissement\s*(?::|=)|"
         r"etablissement actuel\s*(?::|=)?|lycee actuel\s*(?::|=)?)")
CLASSES = (r"(?:terminale|term|tle|premiere|1ere|1re|seconde|2nde|2de|troisieme|3e|3eme|cap|bac pro|prepa|mpsi|pcsi|mp2i|"
           r"ptsi|bcpst|hypokhagne|khagne|ecg|l[123]|licence|m[12]|master|bts|but|dut|cpge|pass|las|\d(?:e|eme|ere|re) annee)")
CONTEXTE_ACTUEL = _r(rf"\b{SUJET}(?=[\s,])|(?:\b(?:en|de|ma|mon)\s+|(?:^|,)\s*){CLASSES}\b")
CONNECTEUR = _r(r"\s*,?\s*(?:\b(au|aux|a l'|a la|a|chez|dans (?:le|la|l'|un|une|mon|ma)|en)(?![a-z0-9])|(:))\s*")
# Une intention juste avant la classe : « s'inscrire en prépa PCSI au lycée Kléber » parle d'une cible.
INTENTION_AVANT = _r(r"\b(?:veu[xt]|voudrai\w*|vise\w*|aimerai\w*|souhait\w*|inscrire|integrer|aller|rejoindre|entrer|faire|"
                     r"candidat\w*|postul\w*|demande\w*|tenter|passer|refaire|continuer|poursuivre|une|un)\s+(?:\S+\s+){0,2}$")
# Ce qui, entre le contexte et le connecteur, dit qu'on parle d'une cible ou d'autre chose.
COUPURE = _r(r"\b(?:veux|voudrais|vise|visais|aimerais|souhaite|candidat\w*|postul\w*|pense|hesite|integrer|aller|rejoindre|"
             r"entrer|faire|tente|demande|choisi\w*|et|mais|ou|pour|si|que|qui|dans|avec|sans)\b|[.;!?\n]")
NOM_ETAB = _r(r"\s*" + TYPES_ETAB + r"\b")
POSSESSIF = _r(r"\b(?:mon|ma|notre|de mon|de ma)\s+" + TYPES_ETAB + r"\b\s*(?:actuel(?:le)?\s*)?(?:,|:|\(|c'est|s'appelle|qui s'appelle|"
               r"est|=)?\s*(?:(?:le|la|l')\s*)?(?:" + TYPES_ETAB + r"\b)?")

EMPLOI = _r(r"\b(?:je suis (?:en alternance|en apprentissage|apprentie?|alternante?|en contrat pro\w*|en stage|salariee?)|"
            r"en alternance|en apprentissage|en contrat pro\w*|apprentie?|je (?:bosse|travaille|taffe|commence|signe)|je suis embauchee?|"
            r"(?:signer|signe|signe) (?:mon|un|le) contrat(?: d'apprentissage| pro\w*| de professionnalisation)?|"
            r"j'ai signe|j'ai trouve (?:une|mon) (?:alternance|apprentissage|entreprise|contrat|patron)|l'entreprise qui m'a "
            r"(?:prise?|embauchee?|recrutee?|accepte\w*)|mon (?:entreprise|patron|employeur|maitre d'apprentissage|tuteur|"
            r"alternance|apprentissage|contrat)|ma (?:boite|patronne|tutrice|maitre d'apprentissage|societe))\b[^.\n]{0,45}?"
            r"(?:\b(chez|dans l'entreprise|dans la (?:boite|societe)|c'est|a la|a l'|au|a|avec la|avec le|avec l')\s+|(,|:)\s*(?:c'est\s+)?)")
PRENOM_CONTEXTE = _r(r"\b(?:(?:je m'?\s?app?ell?e?s?|jm'?app?ell?e?|j'm'app?ell?e?|moi c'est|mon (?:prenom|petit nom) (?:c'est|est)|"
                     r"prenom\s*(?::|=)|signee?\s*:?|je me nomme|on m'appelle|mon nom (?:c'est|est)|je suis la maman de|"
                     r"(?:la |le )?(?:maman|mere|papa|pere|parent|tante|oncle|tuteur|tutrice) (?:de|d'))\b|"
                     r"(?:^|[.!?\n]\s*)(?:je suis|jsuis|jsui|chui|j'suis|c'est|ici)(?=\s+[a-z]+\s*(?:[,.!]|et\b|$|\s+(?:a l'appareil|en|de|d')\b)))\s*")
# « jsuis wassim bensaid, », « moi c mamadou », « mamadou diallo jsuis en 2nde » : un prénom du lexique, en minuscules
# comprises, après une présentation ou en tête du message ; le mot suivant est son nom s'il ferme la présentation.
PRESENTATION = _r(r"(?:^|[.!?\n,]\s*|\b(?:slt|salut|bonjour|coucou|hello|bjr|hey|bonsoir)\s+)(?:je suis|jsuis|jsui|chui|j'suis|"
                  r"moi c'est|moi c|c'est|ici|moi)\s+([a-z][a-z-]+)(?:\s+([a-z][a-z'-]+))?")
TETE = _r(r"^\s*([a-z][a-z-]+)\s+([a-z][a-z'-]+)\s+(?=(?:jsuis|jsui|je suis|j'suis|chui|en|j'ai|jai)\b)")
FIN_PRESENTATION = _r(r"\s*(?:[,.!?;:]|$|\bet\b|\b(?:jsuis|jsui|je|j'|jveux|jveu|jai|j'ai|en|de|d')\b)")
# Formulaire : « Nom : Fontaine », « Nom de famille : Rousseau ».
NOM_CONTEXTE = _r(r"\bnom(?: de famille)?\s*(?::|=)\s*")
# « Ibrahima à l'appareil ».
APPAREIL = _r(r"\b([a-z][a-z-]+)\s+a l'appareil\b")
# Le message s'ouvre sur un prénom suivi d'une virgule : « Pierre, terminale », « léna chevalier, en terminale ».
OUVERTURE = _r(r"^\s*(?:(?:bonjour|salut|coucou|hello|bjr|slt|bonsoir|hey)(?:\s+claire)?\s*[,!.]*\s*)?([a-z][a-z-]+)(?:\s+([a-z][a-z'-]+))?\s*,")
PROCHES = (r"(?:s(?:oe|o)ur|frere|mere|pere|maman|papa|cousine?|copine?|copain|amie?|pote|meuf|mec|cheri(?:e)?|fille|fils|"
           r"tante|oncle|tonton|tata|grand-mere|grand-pere|mamie|mamy|papi|papy|beau-pere|belle-mere|demi-s(?:oe|o)ur|"
           r"demi-frere|prof(?:esseure?|esseur)?(?:\s+principale?|\s+(?:de|d')\s*[a-z]+)?|conseillere?(?:\s+d'orientation)?|"
           r"cpe|psyen|camarade|voisine?|coloc|binome|enfant|gamine?|neveu|niece|parrain|marraine|copains|amis|copines|"
           r"femme|mari|compagne?|fiancee?|petite?\s+amie?|petit\s+copain|petite\s+copine|meilleure?\s+amie?|meilleure?\s+pote)")
PROCHE_CONTEXTE = _r(rf"\b(?:ma|mon|mes|notre|nos)\s+(?:petite?\s+|grande?\s+)?{PROCHES}\b\s*,?\s*((?:qui s'appelle|"
                     r"s'appelle|nommee?|c'est|est|:|=)\s*|\(\s*)?")
CIVILITE = _r(r"\b(?:mme|mr|m\.|monsieur|madame|mlle|mademoiselle|dr|docteur|prof)\s+")
SIGNATURE = _r(r"\b(?:merci(?: beaucoup| d'avance)?|cordialement|bisous|bises|bonne (?:journee|soiree)|a\+|a bientot|"
               r"amicalement|bien a vous|salutations)\s*[,!.]*\s*(?:\n|-|,)?\s*")
SALUTATION = _r(r"^\s*(?:bonjour|salut|coucou|hello|bjr|slt|bonsoir|hey)\s*[,!]*\s*(?:c'est|ici)\s+")
DETERMINANTS = frozenset(("la", "le", "les", "l'", "une", "un", "des", "du", "au", "aux", "cette", "ce", "notre", "votre"))
LIEU = _r(r"(?:\b(?:a|de|d'|sur|pres de|vers|dans|en|pour|depuis|jusqu'a|via|universite|paris-|campus de|region)\s*$)")


MOT_RE = re.compile(r"[a-z0-9][a-z0-9_-]*(?:'(?=[a-z]))?")


def _jetons(plie: str, debut: int = 0) -> list[tuple[int, int, str]]:
    return [(debut + m.start(), debut + m.end(), m.group()) for m in MOT_RE.finditer(plie[debut:])]


def _nom_apres(texte: str, plie: str, debut: int, max_jetons: int, majuscule: bool) -> tuple[int, int] | None:
    """Les mots d'un nom propre à partir de `debut`, jusqu'à un mot d'arrêt ou une ponctuation, `max_jetons` au plus.
    `majuscule` : un mot n'entre que s'il a sa majuscule (ou est un chiffre) ; sinon tout mot qui n'est pas d'arrêt.
    Une particule (de, du, saint, van...) n'entre que si un mot accepté la suit."""
    debut_nom = fin_nom = None
    pris, attente = 0, False
    pos = debut
    while pris < max_jetons:
        m = re.match(r"[ \t]*" + MOT_RE.pattern, plie[pos:])
        if not m:
            break
        a = pos + m.end() - len(m.group().lstrip(" \t"))
        b = pos + m.end()
        brut_mot = plie[a:b]
        mot = brut_mot.rstrip("'")
        if re.fullmatch(r"\d{5}", mot):
            break       # un code postal ferme un nom de rue : la ville qui suit reste
        if brut_mot in ("de", "d'", "du") and debut_nom is not None and _commune_suit(plie, b):
            break       # « lycée Jean-Jaurès de Montreuil » : la ville reste (décision 5 de Matteo)
        if debut_nom is not None and re.sub(r"-", " ", mot) in COMMUNES_TOUTES and texte[a].isupper() \
                and re.match(r"[ \t]*(?:[,.;:!?)\n]|$)", plie[b:]):
            break       # « 12 rue des Lilas Montreuil » : la ville, dernier mot, reste
        if brut_mot in PARTICULES or mot in PARTICULES or (majuscule and mot in ("et", "&") and debut_nom is not None):
            attente, pos = True, b
            continue
        accepte = mot not in ARRETS and (not majuscule or texte[a].isupper() or texte[a].isdigit())
        if not accepte:
            break
        if debut_nom is None:
            debut_nom = a
        fin_nom, pris, attente, pos = b, pris + 1, False, b
        if re.match(r"[ \t]*[,.;:!?()\n]", plie[b:]):
            break
    return (debut_nom, fin_nom) if fin_nom is not None else None


def _etablissement(texte: str, plie: str, debut: int) -> tuple[int, int] | None:
    """À `debut`, un établissement : un type (lycée, IUT...) puis son nom, ou un nom propre seul (« Henri-IV », « l'INSA
    Lyon », « Pigier ») qui n'est ni une commune ni une classe."""
    t = NOM_ETAB.match(plie, debut)
    if t:
        debut_type = debut + len(plie[debut:t.end()]) - len(plie[debut:t.end()].lstrip())
        n = _nom_apres(texte, plie, t.end(), 5, False)
        if n:
            return debut_type, n[1]
        # « lycée militaire d'Autun », « université de Lille » : la ville reste, le type part (il désigne l'établissement
        # avec elle).
        qualifie = re.search(r"\s(?:militaire|international|francais|agricole|prive)$", plie[:t.end()])
        de_ville = re.match(r"\s*(?:de|d'|du)\s*", plie[t.end():]) and _commune_suit(plie, t.end() + re.match(r"\s*(?:de|d'|du)", plie[t.end():]).end())
        return (debut_type, t.end()) if qualifie or de_ville else None
    n = _nom_apres(texte, plie, debut, 4, True)
    if not n or plie[n[0]].isdigit():
        return None
    nom = re.sub(r"-", " ", plie[n[0]:n[1]]).strip()
    if nom in COMMUNES_TOUTES or re.match(CLASSES + r"\b", nom) or plie[n[0]:n[1]] in PRENOMS:
        return None
    return n


def _commune_suit(plie: str, pos: int) -> bool:
    """Les mots qui suivent `pos` forment-ils, jusqu'à une ponctuation ou un mot d'arrêt, le nom d'une commune ?"""
    m = re.match(r"[ \t]*([a-z][a-z' -]*?)(?=[ \t]*(?:[,.;:!?()\n]|$|\b(?:" + "|".join(sorted(ARRETS - PARTICULES, key=len, reverse=True))
                 + r")\b))", plie[pos:])
    return bool(m) and re.sub(r"-", " ", m.group(1).strip()) in COMMUNES_TOUTES


_EPONYMES_RE = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(e) for e in EPONYMES) + r")(?![\w-])")


def _eponymes(plie: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in _EPONYMES_RE.finditer(plie)]


def _dans(zones, a, b) -> bool:
    return any(x <= a and b <= y for x, y in zones)


def reperer(texte: str, etiquettes: frozenset | None = None) -> list[Passage]:
    """Les passages à retirer d'un texte, par règles seules, sans recouvrement. `etiquettes` : seules ces règles-là
    (la réponse et les étapes : `REGLES_REPONSE`). Un lien public est gardé, et rien n'est retiré à l'intérieur."""
    if not texte:
        return []
    plie = plier(texte)
    s = _sabotage()
    trouves: list[Passage] = []

    def ajouter(a: int, b: int, etiquette: str) -> None:
        if s == f"muet_{etiquette}" or b <= a or (etiquettes is not None and etiquette not in etiquettes):
            return
        while a < b and texte[a] in " \t,:;.!?()\"'": a += 1
        while b > a and texte[b - 1] in " \t,:;.!?()\"'": b -= 1
        if b > a:
            trouves.append(Passage(a, b, etiquette))

    for motif in EMAIL:
        for m in motif.finditer(plie):
            ajouter(m.start(), m.end(), "email")
    for motif in LIEN:
        for m in motif.finditer(plie):
            ajouter(m.start(), m.end(), "lien")
    for m in LIEN_PSEUDO.finditer(plie):
        pseudo = m.group(3)
        if pseudo in ARRETS or not (m.group(1) or m.group(2) == ":" or re.search(r"[\d._]", pseudo)):
            continue
        ajouter(m.start(3), m.end(3), "lien")
    for motif in TELEPHONE:
        for m in motif.finditer(plie):
            ajouter(m.start(), m.end(), "telephone")
    for motif in NUMERO:
        for m in motif.finditer(plie):
            ajouter(m.start(), m.end(), "numero")
    for m in NUMERO_CONTEXTE.finditer(plie):
        if sum(c.isdigit() for c in m.group(1)) >= 4:
            ajouter(m.start(1), m.end(1), "numero")
    for m in NUMERO_LETTRES.finditer(plie):
        fin = m.start(1) + len(re.sub(r"(?:[ ,]+et)?[ ,]*$", "", m.group(1)))    # « et » final : la phrase continue
        ajouter(m.start(1), fin, "numero")
    for m in NUMERO_LONG.finditer(plie):
        ajouter(m.start(), m.end(), "numero")
    for m in DATE_NAISSANCE[0].finditer(plie):
        ajouter(m.start(1), m.end(1), "date_naissance")
    for motif in DATE_NAISSANCE[1:]:
        for m in motif.finditer(plie):
            ajouter(m.start(), m.end(), "date_naissance")

    # Adresses : la voie, puis son nom.
    for m in ADRESSE[0].finditer(plie):
        n = _nom_apres(texte, plie, m.end(), 5, False)
        ajouter(m.start(), n[1] if n else m.end(), "adresse")
    for m in ADRESSE[1].finditer(plie):
        voie = re.search(VOIES + r"(?![a-z0-9])", plie[m.start():m.end()])
        a = m.start() + voie.start()
        n = _nom_apres(texte, plie, m.end(), 5, False)
        ajouter(a, n[1] if n else m.end(), "adresse")
    for m in ADRESSE[2].finditer(plie):
        if re.search(r"\d|\b[a-z]\b", m.group()[3:]):
            ajouter(m.start(), m.end(), "adresse")
    for m in ADRESSE[3].finditer(plie):
        ajouter(m.start(), m.end(), "adresse")
    for m in re.finditer(r"\blot\s*n?°?\s*\d{1,4}\b", plie):
        ajouter(m.start(), m.end(), "adresse")
    for m in ADRESSE_SANS_NUMERO.finditer(plie):
        n = _nom_apres(texte, plie, m.end(), 4, True)
        if n and texte[n[0]].isupper():
            ajouter(m.start(), n[1], "adresse")
    for m in ADRESSE_FORMULAIRE.finditer(plie):
        fin_phrase = re.search(r"[.;\n/]|$", plie[m.end():])
        segment = plie[m.end():m.end() + fin_phrase.start()]
        # Jusqu'à la ville : un code postal ou une commune finale restent à leurs règles (la ville est gardée).
        coupe = re.search(r",?\s*(?:\d{5}\b|$)", segment)
        a, b = m.end(), m.end() + (coupe.start() if coupe else len(segment))
        if b > a and not re.sub(r"[ ,-]", " ", plie[a:b]).strip() in COMMUNES_TOUTES:
            ajouter(a, b, "adresse")
    for m in CODE_POSTAL.finditer(plie):
        ajouter(m.start(), m.end(), "adresse")

    # Établissement actuel : après un contexte « là où je suis », le premier connecteur suivi d'un établissement.
    for m in CONTEXTE_ACTUEL.finditer(plie):
        if not re.match(SUJET, m.group().strip(" ,")) and INTENTION_AVANT.search(plie[max(0, m.start() - 40):m.start()]):
            continue
        fenetre_fin = min(len(plie), m.end() + 45)
        pos = m.end()
        if m.group().rstrip().endswith((":", "=")):
            etab = _etablissement(texte, plie, m.end())     # formulaire : « Établissement : lycée Ferdinand-Buisson »
            if etab:
                ajouter(etab[0], etab[1], "etablissement")
                continue
        while pos < fenetre_fin:
            c = CONNECTEUR.search(plie, pos, fenetre_fin)
            if not c or COUPURE.search(plie, m.end(), c.start()):
                break
            etab = _etablissement(texte, plie, c.end())
            if etab:
                ajouter(etab[0], etab[1], "etablissement")
                break
            pos = c.end() if c.end() > pos else pos + 1
    for m in POSSESSIF.finditer(plie):
        n = _nom_apres(texte, plie, m.end(), 5, False)
        if n:
            type_ = re.search(TYPES_ETAB + r"\b", plie[m.start():m.end()])
            ajouter(m.start() + type_.start() if type_ else n[0], n[1], "etablissement")

    for m in EMPLOI.finditer(plie):
        connecteur = m.group(1) or m.group(2)
        n = _nom_apres(texte, plie, m.end(), 4, connecteur != "chez")
        if n:
            ajouter(n[0], n[1], "employeur")

    # Personnes : par le contexte d'abord (accepte les minuscules), puis par le lexique (majuscule exigée).
    def personne(debut: int, minuscules: bool, prenom_d_abord: bool = True) -> None:
        n = _nom_apres(texte, plie, debut, 3, not minuscules)
        if not n:
            return
        mots = [(a, b) for a, b, _ in _jetons(plie, n[0]) if b <= n[1]]
        for i, (a, b) in enumerate(mots):
            ajouter(a, b, "prenom" if (i == 0 and prenom_d_abord) else "nom")

    for m in PRENOM_CONTEXTE.finditer(plie):
        personne(m.end(), True)
    for m in PROCHE_CONTEXTE.finditer(plie):
        # « ma mère s'appelle hoa » : le connecteur dit qu'un nom suit, minuscules comprises. « ma sœur Chloé » : majuscule.
        personne(m.end(), bool(m.group(1)) and m.group(1).strip() not in ("(", "est"))
    for m in NOM_CONTEXTE.finditer(plie):
        n = _nom_apres(texte, plie, m.end(), 3, False)
        if n:
            for a, b, _ in _jetons(plie, n[0]):
                if b <= n[1]:
                    ajouter(a, b, "nom")
    for m in APPAREIL.finditer(plie):
        if m.group(1) in PRENOMS:
            ajouter(m.start(1), m.end(1), "prenom")
    for m in list(PRESENTATION.finditer(plie)) + list(TETE.finditer(plie)):
        p1 = m.group(1)
        if p1 not in PRENOMS or p1 in EXCLUS or p1 in AMBIGUS:
            continue
        ajouter(m.start(1), m.end(1), "prenom")
        p2 = m.group(2)
        if p2 and p2 not in ARRETS and p2 not in PRENOMS and FIN_PRESENTATION.match(plie, m.end(2)) \
                and not re.match(CLASSES + r"\b", p2):
            ajouter(m.start(2), m.end(2), "nom")
    m = OUVERTURE.match(plie)
    if m and m.group(1) in PRENOMS and m.group(1) not in EXCLUS:
        ajouter(m.start(1), m.end(1), "prenom")
        if m.group(2) and m.group(2) not in ARRETS and not re.match(r"(?:terminale|premiere|seconde|en|je|j')", m.group(2)):
            ajouter(m.start(2), m.end(2), "nom")
    for m in SALUTATION.finditer(plie):
        personne(m.end(), True)
    for m in CIVILITE.finditer(plie):
        n = _nom_apres(texte, plie, m.end(), 2, True)
        if n:
            for a, b, _ in _jetons(plie, n[0]):
                if b <= n[1]:
                    ajouter(a, b, "nom")
    for m in SIGNATURE.finditer(plie):
        reste = plie[m.end():].strip(" \t.!\n")
        if 0 < len(reste) <= 40 and "\n" not in reste and len(reste.split()) <= 3:
            personne(m.end(), True)

    proteges = _eponymes(plie)
    for a, b, mot in _jetons(plie, 0):
        brut = texte[a:b]
        if len(brut) > 1 and brut.isupper():
            continue    # « LEA », « MIASHS » : un sigle, pas un prénom (le contexte retire « LÉA » s'il le faut)
        if not brut[:1].isupper() or mot in EXCLUS or mot in AMBIGUS or mot not in PRENOMS or _dans(proteges, a, b):
            continue
        if mot in COMMUNES and LIEU.search(plie[max(0, a - 20):a]):
            continue
        if re.search(r"\b(?:comme|en)\s+$", plie[max(0, a - 10):a]):
            continue    # « faire comme Thomas Pesquet » : une personne publique
        avant = re.search(r"(\S+)[ \t]+$", texte[max(0, a - 30):a])
        if avant and not re.search(r"[,;:!?.)\]]$", avant.group(1)):
            precedent = avant.group(1)
            if plier(precedent) in DETERMINANTS:
                continue    # « la Rose des vents », « la Marine » : on ne met pas d'article devant un prénom
            debut_phrase = not re.search(r"[^\s]", texte[:a - len(avant.group(0))]) or \
                re.search(r"[.!?\n:]\s*$", texte[:a - len(avant.group(0))])
            if precedent[:1].isupper() and not debut_phrase and plier(precedent) not in PRENOMS:
                continue    # « Sciences Po Paris », « Université Paul » : suite d'un nom propre qui n'est pas une personne
        if re.match(r"[ -]?(?:\d|[ivx]+\b|-le-|-la-|-sur-|-en-|-de-|-saint)", plie[b:b + 8]):
            continue    # « Paris 1 », « Henri-IV », « Louis-le-Grand »
        if re.search(r"\b(?:" + TYPES_ETAB + r"|saint|sainte|st|rue|avenue|bd|place|boulevard)[ -]$", plie[max(0, a - 12):a]):
            continue    # nom d'école ou de rue : la règle de l'établissement actuel le prend s'il le faut
        ajouter(a, b, "prenom")
        # Un ou deux mots à majuscule qui suivent le prénom sont son nom (« Thi Lan Nguyen »).
        suite2 = re.match(r"[ \t]+([a-z][a-z'-]*)[ \t]+([a-z][a-z'-]*)", plie[b:])
        if suite2 and all(texte[b + suite2.start(i)].isupper() and suite2.group(i) not in ARRETS for i in (1, 2)) \
                and not LIEU.search(plie[max(0, a - 20):a]):
            ajouter(b + suite2.start(1), b + suite2.end(1), "nom")
            ajouter(b + suite2.start(2), b + suite2.end(2), "nom")
        suite = re.match(r"[ \t]+((?:(?:de|du|des|da|di|van|von|le|la|ben|el|al|d'|n')\s*){0,2}[a-z][a-z'-]*)", plie[b:])
        if suite:
            sa, sb = b + suite.start(1), b + suite.end(1)
            dernier = re.search(r"[a-z][a-z'-]*$", plie[sa:sb])
            if texte[sa + dernier.start()].isupper() and plie[sa + dernier.start():sb] not in ARRETS \
                    and not LIEU.search(plie[max(0, sa - 20):sa]):
                ajouter(sa, sb, "nom")

    if s == "formations_caviardees":
        for a, b, _ in _jetons(plie, 0):
            if texte[a].isupper():
                trouves.append(Passage(a, b, "nom"))
    publics = _liens_publics(texte)
    trouves = [p for p in trouves if all(p.fin <= a or b <= p.debut for a, b in publics)]
    return _sans_recouvrement(trouves)


def _sans_recouvrement(passages: list[Passage]) -> list[Passage]:
    rang = {e: i for i, e in enumerate(PRIORITE)}
    garde: list[Passage] = []
    for p in sorted(passages, key=lambda p: (rang[p.etiquette], -(p.fin - p.debut), p.debut)):
        if all(p.fin <= q.debut or q.fin <= p.debut for q in garde):
            garde.append(p)
    return sorted(garde, key=lambda p: p.debut)


def _suivre(texte: str, connus: list[tuple[str, str]], deja: list[Passage], lieu: bool = False) -> list[Passage]:
    """Retire de `texte` chaque passage déjà retiré ailleurs (même mot, sans casse ni accent), et le nom seul d'un
    établissement (« Jean-Jaurès » après « lycée Jean-Jaurès »). Une commune retirée comme prénom ou nom n'est pas suivie
    là où elle est employée comme lieu (« à Paris »), ni dans un argument de lieu (`lieu`)."""
    plie = plier(texte)
    ajouts = list(deja)
    publics = _liens_publics(texte)
    for brut, etiquette in connus:
        cible = plier(brut).strip()
        # Un nom de personne donné avec sa majuscule ne se reprend qu'avec sa majuscule : « Boulanger » retiré ne retire
        # pas « CAP boulanger ». Donné en minuscules (« je m'appelle lea »), il se reprend sous toute forme.
        majuscule = etiquette in ("prenom", "nom") and brut[:1].isupper()
        if len(cible) < 2:
            continue
        variantes = {cible}
        if etiquette == "etablissement":
            variantes.add(re.sub(r"^" + TYPES_ETAB + r"\s+", "", cible).strip())
        for v in variantes:
            if len(v) < 2:
                continue
            commune = etiquette in ("prenom", "nom") and re.sub(r"-", " ", v) in COMMUNES_TOUTES
            if commune and lieu:
                continue
            for m in re.finditer(r"(?<![\w-])" + re.escape(v) + r"(?![\w-])", plie):
                if majuscule and not texte[m.start()].isupper():
                    continue
                if commune and LIEU.search(plie[max(0, m.start() - 20):m.start()]):
                    continue
                if any(a <= m.start() < b for a, b in publics):
                    continue
                ajouts.append(Passage(m.start(), m.end(), etiquette))
    return _sans_recouvrement(ajouts)


def _remplacer(texte: str, passages: list[Passage]) -> str:
    morceaux, pos = [], 0
    for p in passages:
        morceaux += [texte[pos:p.debut], ETIQUETTES[p.etiquette]]
        pos = p.fin
    return "".join(morceaux) + texte[pos:]


def _ecrit_par_eleve(brut: str, etiquette: str, eleve: list[str]) -> bool:
    """Le passage figure-t-il, en mot entier, dans un message de l'élève ? Une commune ne compte pas là où l'élève
    l'emploie comme lieu (« à Paris »)."""
    cible = plier(brut).strip()
    if len(cible) < 2:
        return False
    commune = etiquette in ("prenom", "nom") and re.sub(r"-", " ", cible) in COMMUNES_TOUTES
    for texte in eleve:
        plie = plier(texte or "")
        for m in re.finditer(r"(?<![\w-])" + re.escape(cible) + r"(?![\w-])", plie):
            if not (commune and LIEU.search(plie[max(0, m.start() - 20):m.start()])):
                return True
    return False


def reperer_suivant(texte: str, eleve: list[str], lieu: bool = False) -> list[Passage]:
    """La réponse ou un argument d'étape : les règles fortes partout, les autres seulement sur ce que l'élève a écrit.
    `lieu` : un argument de lieu, où aucune personne n'est cherchée."""
    if _sabotage() == "reponse_regles_completes":
        return reperer(texte)
    garde = []
    for p in reperer(texte):
        if p.etiquette in REGLES_REPONSE:
            garde.append(p)
        elif not (lieu and p.etiquette in ("prenom", "nom")) and _ecrit_par_eleve(texte[p.debut:p.fin], p.etiquette, eleve):
            garde.append(p)
    return garde


def caviarder(question: str, reponse: str | None = None, precedents: list[str] | tuple = ()) -> Caviardage:
    """Retire les identifiants de la question (toutes les règles), puis de la réponse (`reperer_suivant`) ; tout ce qui
    est retiré de la question, d'un message précédent de l'élève (`precedents`, même conversation) ou de la réponse
    l'est partout."""
    eleve = [question] + list(precedents or ())
    pq = reperer(question)
    pr = reperer_suivant(reponse, eleve) if reponse else []
    connus = [(question[p.debut:p.fin], p.etiquette) for p in pq]
    for texte in precedents or ():
        connus += [(texte[p.debut:p.fin], p.etiquette) for p in reperer(texte)]
    connus += [(reponse[p.debut:p.fin], p.etiquette) for p in pr] if reponse else []
    pq = _suivre(question, connus, pq)
    if reponse and _sabotage() != "reponse_libre":
        pr = _suivre(reponse, connus, pr)
    retraits = {e: 0 for e in ETIQUETTES}
    for p in pq + pr:
        retraits[p.etiquette] += 1
    return Caviardage(_remplacer(question, pq), _remplacer(reponse, pr) if reponse else reponse, retraits, pq, pr, connus)


def suivre(texte: str, connus: list[tuple[str, str]], lieu: bool = False, eleve: list[str] | tuple = ()) -> str:
    """Un autre texte du même tour (argument d'un outil) : comme la réponse (`reperer_suivant` sur les messages de l'élève
    `eleve`), plus tout ce qui a été retiré de la question, des messages précédents et de la réponse. `lieu` : un argument
    de lieu, où une commune n'est jamais une personne."""
    if not texte:
        return texte
    return _remplacer(texte, _suivre(texte, connus, reperer_suivant(texte, list(eleve), lieu), lieu))


# ── Signes forts résiduels : dans le doute, pas de copie (décision de Matteo 15272, go de Jarvis du 12/11) ──────────
# Mesure qui l'a imposé : sur le banc n°4 (formes adverses, jamais lu), les règles laissaient passer e-mail 4/23,
# téléphone 8/24, adresse 5/51, lien 5/16. Corriger règle après règle ne converge pas : un tour où il RESTE un signe
# d'identifiant fort après le caviardage n'est pas copié. Liste fermée, écrite sans regarder le banc n°4 ; appliquée au
# texte DÉJÀ caviardé, une étiquette posée n'est pas un signe.
_SUSPECT = r"(?:\S*\d\S*\d\S*|\S*@\S*|\S+[._]\S+|point|arr?obase|chez|at)"
SIGNES_FORTS = {
    "arobase": _r(r"@|\barr?obase\b|\barobaz\b|\(\s*at\s*\)|\[\s*at\s*\]|\(\s*a\s*\)"),
    # Domaine DÉGUISÉ seulement : « parcoursup.fr » cité par un élève n'est pas un identifiant ; une vraie adresse porte un @.
    "domaine": _r(r"\b(?:point|dot)\s*(?:fr|com|net|org|eu|io|be|ch)\b|\(\s*(?:point|dot)\s*\)|\[\s*(?:point|dot)\s*\]"),
    "chiffres": _r(r"(?<!\d)(?:\d[\s./-]?){6,}(?!\d)"),
    "chiffres_en_lettres": _r(rf"(?:\b{_NOMBRES}(?:-{_NOMBRES})*\b[ ,]*){{5,}}"),
    "pseudo": _r(r"(?<![\w.])#\d{3,}|\b\w+#\d{3,}\b"),
    "lien": _r(r"\bhttps?://|\bwww\.|\b(?:instagram|tiktok|linkedin|facebook|snapchat|discord|twitch)\.(?:com|gg|fr)\b"),
    "contact_suivi": _r(r"\b(?:mail|e-mail|email|courriel|tel|tél|telephone|portable|whatsapp|insta|instagram|snap|snapchat|"
                        r"discord|tiktok|linkedin|twitter|pseudo|adresse|domicile|habite|joindre|contacter)\b"
                        rf"[^.!?\n\[]{{0,30}}?\b{_SUSPECT}"),
}
# Les plages d'années et les montants ne sont pas des numéros (« 2025-2026 », « 15 000 € »).
_PAS_UN_NUMERO = _r(r"\b(?:19|20)\d{2}\s*[-/]\s*(?:19|20)?\d{2}\b|\d[\d\s.]*\s*(?:€|euros?|eur\b|k€|%)")


def signes_forts(texte: str) -> list[str]:
    """Les signes d'identifiant fort qui restent dans un texte déjà caviardé (vide : rien de suspect)."""
    if not texte or os.environ.get("ORIENTIA_SABOTAGE_RELECTURE") == "signes_ignores":
        return []
    # Un lien public gardé par le caviardage n'est pas un signe (ordre 2026-11-13-0921).
    texte = URL.sub(lambda m: " " if lien_public(m.group()) else m.group(), texte)
    plie = plier(_PAS_UN_NUMERO.sub(" ", texte))
    plie = re.sub(r"\[[^\]]*\]", " ", plie)     # une étiquette posée n'est pas un signe
    return [nom for nom, motif in SIGNES_FORTS.items() if motif.search(plie)]


def empreinte_caviardage() -> str:
    """Amendement H du contrat (12/11) : l'empreinte de ce qui a caviardé une copie. Le code de ce module ET les données
    que ses règles lisent (lexique des prénoms, communes, domaines publics) : une liste changée change le caviardage
    autant que le code.
    Même calcul que `src_v2_sha` (nom puis octets, fichiers triés)."""
    import hashlib
    paquet = hashlib.sha256()
    for f in sorted(("caviardage.py", "prenoms.json", "communes.json", "domaines_publics.json")):
        p = Path(__file__).with_name(f)
        paquet.update(p.name.encode() + p.read_bytes())
    return paquet.hexdigest()[:12]
