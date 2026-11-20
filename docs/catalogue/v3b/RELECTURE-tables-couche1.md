# V3b couche 1 : tables relues avant tout ajout (18/11/2026)

Ordre 2026-11-16-1340, étape 2 (plan de recette de la CONCEPTION, section 10, point 2), méthode validée par Jarvis le
18/11. Claudette 2. **Rien n'est ajouté à la base** : trois tables de référence, chacune proposée par un script puis
relue ligne à ligne, et un dossier fermé pour un relecteur indépendant que lance Jarvis.

| Table | Fichier | Lignes | Script de proposition | Relecture (décisions écrites) |
|---|---|---|---|---|
| Rattachements | `data/reference/v3b_rattachements.csv` | 198 (post-bac) | `tables/proposer_rattachements.py` | `tables/relire_rattachements.py` |
| Tiers | `data/reference/v3b_tiers.csv` | 66 | (dans le script de relecture) | `tables/relire_tiers.py` |
| Places 2026 | `data/reference/v3b_places_2026.csv` | 252 lignes de places, 913 portes | `tables/extraire_places.py`, `tables/proposer_places.py` | `tables/relire_places.py` |

Rejouer : `proposer_rattachements.py`, `relire_rattachements.py`, `relire_tiers.py`, `extraire_places.py`,
`proposer_places.py`, `relire_places.py`, dans cet ordre (lecture seule, gratuit ; les deux JSON de proposition,
4,4 Mo et 0,5 Mo, ne sont pas versionnés : ils se régénèrent). Chaque script de relecture échoue si une ligne n'a pas
de décision, si une fiche reçoit deux diplômes, ou si une décision vise une ligne dont le texte a changé.

## 1. Rattachements

