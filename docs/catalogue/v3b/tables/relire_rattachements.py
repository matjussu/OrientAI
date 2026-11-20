"""V3b couche 1 : table RELUE des rattachements des 198 lignes post-bac (ordre 2026-11-16-1340, étape 2).

Relecture ligne à ligne par Claudette 2 le 18/11/2026, sur `proposition_rattachements.json` (script
`proposer_rattachements.py`). Ce fichier porte les décisions ; il écrit `data/reference/v3b_rattachements.csv`.

Statuts :
- `rattache_nomme` : la fiche Parcoursup (catalogue 2026 ou open data 2025) nomme le programme, ou InserSup relie le
  nom du diplôme au nom commercial que porte la fiche ;
- `rattache_probable` : seul diplôme du lieu et du niveau ; la fiche ne nomme pas le programme, ou le nomme par un nom
  commercial que rien d'écrit ne relie au diplôme (règle de la CONCEPTION, section 3) ;
- `non_departage` : plusieurs diplômes peuvent réclamer la fiche, ou rien d'écrit ne relie fiche et diplôme : ni
  enrichi ni créé, raison écrite ;
- `aucune_fiche` : aucune fiche Parcoursup en base ne porte ce diplôme : fiche neuve à créer ;
- `hors_base` : le vœu existe dans le catalogue Parcoursup 2026 mais pas dans la base servie : ni créé ni enrichi
  (une fiche neuve doublerait un vœu Parcoursup), à traiter par un lot de base ;
- `meme_action` : l'action Onisep figure aussi à une autre ligne (lieu partenaire) : jamais une seconde fiche.

Contrôles bloquants (l'écriture échoue) : une fiche ne reçoit jamais deux diplômes ; chaque ligne `non_departage`,
`aucune_fiche`, `hors_base` ou `meme_action` a son motif ; chaque ligne de la proposition qui n'est ni `nomme` ni
`probable` a une décision écrite ici ; une fiche retenue est une candidate de la ligne ou une fiche nommée en base.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
SORTIE = DEPOT / "data/reference/v3b_rattachements.csv"
BASE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
RELECTEUR = "Claudette 2, 18/11/2026"

SEUL = "seul diplôme du lieu et du niveau"
COM = "nom commercial de l'école, rien d'écrit ne le relie au diplôme"


def d(statut: str, fiches: list[str], motif: str) -> dict:
    return {"statut": statut, "fiches": fiches, "motif": motif}


# Décisions de relecture, clé « AF|UAI ». Les lignes `nomme` et `probable` de la proposition qui n'y sont pas gardent
# la proposition, avec le motif par défaut.
DECISIONS = {
    # Corrections de propositions « nomme ».
    "AF.63297|0754493B": d("non_departage", [], "les fiches du lieu nomment « Juriste linguiste » (4) et « Programme "
                           "Grande École, International politics, law and economics » ; aucune ne nomme le management "
                           "international et la communication interculturelle ; le seul mot commun venait du nom de "
                           "l'école"),
    "AF.138646|0383471S": d("rattache_probable", ["psup:49048"], f"{SEUL} ; la fiche nomme « Bachelor Marketing et "
                            "business », un seul mot commun (marketing) avec « responsable développement commercial et "
                            "marketing »"),
    "AF.75626|0951266K": d("rattache_nomme", ["psup:26156", "psup:26157"], "les deux fiches nomment « Global BBA » ; "
                           "InserSup nomme ce diplôme « ... DE MANAGEMENT INTERNATIONAL (GLOBAL BBA) DE L'ESSEC » "
                           "(0951214D, M000231) ; l'autre diplôme du lieu (IA, Data et management) a sa propre fiche "
                           "40511"),
    # Lignes « non départagé » de la proposition, relues une à une.
    "AF.124768|0755839P": d("rattache_nomme", ["psup:43244"], "la fiche nomme « International BBA » ; InserSup nomme ce "
                            "diplôme « ... GESTION ET COMMERCE INTERNATIONAL (IBBA) » (0333326L, M000081)"),
    "AF.6680|0694594U": d("rattache_probable", ["psup:47830"], f"{SEUL} ; fiche « Bachelor in Business Development », {COM}"),
    "AF.20551|0060656F": d("rattache_probable", ["psup:26131"], f"{SEUL} ; fiche « Global BBA », {COM}"),
    "AF.101714|0922663V": d("rattache_probable", ["psup:31742"], f"{SEUL} ; fiche « Bachelor in International "
                            "Business », traduction d'« affaires internationales »"),
    "AF.60084|0340137P": d("rattache_probable", ["psup:26096"], f"{SEUL} ; fiche « Bachelor of International Business "
                           "Administration (BIBA) », traduction de « management international des affaires »"),
    "AF.94399|0750252S": d("rattache_nomme", ["psup:32210", "psup:51916", "psup:51917"], "trois parcours d'un "
                           "« Bachelor en management » ; seul diplôme du lieu et du niveau, en management"),
    "AF.102218|0756417T": d("rattache_probable", ["psup:44218"], f"{SEUL} ; fiche « Programme Bachelor in Management » ; "
                            "51927 « Bachelor Affaires et Relations Internationales » nomme un autre programme, absent de "
                            "l'Onisep à ce lieu : écartée"),
    "AF.143823|0753111Z": d("rattache_probable", ["psup:49582"], "fiche « Tech for Management », traduction de "
                            "« management technologique » ; les deux autres fiches du lieu nomment le management "
                            "international (autre diplôme, AF.78412)"),
    "AF.78412|0753111Z": d("rattache_probable", ["psup:26223", "psup:39862"], "fiches « Bachelor Management "
                           "International » et « International Bachelor in Management », pour « management général et "
                           "international » ; « Tech for Management » va au management technologique (AF.143823)"),
    "AF.146395|0753636V": d("rattache_probable", ["psup:53057"], f"{SEUL} ; fiche « Bachelor Business Development », "
                            "traduction de « développement des entreprises »"),
    "AF.115831|0750252S": d("rattache_probable", ["psup:48278"], f"{SEUL} (bac+4) ; fiche « Global BBA, International "
                            f"BBA cursus anglophone », {COM}"),
    "AF.64119|0061770S": d("rattache_probable", ["psup:39081", "psup:39082", "psup:43192"], f"{SEUL} ; trois parcours de "
                           "l'« International BBA » de l'EDHEC à Nice ; InserSup nomme le diplôme sans la marque"),
    "AF.133444|0951266K": d("rattache_nomme", ["psup:40511"], "fiche 40511 « Diplôme d'études supérieures en Data, IA "
                            "et Management » (ESSEC et CentraleSupélec, UAI 0951214D, autre UAI que le lieu Onisep) ; les "
                            "fiches 26156 et 26157 sont le Global BBA"),
    "AF.109421|0690197P": d("rattache_probable", ["psup:26203", "psup:31992", "psup:31997", "psup:39326",
                                                   "psup:39327"],
                            "cinq fiches « Global BBA » (dont trois parcours Talents à distance) ; l'autre diplôme du "
                            "lieu, science des données (AF.119679), a sa fiche 45550 ; nom commercial seul"),
    "AF.119679|0690197P": d("rattache_nomme", ["psup:45550"], "fiche 45550 « Bachelor Data science for responsible "
                            "business » (École centrale de Lyon et emlyon, UAI 0690187D), traduction du titre RNCP "
                            "« Science des données pour une entreprise responsable »"),
    "AF.92521|0760167U": d("rattache_probable", ["psup:26126"], f"{SEUL} ; fiche « Global BBA », {COM}"),
    "AF.142938|0932857A": d("rattache_probable", ["psup:50576"], f"{SEUL} (bac+4) ; fiche « Global BBA », {COM}"),
    "AF.142613|0451493D": d("aucune_fiche", [], "la seule fiche du lieu au même niveau, 32466 « BACHELOR BUSINESS », "
                            "ne nomme pas la communication multimédia ; elle va au bachelor commerce et management "
                            "opérationnel (AF.55206) ; aucune autre fiche ne nomme ce diplôme au catalogue 2026"),
    "AF.55206|0451493D": d("rattache_probable", ["psup:32466"], "fiche « BACHELOR BUSINESS » ; des deux diplômes du lieu, "
                           "le seul de commerce (l'autre est la communication multimédia, AF.142613)"),
    "AF.94351|0371790V": d("rattache_probable", ["psup:31887"], "fiche « BACHELOR BUSINESS » ; les autres diplômes du "
                           "lieu sont le tourisme (fiche 31891 nommée) et la communication multimédia"),
    "AF.116808|0371790V": d("aucune_fiche", [], "aucune fiche du lieu ne nomme la communication multimédia : 31887 "
                            "« BACHELOR BUSINESS » va au commerce (AF.94351), 31891 au tourisme (AF.102190)"),
    "AF.87732|0171427J": d("rattache_probable", ["psup:31885"], "fiche « BACHELOR BUSINESS » ; les autres diplômes du "
                           "lieu sont le tourisme (fiche 31886 nommée) et la communication multimédia"),
    "AF.33606|0171427J": d("aucune_fiche", [], "aucune fiche du lieu ne nomme la communication multimédia : 31885 va au "
                           "commerce (AF.87732), 31886 au tourisme (AF.28041)"),
    "AF.143088|0134164F": d("rattache_nomme", ["psup:26149"], "fiche « Bachelor en Management International » = "
                            "« diplôme de management international »"),
    "AF.40731|0694373D": d("non_departage", [], "une fiche « Bachelor in Management » (25368) et deux diplômes au lieu "
                           "et au niveau (gestion et commerce international ; management des industries créatives) ; "
                           "rien d'écrit ne départage"),
    "AF.142745|0694373D": d("non_departage", [], "même fiche 25368 « Bachelor in Management » que AF.40731 ; rien "
                            "d'écrit ne départage"),
    "AF.115890|0922973G": d("rattache_probable", ["psup:47214"], f"{SEUL} (bac+4) ; fiche « IBBA », traduction de "
                            "« management des affaires internationales »"),
    "AF.66901|0101059X": d("rattache_probable", ["psup:28974"], f"{SEUL} ; fiche « Bachelor en Management (BeM) »"),
    "AF.53505|0753620C": d("rattache_nomme", ["psup:26047", "psup:35525", "psup:35526"], "trois parcours du « Bachelor "
                           "en Management International » (dont « Full English Track ») = « diplôme en management "
                           "international »"),
    "AF.78881|0754566F": d("rattache_probable", ["psup:35964"], "fiche « Bachelor of Arts in Fashion Design », "
                           "traduction de « designer concepteur de mode » ; 35963 va au chef de projet mode (AF.98692)"),
    "AF.116304|0942524H": d("rattache_probable", ["psup:50523"], f"{SEUL} (bac+4) ; fiche « BBA International », {COM}"),
    "AF.42400|0593202K": d("rattache_probable", ["psup:31741", "psup:50586"], f"{SEUL} ; fiches « Bachelor in "
                           "International Business », traduction d'« affaires internationales »"),
    "AF.142491|0922846U": d("rattache_nomme", ["psup:52270"], "fiche « Diplôme de manager international - IBBA » = "
                            "titre RNCP"),
    "AF.19729|0352305R": d("rattache_probable", ["psup:26305"], f"{SEUL} ; fiche « Programme Bachelor in Management » ; "
                           "48761 « Bachelor Affaires et Relations Internationales » nomme un autre programme, absent de "
                           "l'Onisep à ce lieu : écartée"),
    "AF.101666|0922007G": d("rattache_probable", ["psup:33549", "psup:39130"], f"{SEUL} ; deux parcours du « Bachelor de "
                            "responsable en gestion et management des entreprises »"),
    "AF.104781|0590346F": d("rattache_probable", ["psup:31991"], "fiche « Global BBA » ; l'autre diplôme du lieu "
                            "(management et sciences de l'ingénieur) a sa fiche nommée 45549"),
    "AF.29662|0691503J": d("rattache_probable", ["psup:31184", "psup:52353", "psup:52354", "psup:52355"],
                           f"{SEUL} ; quatre parcours du « Bachelor in Business » de l'ESDES"),
    "AF.73695|0130239P": d("rattache_nomme", ["psup:26296"], "la fiche nomme « International BBA » ; InserSup nomme ce "
                           "diplôme « ... GESTION ET COMMERCE INTERNATIONAL (IBBA) » (0333326L, M000081)"),
    "AF.27254|0382778N": d("rattache_probable", ["psup:44895"], f"{SEUL} (bac+4) ; fiche « International BBA », {COM}"),
    "AF.104654|0673172J": d("rattache_nomme", ["psup:38427"], "fiche « Bachelor en Management International » = "
                            "« diplôme de management international »"),
    "AF.41283|0752304X": d("rattache_nomme", ["psup:24113"], "fiche « Programme Grandes Écoles, grade master » : le "
                           "programme grande école de l'ISTEC"),
    "AF.125697|0601223D": d("rattache_probable", ["psup:43298"], f"{SEUL} ; fiche « International BBA, parcours double "
                            "diplôme en ingénierie digitale et management » ; diplôme délivré par l'EDHEC"),
    "AF.43872|0741787R": d("rattache_probable", ["psup:52351", "psup:52352"], f"{SEUL} ; deux parcours du « Bachelor in "
                           "Business » de l'ESDES à Annecy"),
    "AF.61860|0595953A": d("rattache_probable", ["psup:47377", "psup:47378", "psup:47379"], "fiches « Design Produit », "
                           "« Design Transport », « Design 3D » : les seules fiches de design du lieu ; les autres "
                           "nomment l'animation et le jeu vidéo (autres diplômes)"),
    "AF.18841|0100744E": d("rattache_probable", ["psup:26205"], f"{SEUL} (bac+5) ; fiche « Design global »"),
    "AF.60668|0630109B": d("rattache_nomme", ["psup:23473"], "fiche « Bachelor en Management International » ; 33551 va "
                           "au digital marketing (AF.101605)"),
    "AF.10092|0442085C": d("rattache_probable", ["psup:26291"], f"{SEUL} (bac+5) ; fiche « Diplôme de design »"),
    "AF.33999|0510088U": d("rattache_probable", ["psup:26125", "psup:47219"], f"{SEUL} (bac+4) ; deux fiches « Global "
                           f"BBA », {COM}"),
    "AF.115805|0923011Y": d("rattache_probable", ["psup:39681", "psup:44223"], f"{SEUL} (bac+4) ; fiches « Global "
                            f"Business », {COM}"),
    "AF.68289|0422302Z": d("rattache_probable", ["psup:47831"], f"{SEUL} ; fiche « Bachelor in Business Development », "
                           f"{COM}"),
    "AF.94374|0694280C": d("rattache_nomme", ["psup:26147"], "fiche « Bachelor en Management International » = "
                           "« diplôme de management international »"),
    "AF.17673|0290127F": d("rattache_probable", ["psup:18079", "psup_app:52974"], f"{SEUL} ; fiche « Bachelor en "
                           "Management » et sa version en apprentissage"),
    "AF.94398|0451779P": d("rattache_nomme", ["psup:32213", "psup:51918", "psup:52801"], "trois parcours du « Bachelor "
                           "en management » de l'ISC ; seul diplôme du lieu et du niveau"),
    "AF.143750|0062309C": d("rattache_nomme", ["psup:51307"], "fiche « Bachelor en Management International » = "
                            "« diplôme en management international »"),
    "AF.40380|0922593U": d("rattache_nomme", ["psup:26148"], "fiche « Bachelor en Management International » = "
                           "« diplôme de management international »"),
    "AF.49504|0590350K": d("rattache_probable", ["psup:39079", "psup:39080", "psup:39083", "psup:39107", "psup:50992",
                                                  "psup:50993"],
                           f"{SEUL} ; six parcours de l'« International BBA » de l'EDHEC à Roubaix"),
    # Lignes sans fiche au même UAI (N1, N2).
    "AF.126558|0755237K": d("rattache_nomme", ["psup_app:53517"], "fiche en apprentissage « Diplôme supérieur en "
                            "Management (Bac +3) » du même UAI"),
    "AF.150372|0693453D": d("hors_base", [], "l'Institut Lyfe a 6 vœux au catalogue Parcoursup 2026 (« Bachelor "
                            "Management ... », 32258, 32259, 53089, 53090, bac+3) ; aucun n'est dans la base servie"),
    "AF.24628|0693453D": d("hors_base", [], "vœux bac+4 de l'Institut Lyfe au catalogue Parcoursup 2026 (32263, 32264) ; "
                           "absents de la base servie"),
    "AF.1620|0693453D": d("hors_base", [], "vœux bac+3 de l'Institut Lyfe au catalogue Parcoursup 2026 ; absents de la "
                          "base servie"),
    "AF.134128|0597209R": d("meme_action", [], "même action Onisep que la ligne SKEMA Lille (0590346F), fiche nommée "
                            "45549 ; ITEEM est le lieu partenaire"),
    "AF.57525|0756500H": d("aucune_fiche", [], "aucune fiche Sports Management School au catalogue Parcoursup 2026 ; "
                           "diplôme délivré par l'EDC (cas 5 de la CONCEPTION)"),
    "AF.18764|0062120X": d("aucune_fiche", [], "aucune fiche Besign au catalogue Parcoursup 2026"),
    "AF.40459|0062226M": d("meme_action", [], "même action Onisep que la ligne ESRA Nice (0061690E), fiche nommée 26439 ; "
                           "l'EUR de Cannes est le lieu partenaire"),
    "AF.101680|0763564L": d("meme_action", [], "même action Onisep que la ligne NEOMA (0760167U), fiches nommées 35461 et "
                            "35795 (dont le parcours Gastronomie, Fauchon) ; l'École Fauchon est le lieu partenaire"),
    "AF.59367|0062226M": d("meme_action", [], "même action Onisep que la ligne ESRA Nice (0061690E), fiche nommée "
                           "26445 ; l'EUR de Cannes est le lieu partenaire"),
    "AF.138186|0161235F": d("aucune_fiche", [], "les fiches de l'école Émile Cohl au catalogue 2026 sont à Lyon (26202, "
                            "39613) ; aucune à Angoulême"),
    "AF.145513|0923166S": d("aucune_fiche", [], "les fiches d'IGENSIA Alternance à Nanterre sont des BTS ; aucune ne "
                            "nomme ce bachelor"),
    "AF.67587|9830642F": d("aucune_fiche", [], "aucune fiche EGC à Nouméa au catalogue Parcoursup 2026"),
    "AF.115719|0942381C": d("aucune_fiche", [], "les fiches de l'ISIT au catalogue 2026 sont à Paris (0754493B) et ne "
                            "nomment pas ce diplôme ; aucune à Arcueil"),
    "AF.80624|0333364C": d("hors_base", [], "vœu 26220 « Bachelor Arts culinaires » de Ferrandi Bordeaux au catalogue "
                           "Parcoursup 2026, absent de la base servie"),
    "AF.94383|0383551D": d("rattache_probable", ["psup:12042"], "fiche « EGC Business School de Villefontaine », même "
                           "commune, autre UAI (0380272Z), bac+3, sans nom de programme ; seule fiche EGC du lieu"),
    "AF.101681|0932902Z": d("aucune_fiche", [], "la seule fiche du lieu (51318) est l'« International BBA » bac+4 de GEM, "
                            "un autre diplôme ; aucune fiche ne nomme le développement digital et commercial à Pantin"),
    "AF.55326|0383504C": d("rattache_probable", ["psup:446"], "fiche « IDRAC Business School, campus de Grenoble », "
                           "autre UAI (0383384X), bac+3 ; seule fiche IDRAC de la commune"),
    "AF.32942|0753184D": d("hors_base", [], "vœux 26219 et 51042 de Ferrandi Paris au catalogue Parcoursup 2026, "
                           "absents de la base servie ; l'un d'eux peut être ce diplôme"),
    "AF.44589|0753184D": d("hors_base", [], "vœux 26219 et 51042 de Ferrandi Paris (« Bachelor Arts culinaires ») au "
                           "catalogue Parcoursup 2026, absents de la base servie"),
    "AF.94760|0597001P": d("rattache_probable", ["psup:30793"], "fiche « EGC Business School Lille », autre UAI "
                           "(0596163D), bac+3, sans nom de programme ; seule fiche EGC de Lille"),
    "AF.24855|0312012U": d("rattache_probable", ["psup:26098"], "fiche « TBS Education, Bachelor en Management », autre "
                           "UAI (0310156B), bac+3 ; seule fiche TBS de la commune"),
    "AF.108460|0353065S": d("hors_base", [], "vœu 32879 « Bachelor Arts culinaires » de Ferrandi Rennes au catalogue "
                            "Parcoursup 2026, absent de la base servie"),
    "AF.108461|0353065S": d("hors_base", [], "vœu 32879 de Ferrandi Rennes au catalogue Parcoursup 2026, absent de la "
                            "base servie ; nomme les arts culinaires, peut-être pas ce diplôme"),
    "AF.20692|0301829A": d("rattache_probable", ["psup:18261"], "fiche « EGC Nîmes », autre UAI (0300112E), bac+3, "
                           "sans nom de programme ; seule fiche EGC de Nîmes"),
}

# Après la relecture indépendante (18/11, comparaison de Jarvis) : règle « non départagé sauf preuve écrite citée ».
# - Fiche d'un AUTRE UAI que le lieu : gardée seulement si une source écrit le même site (coordonnées Onisep et catalogue
#   Parcoursup 2026 à moins de 100 m, ou UAI du catalogue égal à celui du lieu) ;
# - « probable » avec un autre diplôme au même lieu et au même niveau : gardé seulement si une source écrit le lien
#   (page de l'action dans l'export Onisep, champ « AF page web », qui nomme le programme de la fiche).
ONISEP_PAGE = "page de l'action dans l'export Onisep (« AF page web ») : "
APRES_RELECTURE = {
    "AF.94383|0383551D": d("non_departage", [], "fiche 12042 sous un autre UAI (0380272Z) ; coordonnées Onisep et "
                           "Parcoursup à 2 009 m : le même site n'est pas écrit (relecture indépendante, R-03 et sœurs)"),
    "AF.55326|0383504C": d("non_departage", [], "fiche 446 sous un autre UAI (0383384X) ; coordonnées à 407 m, adresse "
                           "non concordante : le même site n'est pas écrit (relecture indépendante, R-10)"),
    "AF.94760|0597001P": d("rattache_probable", ["psup:30793"], "fiche 30793 sous un autre UAI (0596163D) ; même site "
                           "écrit : coordonnées Onisep et catalogue Parcoursup 2026 à 15 m ; seule fiche EGC de Lille"),
    "AF.24855|0312012U": d("rattache_probable", ["psup:26098"], "fiche 26098 sous un autre UAI (0310156B) ; même site "
                           "écrit : coordonnées Onisep et catalogue Parcoursup 2026 à 42 m ; « Bachelor en Management »"),
    "AF.20692|0301829A": d("rattache_probable", ["psup:18261"], "le catalogue Parcoursup 2026 donne à la fiche 18261 "
                           "l'UAI du lieu (0301829A ; la base porte 0300112E) ; « EGC de Nîmes », sans nom de programme"),
    "AF.109421|0690197P": d("rattache_nomme", ["psup:26203", "psup:31992", "psup:31997", "psup:39326", "psup:39327"],
                            ONISEP_PAGE + "em-lyon.com/fr/etudiant/bachelor/global-bba ; les cinq fiches nomment « Global "
                            "BBA » ; l'autre diplôme du lieu a pour page « bsc-data-science » et sa fiche 45550"),
    "AF.119679|0690197P": d("rattache_nomme", ["psup:45550"], ONISEP_PAGE + "em-lyon.com/fr/etudiant/bachelor/"
                            "bsc-data-science ; fiche 45550 « Bachelor Data science for responsible business » (École "
                            "centrale de Lyon et emlyon, UAI 0690187D)"),
    "AF.104781|0590346F": d("rattache_nomme", ["psup:31991"], ONISEP_PAGE + "skema.edu/fr/programmes/global-bba ; la "
                            "fiche nomme « Global BBA » ; l'autre diplôme du lieu a pour page « bachelor-en-management-et-"
                            "sciences-de-lingenieur » et sa fiche 45549"),
    "AF.55206|0451493D": d("rattache_nomme", ["psup:32466"], ONISEP_PAGE + "excelia-group.fr/.../excelia-business-school/"
                           "bachelor-business-bac3 ; la fiche nomme « BACHELOR BUSINESS » ; la communication multimédia "
                           "a pour page « bachelor-communication-et-strategies-digitales » (Excelia Communication School ; "
                           "document des places, page 46)"),
    "AF.94351|0371790V": d("rattache_nomme", ["psup:31887"], ONISEP_PAGE + "excelia-group.fr/.../bachelor-business-bac3 ; "
                           "la fiche nomme « BACHELOR BUSINESS » ; la communication multimédia a une autre page"),
    "AF.87732|0171427J": d("rattache_nomme", ["psup:31885"], ONISEP_PAGE + "excelia-group.fr/.../bachelor-business-bac3 ; "
                           "la fiche nomme « BACHELOR BUSINESS » ; la communication multimédia a une autre page"),
    "AF.143823|0753111Z": d("rattache_nomme", ["psup:49582"], ONISEP_PAGE + "psbedu.paris/fr/programmes/"
                            "bachelor-tech-management ; la fiche nomme « Tech for Management » ; le document des places "
                            "écrit « PSB Programme en Tech for Management (Bac+3) » (ligne 180)"),
    "AF.78412|0753111Z": d("non_departage", [], "fiches 26223 « Bachelor Management International » et 39862 "
                           "« International Bachelor in Management » ; le document des places écrit « Programme en "
                           "management général et international (Bac+3) » (ligne 179) : nom partiel, aucune preuve écrite "
                           "du lien ; un autre diplôme au lieu et au niveau (arbitrage de Jarvis, 18/11)"),
    "AF.78881|0754566F": d("rattache_nomme", ["psup:35964"], ONISEP_PAGE + "ifmparis.fr/.../bachelor-fashion-design ; la "
                           "fiche nomme « Bachelor of Arts in Fashion Design » ; 35963 va au chef de projet mode (page "
                           "« bsc-management-de-la-mode-et-des-industries-creatives »)"),
    "AF.61860|0595953A": d("rattache_nomme", ["psup:47377", "psup:47378", "psup:47379"], ONISEP_PAGE + "rubika-edu.com/"
                           "formations/design/ ; les trois fiches nomment le design (produit, transport, 3D) ; les autres "
                           "diplômes du lieu ont pour pages « animation » et « jeuxvideo »"),
    "AF.101680|0763564L": d("meme_action", [], "même action Onisep que la ligne NEOMA (0760167U) ; la fiche du parcours "
                            "Gastronomie (35461) nomme FAUCHON ; la fiche 35795 (parcours Distribution, ECAL) porte le "
                            "même diplôme à NEOMA, jamais l'École Fauchon"),
}
DECISIONS.update(APRES_RELECTURE)

# Fiches hors du lieu de l'action (Jarvis, 18/11, après R-30 : une fiche ne s'enrichit avec les données d'une action que
# si elle est au lieu de cette action ; sinon ni prix, ni places, ni emploi). Mesure : `mesurer_lieux_fiches.py`
# (`mesure_lieux_fiches.json`), adresse Onisep géocodée par l'IGN. Les autres fiches à plus de 300 m des coordonnées
# Onisep (48 sur 54) sont au même UAI, sous l'unique adresse Onisep de cet UAI, et le nom du catalogue nomme la commune du lieu.
EMLYON = ("aucune action Onisep du Global BBA hors de Lyon (une seule, AF.109421 ; le lieu emlyon de Paris, 0755975M, "
          "ne l'a pas) ; fiche publique Parcoursup introuvable (404, lue le 18/11)")
DISTANCE = "l'action Onisep est « cours en présentiel » : un vœu entièrement à distance n'est pas au lieu de l'action"
HORS_LIEU = {
    "psup:31997": "catalogue 2026 à Saint-Étienne (commune et coordonnées, à 48,7 km de l'adresse du lieu) ; " + EMLYON,
    "psup:39327": "catalogue 2026 à Saint-Étienne, à 48,7 km, et « entièrement à distance » ; " + EMLYON,
    "psup:39326": "catalogue 2026 à Paris, à 392 km, et « entièrement à distance » ; " + EMLYON,
    "psup:31992": "« Entièrement en distanciel » (catalogue et fiche Parcoursup, lue le 18/11) ; " + DISTANCE,
    "psup:47821": "« réservée aux Sportifs de Haut Niveau uniquement - Entièrement en distanciel » (catalogue) ; " + DISTANCE,
    "psup:39083": "« Enseigné sur le campus de la FLD à Issy-les-Moulineaux » (fiche Parcoursup, lue le 18/11) ; catalogue à "
                  "Issy-les-Moulineaux, à 216 km du lieu de Roubaix ; aucune action Onisep de ce diplôme à Issy",
    "psup:39107": "même vœu double diplôme au catalogue 2026, à Issy-les-Moulineaux, à 216 km du lieu de Roubaix ; aucune "
                  "action Onisep de ce diplôme à Issy",
}

# InserSup : corrections de la proposition (`insersup_propose`), clé « AF|UAI ». Valeur : (UAI, code) ou None, et motif.
INSERSUP = {
    # Après la seconde passe du relecteur des 144 (Jarvis, 18/11) : liens à un autre UAI dont la ligne ne nomme pas
    # l'école. EUR de Cannes : ligne « même action », sans fiche ; la ligne de l'ESRA ne lui revient pas.
    "AF.40459|0062226M": (None, "même action que la ligne ESRA Nice, sans fiche ; aucune ligne InserSup de l'école du lieu"),
    "AF.115805|0923011Y": (("0332818J", "M000004"), "libellé « DIPLOME DE MANAGER INTERNATIONAL DE L'ECOLE DE COMMERCE "
                           "EUROPEENE (ECE) » : nom de l'école du lieu (« INSEEC - École de Commerce Européenne ») écrit avec une "
                           "faute d'InserSup ; certificateurs « Centre d'études européen » du même groupe (table des tiers)"),
    "AF.75626|0951266K": (("0951214D", "M000231"), "libellé « ... (GLOBAL BBA) DE L'ESSEC », UAI de l'ESSEC dans "
                          "InserSup"),
    "AF.73685|0820822Y": (("0121367W", "M000021"), "libellé « ... DE L'EGC OCCITANIE »"),
    "AF.94382|0431058S": (("0121367W", "M000021"), "libellé « ... DE L'EGC OCCITANIE »"),
    "AF.27138|0650948C": (("0121367W", "M000021"), "libellé « ... DE L'EGC OCCITANIE »"),
    "AF.20692|0301829A": (("0121367W", "M000021"), "libellé « ... DE L'EGC OCCITANIE »"),
    "AF.124652|0755964A": (("0781981E", "M000178"), "libellé « ... DE SUP DE V »"),
    "AF.47009|0783672T": (("0781981E", "M000178"), "libellé « ... DE SUP DE V »"),
    "AF.36561|0783676X": (("0781997X", "8000243"), "libellé « ... (DESTIS) DE 3IS »"),
    "AF.143750|0062309C": (("0753620C", "M000161"), "libellé « DIPLOME EN MANAGEMENT INTERNATIONAL DE L'ISG »"),
}

DEFAUT = {"nomme": ("rattache_nomme", "la fiche nomme le programme : mots communs {m}"),
          "probable": ("rattache_probable", SEUL + " ; la fiche ne nomme pas le programme")}


def main() -> None:
    prop = json.loads((ICI / "proposition_rattachements.json").read_text(encoding="utf-8"))["lignes"]
    cles = {f"{l['AF']}|{l['uai']}" for l in prop}
    inconnues = sorted(set(DECISIONS) - cles) + sorted(set(INSERSUP) - cles)
    if inconnues:
        raise SystemExit(f"décisions sur des lignes absentes de la proposition : {inconnues}")
    con = sqlite3.connect(f"file:{BASE}?immutable=1", uri=True)
    en_base = {r[0] for r in con.execute("SELECT id FROM formation WHERE espace IN ('psup','psup_app')")}
    lignes, manque, vus_hors = [], [], set()
    for l in prop:
        k = f"{l['AF']}|{l['uai']}"
        if k in DECISIONS:
            dec = DECISIONS[k]
        elif l["proposition"] in DEFAUT:
            st, motif = DEFAUT[l["proposition"]]
            mots_ = sorted({m for c in l["candidates"] if c["id"] in l["retenues_proposees"] for m in c["mots_communs"]})
            dec = d(st, l["retenues_proposees"], motif.format(m=", ".join(mots_)))
        else:
            manque.append(k)
            continue
        hors = [f for f in dec["fiches"] if f in HORS_LIEU]
        if hors:
            dec = dict(dec, fiches=[f for f in dec["fiches"] if f not in HORS_LIEU],
                       motif=dec["motif"] + " ; fiches hors du lieu de l'action, sans enrichissement : "
                       + " ; ".join(f"{f} ({HORS_LIEU[f]})" for f in hors))
            vus_hors.update(hors)
        for f in dec["fiches"] + hors:
            if f not in en_base:
                raise SystemExit(f"{k} : fiche {f} absente de la base servie")
        if dec["statut"] not in ("rattache_nomme", "rattache_probable") and dec["fiches"]:
            raise SystemExit(f"{k} : statut {dec['statut']} avec des fiches")
        if dec["statut"] in ("rattache_nomme", "rattache_probable") and not dec["fiches"]:
            raise SystemExit(f"{k} : rattachée sans fiche")
        ins = l["insersup_propose"]
        if k in INSERSUP:
            choix, imotif = INSERSUP[k]
            ins_u, ins_c, portee = (choix or ("", ""))[0], (choix or ("", ""))[1], (
                "lieu" if choix and choix[0] == l["uai"] else "ecole_certificatrice" if choix else "aucune")
        elif ins["portee"] != "aucune":
            ins_u, ins_c, portee, imotif = ins["uai"], ins["diplome"], ins["portee"], "titre RNCP inclus dans le libellé"
        else:
            ins_u, ins_c, portee, imotif = "", "", "aucune", "aucune ligne InserSup ne porte le titre RNCP à cet UAI ou à " \
                                                          "celui d'un certificateur"
        lignes.append({"cle": k, "AF": l["AF"], "uai": l["uai"], "classe": l["classe"], "lieu": l["lieu"],
                       "commune": l["commune"], "intitule_onisep": l["intitule_onisep"], "rncp": l["rncp"],
                       "rncp_type": l["rncp_type"], "sortie": l["sortie"], "statut": dec["statut"],
                       "fiches": " ".join(dec["fiches"]), "fiches_hors_lieu": " ".join(hors), "motif": dec["motif"], "insersup_uai": ins_u,
                       "insersup_diplome": ins_c, "insersup_portee": portee, "insersup_motif": imotif,
                       "relecteur": RELECTEUR})
    if manque:
        raise SystemExit(f"{len(manque)} ligne(s) sans décision : {manque}")
    if set(HORS_LIEU) - vus_hors:
        raise SystemExit(f"fiches hors lieu absentes des lignes rattachées : {sorted(set(HORS_LIEU) - vus_hors)}")
    # Contrôle bloquant T-V3B-RATTACHE : une fiche ne reçoit jamais deux diplômes.
    par_fiche = defaultdict(list)
    for x in lignes:
        for f in x["fiches"].split():
            par_fiche[f].append(x["cle"])
    doubles = {f: v for f, v in par_fiche.items() if len(v) > 1}
    if doubles:
        raise SystemExit(f"fiches données à deux diplômes : {doubles}")
    # Valeur seule (CONCEPTION, section 3) : couples non départagés dont tous les diplômes ont le même type RNCP.
    for x in lignes:
        x["valeur_seule"] = ""
    groupes = defaultdict(list)
    for x in lignes:
        if x["statut"] == "non_departage":
            groupes[(x["uai"], x["sortie"])].append(x)
    for g in groupes.values():
        if len(g) > 1 and len({x["rncp_type"] for x in g}) == 1:
            for x in g:
                x["valeur_seule"] = "oui : tous les diplômes du couple ont le type « %s »" % x["rncp_type"]
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    from collections import Counter
    print(json.dumps({"lignes": len(lignes), "statuts": dict(Counter(x["statut"] for x in lignes)),
                      "fiches_rattachees": len(par_fiche), "insersup": dict(Counter(x["insersup_portee"] for x in lignes)),
                      "valeur_seule": sum(1 for x in lignes if x["valeur_seule"])}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
