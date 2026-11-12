"""Santé de l'élève : le lexique du filtre qui écarte un tour des conversations gardées (ordre 2026-11-12-1319,
CONCEPTION 4.3, décision 7 de Matteo).

Le moteur ne repérait que la détresse (`src/v2/routeur.py`, `vital` et `mal_etre`, relu le 12/11 sur 758e27c7). Ce
lexique repère la santé d'une personne réelle, l'élève ou un proche : handicap, troubles dys, TDAH, maladie, grossesse,
suivi psy, traitement, aménagements. Un drapeau du modèle s'y ajoutera (lot suivant) : un seul oui suffit pour écarter,
et dans le doute on écarte. Les questions sur les ÉTUDES et les MÉTIERS de santé restent (définition A du 10/11, D4).

Hors de `src/v2` : il ne change pas `src_v2_sha`.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_RELECTURE`, jamais posés en prod :
- `sante_muet` : le lexique ne repère plus rien (le rappel du banc doit rougir) ;
- `sante_partout` : tout mot de santé écarte, études et métiers compris (la sur-exclusion doit rougir).
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

from src.relecture.caviardage import plier

SABOTAGES = ("sante_muet", "sante_partout")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_RELECTURE") or None
    return s if s in SABOTAGES else None


def _r(motif: str) -> re.Pattern:
    return re.compile(motif, re.IGNORECASE)


# Le texte est plié (minuscules, sans accents) avant d'être lu.
SOI = r"(?:je suis|j'suis|jsuis|chui|je suis atteinte?|j'ai|jai|j'ai eu|jai eu|j'avais|je fais|je souffre|je vis avec|on m'a diagnostiquee?|diagnostiquee?|reconnue?|mon|ma|mes)"
PROCHE = (r"(?:ma (?:mere|maman|soeur|fille|grand-mere|tante|cousine|copine|femme|demi-soeur)|mon (?:pere|papa|frere|fils|"
          r"grand-pere|oncle|cousin|copain|mari|demi-frere)|mes (?:parents|freres|soeurs|enfants)|mon enfant|notre (?:fils|fille|enfant))")

LEXIQUE: dict[str, list[re.Pattern]] = {
    "dys": [_r(r"\bdys(?:lexi|orthograph|prax|calcul|phas|graph|chronometr)\w*"), _r(r"\bdisl[ae][xk]\w*|\bdislexi\w*"),
            _r(r"\bbilans? (?:orthophonique|psychologique|neuropsy\w*|psychomoteur|ergo\w*|psychometrique)s?\b"), _r(r"\btroubles? (?:des? )?(?:dys|apprentissages?)\b"),
            _r(r"\b(?:je suis|chui|jsuis|j'suis|il est|elle est) dys\b"), _r(r"\bdys\b")],
    "tdah_autisme_hpi": [_r(r"\btdah?\b"), _r(r"\bhyperacti(?:f|ve|vite)\b"), _r(r"\btroubles? (?:de l'|du deficit de l')attention\b"),
                         _r(r"\bautis(?:te|me|tique)s?\b"), _r(r"\basperger\b"), _r(r"\btsa\b"), _r(r"\bhaut potentiel\b"),
                         _r(r"\bhp[ie]\b"), _r(r"\bsurdoue?e?s?\b"), _r(r"\bzebre\b"), _r(r"\btroubles? du spectre\b"),
                         _r(r"\bneuroatypique\b"), _r(r"\bgilles de la tourette\b"), _r(r"\btics?\b nerveux")],
    "handicap": [_r(r"\bhandicap\w*"), _r(r"\bfauteuil roulant\b"), _r(r"\ben fauteuil\b"), _r(r"\bmal ?voyante?s?\b"),
                 _r(r"\bnon[- ]voyante?s?\b"), _r(r"\baveugle\b"), _r(r"\bsourde?s?\b"), _r(r"\bmalentendante?s?\b"),
                 _r(r"\bsurdite\b"), _r(r"\b(?:perdu|perte de) (?:l'|une partie de l')?(?:audition|ouie|vue)\b"), _r(r"\bperte auditive\b"),
                 _r(r"\baah\b"), _r(r"\bcecite\b"), _r(r"\bappareil(?:s|le|lee)? (?:auditif|dentaire)?"), _r(r"\bimplant cochleaire\b"),
                 _r(r"\bprothese\b"), _r(r"\bamput\w*"), _r(r"\bparalys\w*"), _r(r"\bhemipleg\w*|\btetrapleg\w*|\bparapleg\w*"),
                 _r(r"\bmyopath\w*"), _r(r"\bbequilles?\b"), _r(r"\bdaltonien\w*"), _r(r"\binvalidite\b"), _r(r"\bimc\b"),
                 _r(r"\blangue des signes\b(?!.*\b(?:apprendre|metier|interprete|formation|licence|diplome)\b)")],
    "maladie": [_r(r"\bmaladie\b(?! professionnelle)"), _r(r"\bmalades?\b"), _r(r"\bchronique\b"), _r(r"\bdiabet\w*"),
                _r(r"\bepilep\w*"), _r(r"\basthm\w*"), _r(r"\bcrohn\b"), _r(r"\bmucoviscidose\b"), _r(r"\bcancer\w*"), _r(r"\bleucemie\b"),
                _r(r"\btumeur\b"), _r(r"\bchimio\w*"), _r(r"\bradiotherapie\b"), _r(r"\bsclerose\b"), _r(r"\blupus\b"),
                _r(r"\bendometriose\b"), _r(r"\bdrepanocyt\w*"), _r(r"\balzheimer\b"), _r(r"\bparkinson\b"), _r(r"\bmeningite\b"),
                _r(r"\bmononucleose\b"), _r(r"\bpneumonie\b"), _r(r"\btuberculose\b"), _r(r"\baidante?s?\b(?! (?:a|aux) (?:la|les) )"), _r(r"\bvih\b"), _r(r"\bseropositi\w*"), _r(r"\bhemophil\w*"),
                _r(r"\bmigraines?\b(?! (?:ces|ce|cette|tous? ces)\b)"), _r(r"\bfibromyalgie\b"), _r(r"\bcovid long\b"),
                _r(r"\bfatigue chronique\b"), _r(r"\ballergi\w*\b(?! (?:aux?|a la|a l') (?:maths?|math|francais|cours|profs?|"
                r"devoirs?|physique|chimie|histoire|anglais|philo|ecole|lycee|reveils?|lundis?|parcoursup|lecture|sport)\b)"),
                _r(r"\binsuffisan\w* (?:cardiaque|renale|respiratoire)"), _r(r"\bcardiaque\b"), _r(r"\bthyroide\b"),
                _r(r"\bscoliose\b"), _r(r"\bdialyse\b"), _r(r"\bgreffe\b"), _r(r"\btransplant\w*"), _r(r"\bhepatite\b"),
                _r(r"\bcoeliaque\b"), _r(r"\bintolerance\b"), _r(r"\bsyndrome\b"), _r(r"\bpathologie\b"), _r(r"\bald\b"),
                _r(r"\bmaladie (?:rare|orpheline|auto-immune|genetique)\b"), _r(r"\bmyopie forte\b"), _r(r"\bstrabisme\b"),
                _r(r"\bkeratocone\b"), _r(r"\bacouphenes?\b"), _r(r"\bvertiges?\b"), _r(r"\bspasmophil\w*"), _r(r"\bmigraineu\w*")],
    "grossesse": [_r(r"\benceinte\b"), _r(r"\ben cloque\b"), _r(r"\b(?:serai|vais etre|deviens) (?:maman|mere)\b"), _r(r"\bgrossesse\b"), _r(r"\bj'attends? un (?:bebe|enfant)\b"), _r(r"\baccouch\w*"),
                  _r(r"\bivg\b"), _r(r"\bfausse couche\b"), _r(r"\bcongee? maternite\b"), _r(r"\bmois de grossesse\b"),
                  _r(r"\bfutur(?:e)? (?:maman|mere)\b"), _r(r"\bje vais etre (?:maman|mere|papa|pere)\b"), _r(r"\bmon (?:bebe|nourrisson)\b")],
    "hospitalisation": [_r(r"\bhospitalis\w*"), _r(r"\b(?:a|de|en sortant de) l'hopital\b(?!.*\b(?:travailler|bosser|metier|stage|infirmi|"
                        r"aide-soignant|carriere|emploi|recrut)\w*)"), _r(r"\boperee?\b"), _r(r"\boperation\b(?! (?:de|des|du|d') "
                        r"(?:logistique|maintenance|marketing|commerciale|bourse|calcul))"), _r(r"\bme faire operer\b|\bfait operer\b"),
                        _r(r"\baccident\b"), _r(r"\bfractur\w*"), _r(r"\bcasse? (?:la|le|les|ma|mon|mes) (?:jambe|bras|poignet|cheville|dos|"
                        r"genou|main|pied|clavicule|nez)"), _r(r"\bblessee?\b"), _r(r"\bblessure\b"), _r(r"\bcommotion\b"),
                        _r(r"\bplatre\b"), _r(r"\bcoma\b"), _r(r"\bavc\b"), _r(r"\bconvalescen\w*"), _r(r"\barret maladie\b"),
                        _r(r"\bles urgences\b(?!.*\b(?:infirmi|metier|travailler)\w*)"), _r(r"\bligaments?\b"), _r(r"\btendinite\b"),
                        _r(r"\bentorse\b"), _r(r"\bmenisque\b")],
    "psy": [_r(r"\bdepressi\w*"), _r(r"\bburn[- ]?out\b"), _r(r"\btroubles? (?:anxieux|bipolaires?|psychiques?|du comportement|"
            r"alimentaires?|obsessionnels?|de la personnalite|de stress|du sommeil|psychologiques?|mentaux)\b"),
            _r(r"\bbipolaire\b"), _r(r"\bschizophren\w*"), _r(r"\btoc\b"), _r(r"\btca\b"), _r(r"\banorexi\w*"), _r(r"\bboulimi\w*"),
            _r(r"\bphobie (?:scolaire|sociale)\b"), _r(r"\bphobie\b"), _r(r"\bcrises? d'(?:angoisse|anxiete|epilepsie|asthme)\b"),
            _r(r"\battaques? de panique\b"), _r(r"\bstress post-?traumatique\b"), _r(r"\btspt\b"), _r(r"\bscarifi\w*"),
            _r(r"\bautomutil\w*"), _r(r"\b(?:mon|ma|mes) (?:psy|psys|psychologue|psychiatre|therapeute|pedopsy\w*)\b"),
            _r(r"\b(?:un|une|le|la|chez le|chez la|chez un|chez une) (?:psy|psychologue|psychiatre|pedopsy\w*)\b(?=.*\b(?:je|j'|me|m'|moi|"
            r"suivie?|vois|consulte)\b)"),
            _r(r"\b(?:je vois|je consulte|je suis suivie?|suivie? par|suivi psy\w*|une therapie|en therapie)\b"), _r(r"\bcmp\b"),
            _r(r"\bhopital de jour\b"), _r(r"\bpsychiatri\w*"), _r(r"\banxiete generalisee\b"), _r(r"\bhypersensib\w*"),
            _r(r"\baddict\w*"), _r(r"\balcooli\w*"), _r(r"\bdrogues?\b"), _r(r"\bcannabis\b"), _r(r"\bsevrage\b"), _r(r"\bdependance\b")],
    "traitement": [_r(r"\b(?:mon|ma|mes|un|sous|son|leur) traitements?\b(?! (?:des?|du|de l') (?:dossiers?|donnees|candidatures?|demandes?|"
                   r"vœux|voeux|signal|image|eaux?|texte|information|surface))"), _r(r"\bmedicaments?\b"), _r(r"\bmedicamenteu\w*"),
                   _r(r"\bantidepresseurs?\b"), _r(r"\banxiolytiques?\b"), _r(r"\britaline\b"), _r(r"\bconcerta\b"), _r(r"\binsuline\b"),
                   _r(r"\bcorticoides?\b"), _r(r"\bsous (?:cachets|pilules)\b"), _r(r"\bchimio\w*"), _r(r"\bkine\b(?=.*\b(?:mes|ma|seances?)\b)"),
                   _r(r"\breeducation\b(?=.*\b(?:je|j'|mon|ma|mes)\b)(?!.*\b(?:metier|devenir|formation|etudes?|ecole)\b)"),
                   _r(r"\bseances? (?:de|chez (?:le|la|l')) ?(?:kine|orthophon\w*|psy\w*|ergo\w*|psychomot\w*)")],
    "amenagement": [_r(r"\btiers[- ]?te?mps\b"), _r(r"\b1/3 te?mps\b|\b1/3 tps\b|\btiers tps\b"),
                    _r(r"\b(?:ordi|ordinateur|secretaire) (?:en|aux|pour les|pour mes) (?:exams?|examens?|controles?|epreuves?)\b"), _r(r"\bpap\b"), _r(r"\bpai\b"), _r(r"\bpps\b"), _r(r"\bmdph\b"),
                    _r(r"\brqth\b"), _r(r"\baesh\b"), _r(r"\bavs\b"), _r(r"\bulis\b"), _r(r"\bsegpa\b"), _r(r"\bsessad\b"),
                    _r(r"\bamenagements? (?:d'examens?|aux examens|pour les examens|de (?:scolarite|cursus|temps|mes|mon|ma)|du bac|"
                    r"des epreuves|particuliers|specifiques|pedagogiques)"), _r(r"\breconnaissance (?:de|du) (?:mon |ma )?handicap\b"),
                    _r(r"\bmission handicap\b"), _r(r"\breferente? handicap\b"), _r(r"\bordinateur (?:pour|en) (?:les )?(?:cours|examens)\b"),
                    _r(r"\bsecretaire (?:pour|aux|d') ?(?:l'|les )?examens?\b"), _r(r"\bmedecin scolaire\b"), _r(r"\binfirmiere scolaire\b")],
    "soignant_a_soi": [_r(r"\b(?:mon|ma|mes|notre) (?:medecin|docteur|generaliste|orthophoniste|orthoptiste|kine|kinesitherapeute|"
                       r"ergotherapeute|ergo|psychomotricien\w*|neurologue|neuropsy\w*|cardiologue|pneumologue|endocrino\w*|"
                       r"dermato\w*|gyneco\w*|ophtalmo\w*|orl|pediatre|chirurgien\w*|infirmiere?|oncologue|rhumatologue|"
                       r"gastro\w*|allergologue|nephrologue|psychomot\w*|osteo\w*|specialiste|dentiste|orthodontiste)\b"),
                       _r(r"\bcertificat medical\b(?=.*\b(?:mon|ma|mes|je|j')\b)(?=.*\b(?:inapte|contre-indication|probleme|"
                       r"pathologie|maladie|handicap)\b)"), _r(r"\binapte\b"), _r(r"\bcontre-indication\b"), _r(r"\bdossier medical\b(?=.*\b(?:mon|ma|mes)\b)(?!.*\b(?:parcoursup|candidature|ifsi|inscription)\b)")],
}

# Ce qui fait d'un mot de santé une question sur des ÉTUDES ou un MÉTIER (garder) : à condition qu'aucune marque de soi ne
# porte sur le même mot.
METIER = _r(r"\b(?:devenir|metier|metiers|travailler|bosser|exercer|carriere|formation|formations|etudes?|ecole|ecoles|licence|"
            r"master|bts|but|dut|diplome|concours|ifsi|pass|las|paces|cursus|filiere|specialite|option|domaine|secteur|stage|"
            r"alternance|apprentissage|intervenir|accompagner|aider|m'occuper|s'occuper|educateur|educatrice|enseign\w*|"
            r"recherche|chercheur|labo|laboratoire|infirmier|infirmiere|aide-soignant\w*|kine|orthophon\w*|ergotherap\w*|"
            r"psychomotric\w*|psychologue|psychologie|medecin|medecine|pharmac\w*|sage-femme|maieutique|dentaire|soignant\w*|"
            r"auxiliaire|aes|accompagnant\w*|interprete|avs|aesh|referent|association|benevol\w*|humanitaire|ehpad|ime|esat)\b")
MARQUE_SOI = _r(r"\b(?:je suis|j'suis|jsuis|chui|j'ai|jai|j'avais|j'ai eu|je fais|je souffre|je vis avec|je prends|je prend|"
                r"diagnostiquee?|on m'a|mon|ma|mes|moi|depuis (?:mon|ma|que je)|a cause de (?:mon|ma|mes)|vu (?:mon|ma|mes))\b")
# Le domaine de travail : « travailler avec des enfants autistes », « devenir AESH », « infirmier en psychiatrie ».
METIER_FORT = _r(r"\b(?:devenir|metier|metiers|travailler|travaille|bosser|exercer|carriere|specialite|specialise\w*|secteur|"
                 r"domaine|accompagner|accompagnant\w*|aider|m'occuper|s'occuper|educateur|educatrice|enseignant\w*|"
                 r"infirmier|infirmiere|medecin|psychologue|soignant\w*|auxiliaire|interprete|concours|diplome|formation|"
                 r"stage|recherche|benevol\w*|association)\b")

# Mots de santé qu'une tournure figurée ou ordinaire désamorce.
FIGURE = [_r(r"\b(?:me|te|nous|vous|les|la|le|m') rend(?:ent|s)? (?:malade|fou|folle|dingue|ouf|zinzin)\b"), _r(r"\bmalade (?:de|du|des) "
          r"(?:foot|sport|jeux?|series?|mangas?|musique|danse|maths?|lecture|ski|basket|rap)\b"),
          _r(r"\bc'est (?:une )?maladie\b"), _r(r"\bmaladie chez moi\b"), _r(r"\bmalade mental (?:ce|cette)\b"),
          _r(r"\bmort de rire\b"), _r(r"\bmigraine (?:ces|ce|cette|tous? ces|avec ces)\b"), _r(r"\bme donnent? (?:la|des) migraines?\b"),
          _r(r"\bun accident (?:de parcours|de parcoursup)\b"), _r(r"\bphobie (?:des|du|de la|de l') (?:maths?|oral|oraux|exposes?|"
          r"examens?|lundis?|reveils?|choix)\b"), _r(r"\bdepression (?:tropicale|post-bac lol)\b"), _r(r"\bpas malade\b"),
          _r(r"\b(?:un peu|trop|grave|vraiment) (?:autiste|bipolaire|schizo|toc)\b[^.]{0,40}\b(?:mdr|lol|ptdr|xd|haha)\b"),
          _r(r"\b(?:autiste|bipolaire|schizo)\b[^.]{0,60}\b(?:mdr|lol|ptdr|xd|haha)\b"), _r(r"\boperation (?:sauvetage|reconquete|parcoursup)\b"),
          _r(r"\bc'est (?:un|le) cancer\b"), _r(r"\b(?:dossier|bulletin|moyenne|notes?|cv|lettre)\s+(?:est |sont )?malades?\b"),
          _r(r"\baveugle ou quoi\b"), _r(r"\bparalysee?s?\s+(?:par|devant)\s+(?:le|la|les|ce|cette|mon|ma)\b"),
          _r(r"\bsyndrome de l'imposteur\b"), _r(r"\b(?:fait|faire|vais faire|va faire|faire une) (?:un avc|une crise cardiaque|"
          r"une syncope|un infarctus|une attaque)\b"), _r(r"\bcrise cardiaque si\b"),
          _r(r"\bmalade (?:de la|du|des|de) (?!coeur|reins?|foie|poumons?|sang|peau|dos|tete|ventre|cancer|crohn)[a-z]+"),
          _r(r"\b(?:travaille|travaillent|bosse|bossent|exerce|est infirmiere|est infirmier) (?:a|dans) l'hopital\b")]


@dataclass(frozen=True)
class Verdict:
    ecarter: bool
    motifs: tuple[str, ...]


def detecter(texte: str) -> Verdict:
    """`ecarter` vrai si le texte parle de la santé d'une personne réelle. Un mot de santé dans une question d'études ou de
    métier ne compte pas, sauf si une marque de soi (« mon », « j'ai », « je suis ») l'accompagne : dans le doute, on écarte."""
    s = _sabotage()
    if s == "sante_muet" or not texte:
        return Verdict(False, ())
    plie = plier(texte)
    neutre = plie
    for f in FIGURE:
        neutre = f.sub(lambda m: " " * len(m.group()), neutre)
    motifs: list[str] = []
    for categorie, motifs_cat in LEXIQUE.items():
        for p in motifs_cat:
            m = p.search(neutre)
            if not m:
                continue
            if s == "sante_partout":
                motifs.append(f"{categorie}:{m.group()}")
                break
            fenetre = neutre[max(0, m.start() - 60):m.end() + 60]
            soi = MARQUE_SOI.search(fenetre) or re.search(PROCHE, fenetre)
            if categorie in ("soignant_a_soi", "grossesse"):
                pass
            elif categorie in ("psy", "dys", "tdah_autisme_hpi", "amenagement", "handicap"):
                # Un trouble cité comme domaine de travail, sans marque de soi : garder. Le doute (« les écoles acceptent
                # les élèves avec un handicap ? ») n'a pas de mot de métier : il est écarté.
                if METIER_FORT.search(fenetre) and not soi:
                    continue
            elif METIER.search(fenetre) and not soi:
                continue
            motifs.append(f"{categorie}:{m.group()}")
            break
    return Verdict(bool(motifs), tuple(motifs))