| Statut | Lignes | Ce que c'est |
|---|---|---|
| `rattache_nomme` | 105 (97 avant la relecture indépendante, section 6) | la fiche nomme le programme (catalogue Parcoursup 2026 ou open data 2025), ou InserSup relie le nom du diplôme au nom commercial de la fiche |
| `rattache_probable` | 65 (76 avant) | seul diplôme du lieu et du niveau ; la fiche ne nomme pas le programme, ou le nomme par un nom commercial que rien d'écrit ne relie au diplôme (« Global BBA », « Bachelor in Business ») |
| `aucune_fiche` | 10 | aucune fiche en base ne porte ce diplôme : fiche neuve |
| `hors_base` | 8 | le vœu existe au catalogue Parcoursup 2026 mais pas dans la base servie (Ferrandi Paris, Bordeaux, Rennes ; Institut Lyfe) : ni créé ni enrichi |
| `meme_action` | 4 | même action Onisep listée à un second lieu (partenaire) : jamais une seconde fiche |
| `non_departage` | 6 (3 avant) | BSB Lyon (deux diplômes, une fiche « Bachelor in Management ») ; ISIT Paris (aucune fiche ne nomme ce diplôme) ; EGC Villefontaine et IDRAC Grenoble (fiche d'un autre UAI, même site non écrit) ; PSB « management général et international » (nom partiel), section 6 |

232 fiches Parcoursup reçoivent un diplôme (236 avant la section 6), aucune n'en reçoit deux. InserSup : 59 lignes au même lieu, 60 à l'UAI d'un
certificateur RNCP (portée : l'école, tous ses lieux), 79 sans ligne.

**Ce que la relecture a changé par rapport à la proposition, et pourquoi** :
- **Sources de nom ajoutées** : le catalogue Parcoursup 2026 (`data/raw/cartographie_parcoursup_2026.csv`) nomme le
  programme dans le nom d'établissement (« ESSEC Business School - Global BBA - track francophone ») ; InserSup nomme le
  diplôme avec sa marque (« ... DE MANAGEMENT INTERNATIONAL (GLOBAL BBA) DE L'ESSEC », 0951214D, M000231). **Le cas
  ESSEC de la CONCEPTION (section 3, B516) est levé par ces deux preuves** : `psup:26156` et `psup:26157` sont les deux
  voies du Global BBA (RNCP40810) ; le diplôme avec CentraleSupélec (RNCP38068) a sa propre fiche, `psup:40511`, sous
  l'UAI de l'ESSEC dans Parcoursup.
- **Témoins Orléans et Tours** (RELECTURE-doublons) : « communication multimédia » ne reçoit aucune fiche ; 32466 et
  31887 « BACHELOR BUSINESS » vont au bachelor commerce et management opérationnel. Même lecture à La Rochelle.
- **Diplômes en partenariat sous un autre UAI** : emlyon et Centrale Lyon, « Bachelor Data science for responsible
  business » (`psup:45550`, UAI 0690187D) ; ESSEC et CentraleSupélec (`psup:40511`). La proposition les laissait sans
  fiche : une recherche par nom hors du lieu est nécessaire pour toute ligne qui finit sans fiche.
- **Un mot commun venu du nom de l'école ne prouve rien** : ISIT (« communication » de « Institut de Management et de
  Communication Interculturels ») proposé sur cinq fiches qui nomment d'autres programmes ; corrigé en non départagé.

**Erratum de la CONCEPTION, section 2** : les 342 lignes retenues sont **338 actions Onisep** ; 4 actions sont listées
à deux lieux (ESRA Nice et EUR de Cannes x2, NEOMA et École Fauchon, SKEMA et ITEEM). Les comptes par action de la
CONCEPTION (« 342 actions ») comptent donc 4 lieux partenaires deux fois.

**Incident d'instrument, corrigé avant usage** : les clés des décisions (« AF|UAI ») avaient d'abord été tapées ; 24 clés
sur 93 portaient un UAI faux. Elles sont maintenant réécrites depuis la proposition par script (règle 13 iii) ; le script de
relecture refuse une clé absente de la proposition.

## 2. Tiers

| Verdict | Lignes | Exemples |
|---|---|---|
| `meme_ecole` | 48 | campus Brassart, ISG, Ferrandi ; EGC et sa chambre de commerce ; Strate Lyon ; EMLV (De Vinci Higher Education) ; INSEEC et ses « Centre d'études européen » |
| `autre_ecole` | 11 | EDC à Sports Management School (cas 5), ESRA à l'EUR de Cannes, École de design Nantes à Besign, NEOMA à l'École Fauchon, EDHEC à l'UTC, ISIT à l'EFREI, Polytechnique à HEC, ESCP à CentraleSupélec, GEM au lycée des Minimes |
| `non_etabli` | 7 | IDRAC et ESCI : certificateur « Association internationale pour la formation », lien non lisible dans les sources ouvertes : aucune phrase |

La population est de 66 lignes (48 « non », 9 « partenaire », **9 « inconnu »** que la CONCEPTION ne comptait pas).

## 3. Places 2026

**Extraction** : les coordonnées des lignes de texte (`pdftotext -bbox-layout`) et les filets du tableau lus dans un
rendu à 72 points par pouce. Le premier essai (écart vertical entre cellules) fusionnait des lignes serrées (page 9 :
ESCE, ESSEC, GEM) ; écarté. Contrôles de l'extraction :
- annexe 2, sommes par banque contre le comptage indépendant de `m6` (motifs sur le texte mis en page) : Littéraires 340
  et Ecricome prépa 1 970 **égaux** ; BCE 4 880 contre 4 820 et Ecricome littéraires 195 contre 75 : les deux écarts
  sont des oublis de `m6` (« BCE (campus Clermont) » 40 et « (campus Marrakech) » 20 ; deux lignes écrites « ECRICOM »,
  100 et 20). La liste des 19 valeurs BCE est identique, valeur pour valeur, à celle du texte mis en page ;
- aucune ligne de texte des tableaux hors d'une cellule, sauf 14 fragments d'en-tête ;
- deux pages comparées à l'œil sur l'image du PDF (9 et 43) : toutes les cellules justes.
Deux défauts trouvés par ces contrôles et corrigés : « 1000 » lu 100 (motif de nombre limité à trois chiffres), et le
libellé « Concours AST 4 » perdu devant 250.

**Lien au diplôme** : l'école d'abord, par une table de correspondance écrite à la main (135 noms d'école des places,
113 lieux du périmètre ; T-V3B-PLACES) ; un lieu partenaire n'y figure jamais (D5). Puis le programme : titre RNCP
inclus, ou programme grande école, au même niveau ; sinon le seul diplôme de l'école à ce niveau.

| Statut | Lignes de places |
|---|---|
| `lie` | 204 (180 diplômes ; 205 avant la section 6) |
| `hors_perimetre` | 45 (formations de cadres et de dirigeants, bachelors Kedge et IPAG sans code RNCP, Audencia SciencesCom échue, écoles hors lot ; 44 avant) |
| `non_departage` | 3 (ESC Amiens bac+5, HEC « diplôme en sciences du management », IFM « manager mode et luxe ») |

Relecture : chaque lien « seul du niveau » lu contre le titre RNCP (6 sur 42 refusés : deux programmes d'ESSCA, un de
GEM, un de MBS et le diplôme conjoint d'Audencia, autres programmes de la même école ; ESC Amiens bac+5 non
départagé) ; chaque ligne non départagée décidée ; les 158 liens nommés parcourus (un refusé : le « Bachelor Big Data »
d'Audencia et Centrale Nantes, que le titre « management international » attirait sur le Global BBA). Une ligne de places porte la portée du document : le programme et l'école, jamais un campus
(B521).

## 4. Relecture indépendante (dossier fermé)

`~/projets/_orientai-ref/v3b-relecture-tables-2026-11-18/` (hors dépôt, `tables/dossier_relecteur.py`, graine
20261119) : `INDEX.md` (consigne, format de réponse), 32 fichiers `R-*` (10 D1, 10 D2, 6 couples à plusieurs diplômes,
4 N1 ou N2, et deux témoins non signalés), 15 fichiers `P-*` avec l'image de leur page, 9 fichiers `T-*` (les lignes
« partenaire »). Sources seules ; aucun mot de verdict (vérifié par recherche). Mes verdicts sur ces lignes :
`~/projets/_orientai-ref/v3b-relecture-tables-2026-11-18-verdicts-claudette2/VERDICTS-claudette2.md`, à ne pas donner
au relecteur. Règle de Jarvis : une divergence passe en « non départagé » sauf preuve écrite.

## 5. Questions ouvertes (backlog B522 à B525)

- **B522** : vœux Parcoursup 2026 de Ferrandi et de l'Institut Lyfe absents de la base servie (8 lignes `hors_base`).
- **B523** : InserSup à la portée de l'école certificatrice (60 lignes : Excelia La Rochelle pour Tours, Orléans,
  Cachan ; IDRAC Lyon pour ses campus ; EDC pour Sports Management School) : l'afficher sur la fiche d'un campus de la
  même école (« pour l'école, tous campus ») ? D6 tranche déjà le cas d'une autre école (ne pas afficher) ; le cas du
  même réseau n'est pas tranché.
- **B524** : les comptes de la CONCEPTION par « action » portent sur 342 lignes, 338 actions (section 1).
- **B525** : `m6` sous-compte l'annexe 2 (BCE 60, Ecricome littéraires 120) ; MESURES-cadrage section 7 à corriger.

## 6. Relecture indépendante : résultats et corrections (18/11, comparaison de Jarvis)

Rapport du relecteur : `~/projets/_orientai-ref/v3b-relecture-tables-2026-11-18/REPONSES.md` (56 blocs, sources seules).

**Instrument** : les deux témoins non signalés (Orléans R-23, Tours R-31) sont refusés par le relecteur comme par moi.
Tiers : 9 sur 9 d'accord. Places : 15 lignes recopiées depuis les images, comparées par script cellule par cellule
(`tables/comparer_places_relecteur.py`) : **0 écart sur 61 nombres** ; le comparateur rend 2 cellules d'écart quand un
nombre de la table est changé (80 en 81, ligne 74), il sait donc voir un écart.

**Règle appliquée aux divergences** (Jarvis) : « non départagé » sauf preuve écrite citée. Elle a été appliquée à
toutes les sœurs dans les 198 lignes, pas seulement à l'échantillon. Deux familles :
- **fiche d'un autre UAI que le lieu** (5 lignes) : gardée si une source écrit le même site. EGC Lille (coordonnées
  Onisep et catalogue Parcoursup à 15 m), TBS (42 m), EGC Nîmes (le catalogue 2026 donne l'UAI du lieu, la base un
  autre) : gardées. EGC Villefontaine (2 009 m) et IDRAC Grenoble (407 m) : **non départagées** ;
- **« probable » avec un autre diplôme au même lieu et au même niveau** (9 lignes, dont emlyon R-30 et Excelia
  Orléans R-29) : la preuve écrite existe dans l'export Onisep lui-même, champ « AF page web » de l'action, dont
  l'adresse nomme le programme (`.../bachelor/global-bba` pour emlyon, `.../global-bba` pour SKEMA,
  `.../bachelor-business-bac3` pour Excelia commerce alors que la communication multimédia pointe vers
  `.../bachelor-communication-et-strategies-digitales`, `bachelor-tech-management` pour PSB, `bachelor-fashion-design`
  pour l'IFM, `/formations/design/` pour Rubika). 8 passent de « probable » à « nommé », preuve citée dans le motif ;
  PSB « management général et international » (nom partiel, aucune preuve écrite) passe en **non départagé**
  (arbitrage de Jarvis). La science des données d'emlyon (fiche 45550) est désormais prouvée de la même façon (`bsc-data-science`).

**Compte des changements dans les 198 lignes** : 11 statuts (3 vers non départagé, 8 de probable vers nommé), 3 listes
de fiches (les trois non départagées), 17 motifs, 0 ligne InserSup. Tables arrêtées à cet état (Jarvis, 18/11).

**Places** : un lien « seul diplôme de l'école à ce niveau » demande maintenant une preuve écrite : le certificateur
RNCP de l'école n'a qu'un diplôme visé ou à grade actif de ce niveau européen dans l'export (30 sur 36, dont toutes
les lignes EGC qui ne nomment que l'école : P-03 et P-04). Les 6 autres ont été décidées une à une : EM Normandie,
ISC et ICN liées par le « (Bac+4) » de la ligne et la sortie Onisep (ICN : la fiche Parcoursup 52270 écrit aussi
« manager international - IBBA ») ; Lyfe et ESD Troyes liées par le titre RNCP nommé à une flexion près ; Éklore
ligne 89 **retirée** (« diplôme management », un autre diplôme du certificateur, hors périmètre). P-11 (PPA) : le lien
tient par la règle du certificateur (un seul diplôme), pas par le libellé.

**Un diplôme peut avoir plusieurs lignes de places** (P-07, IÉSEG : voie ACCES page 12 et concours propre page 31) :
18 diplômes sur 180. La table garde une ligne par ligne du PDF, jamais fusionnée ; une fiche reçoit toutes les lignes
de son école (et de sa commune quand le document la précise : ESRA Bretagne, Paris, Côte d'Azur ; Sup de V Paris et
Saint-Germain), contrôle T-V3B-PLACES.

**Défaut de génération, chez moi (R-15 et R-28)** : les actions Onisep étaient indexées par leur identifiant seul ;
pour les 4 actions listées à deux lieux, le second lieu écrasait le premier. Effet mesuré : le fichier R-15 (clé Nice)
affichait le lieu de Cannes ; la table n'était pas touchée ; rejouée après correction, la proposition ne change que
pour la ligne ITEEM (qui voit maintenant la fiche 45549). Index par (action, UAI) dans `proposer_rattachements.py` et
`dossier_relecteur.py`.

**Points du relecteur sans changement de la table** :
- R-24 : la fiche 35795 (parcours Distribution, ECAL) porte le diplôme de NEOMA ; elle reste sur la ligne NEOMA et n'a
  jamais été donnée à l'École Fauchon (ligne `meme_action`, sans fiche) ; le motif de cette ligne est corrigé ;
- R-05 : dans l'open data 2025, l'UAI, l'établissement et la ville de la fiche 31742 disent Paris La Défense ; seul le
  libellé composé (`lib_comp_voe_ins`) dit Lille. Le rattachement passe par l'UAI. Pour C2 : n'extraire un nom de
  concours de ce champ que s'il commence par « Concours » ;
- R-02 : la ligne ITEEM est `meme_action` (la fiche 45549 est sur la ligne SKEMA) ; R-13, R-27 : InserSup « aucune »
  des deux côtés ; R-15, R-28 : la ligne de Cannes est `meme_action`, sans fiche ni emploi.

**Décision de Matteo sur B523 (15724, 18/11) : option A.** Quand InserSup ne publie qu'à l'UAI de l'école
certificatrice du même réseau (60 lignes), l'emploi s'affiche avec la mention « chiffres de l'école, tous campus
confondus » ; un diplôme délivré par une autre école reste sans emploi (D6). Contrôle : T-V3B-EMPLOI.
