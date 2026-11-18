# Retours 1 de Matteo sur la revue des 20 fiches (15742) : réponses et mesures (Claudette 2, 18/11/2026)

La revue n'est PAS retirée : Jarvis demande d'abord les réponses aux points 3 et 4.

## Point 3 : « admission directe en 2e année : 10 », que dit exactement le document ?

Texte du document du ministère (copie `places_concours_2026.pdf`, sha 0a542fe190aa), relu le 18/11 :
- titre, page 1 : « Nombre de places offertes au titre de la session de concours 2026, par les établissements
  d'enseignement supérieures techniques privées et consulaires » ;
- annexe 1, « Banques et concours communs » : la liste des banques et leurs adresses, puis une seule phrase : « Les
  candidats sont invités à se reporter aux communications des banques d'épreuves ou des écoles pour les modalités
  d'inscription et pour les dates de concours » ;
- en-tête de l'annexe 2 (page 2) : « CONCOURS CLASSES PRÉPARATOIRES AUX GRANDES ÉCOLES » | « CONCOURS ET ADMISSIONS
  SUR TITRES 1ÈRE ANNÉE » | « CONCOURS ET ADMISSIONS SUR TITRES 2ÈME ANNÉE », chacune avec « BANQUE » et « NB DE
  PLACES » ;
- en-tête des annexes 3 à 5 (pages 7, 40, 49) : « ADMISSIONS PRINCIPALES » (« Banque / Concours propre / Admission sur
  dossier », « Nb de places ») | « ADMISSIONS SUR TITRES (CONCOURS PROPRE) » (« Nb de places en 1ère année », « en 2ème
  année », « en 3ème année », « en 4ème année ») ;
- dans les cases, certaines écoles précisent elles-mêmes : « AST (candidats issus de BTS/DUT) » (Kedge), « Admission sur
  titre » (IPAG), « Admission Parallèle » (ESSCA, page 11), « Passerelle (Bac+2) », « Ecricome Tremplin
  Bac+2 ».

Ce que le document **permet d'écrire** : ce sont des **places offertes à la session 2026** par cette voie, c'est-à-dire
des entrées nouvelles par concours ou admission (titre du document), et la voie est une **admission sur titres**, en
**2e année**, par un **concours propre** à l'école (en-tête).

Ce qu'il **ne dit pas** :
- il ne définit pas « admission sur titres » ;
- il ne dit pas quel diplôme est demandé, sauf quand une école l'écrit dans sa case (« candidats issus de BTS/DUT ») ;
- il n'écrit nulle part « candidats venant d'une autre formation ».

« Pas 10 places en tout en 2e année » se déduit de « places offertes au titre de la session de concours » : les élèves
qui passent de 1re en 2e année ne sont pas comptés. Mais c'est une lecture du titre, pas une phrase du document.

Phrase proposée, à valider avant de l'écrire :
- « admission sur titres en 2e année (entrée en cours de cursus par un concours de l'école) : 10 places offertes à la
  session 2026 » ;
- et une fois par message, en explication : « admission sur titres : entrée en cours de cursus avec un diplôme déjà
  obtenu ; le document ne dit pas lequel, sauf quand l'école le précise ».

La seconde moitié de l'explication (« avec un diplôme déjà obtenu ») est le sens courant de « sur titres ». Le document
ne l'écrit pas : à ta décision.

## Point 4 : fiche 3 (ESMOD), comment Claire la retrouve ?

**Ce que couvrent aujourd'hui les noms de recherche** (`alias_recherche_ecole`, module `ecoles_v3b`) : l'intitulé
Onisep et le titre RNCP, rien d'autre.

| Fiche | Alias | Autres mots indexés (intitulé, établissement, commune) |
|---|---|---|
| 3, ESMOD (univ:e2db8799d00) | « directeur de création mode et industries créatives » (x2, casse) | « ESMOD international », Paris |
| 1, Besign (univ:e3bd9db5c24) | « designer » | « Besign - The Sustainable Design School », Cagnes-sur-Mer |
| 2, HEC (univ:ebb1200083c) | « Master of Science and Technology » ; « Diplôme de l'Ecole Polytechnique - Science et technologie (délivré à titre international) » | « École des Hautes Études Commerciales de Paris », Jouy-en-Josas |

Ni « stylisme », ni « styliste », ni « HEC », ni « X-HEC ».

**Test d'accès hors ligne** (`docs/catalogue/v3b/acces/acces_noms.py`, sortie `acces_noms.json`) :
- base de travail du 18/11 (couche 1, nœuds et alias écrits ; contrôles verts, témoin canonique vert ; copie supprimée
  après) ;
- outils de la version servie, réseau coupé (`unshare -rn`) ;
- 5 formulations d'élève par fiche, écrites avant le passage ; VERT si la fiche visée sort.

| Fiche | Formulation | Moteur servi | Avec les alias indexés (simulation de C3) |
|---|---|---|---|
| ESMOD | « ESMOD » | VERT | VERT |
| ESMOD | « directeur de création dans la mode » | VERT | VERT |
| ESMOD | « école de stylisme à Paris » | ROUGE | ROUGE |
| ESMOD | « formation de styliste à Paris » | ROUGE | ROUGE |
| ESMOD | « un master dans la mode » | VERT | VERT |
| Besign | « Besign » | VERT | VERT |
| Besign | « The Sustainable Design School » | VERT | VERT |
| Besign | « école de design à Cagnes-sur-Mer » | VERT | VERT |
| Besign | « devenir designer après le bac », Alpes-Maritimes | ROUGE | ROUGE |
| Besign | « formation de design écoresponsable » | ROUGE | ROUGE |
| HEC | « le MSc de HEC et Polytechnique » | ROUGE | ROUGE |
| HEC | « X-HEC » | ROUGE | ROUGE |
| HEC | « Master of Science and Technology » | VERT | VERT |
| HEC | « master science et technologie à HEC » | ROUGE | VERT |
| HEC | « master à HEC à Jouy-en-Josas » | ROUGE | ROUGE |

**7 sur 15 avec le moteur servi, 8 sur 15 avec les alias indexés.** Les causes, lues dans les sorties et le code :
- les mots d'élève qui ne sont pas dans le titre (stylisme, styliste, écoresponsable) ne sont nulle part ;
- « HEC » n'est écrit nulle part pour cette fiche : l'établissement s'appelle « École des Hautes Études Commerciales de
  Paris » ;
- la recherche par liste (`chercher_formations`) ne joint pas encore les fiches neuves de porte L1 (C3,
  `C3-fonctions-touchees.md`) : « designer après le bac » sort ROUGE pour cette raison.

**Proposition :**
1. Présentation (rendu C3, revue) : **le nom de l'école d'abord**, puis le diplôme et son niveau. Par exemple :
   « ESMOD, Paris : diplôme de directeur de création mode et industries créatives (bac+5), entrée après un bac+3 ».
2. Noms de recherche ajoutés à C2, tous tirés de sources déjà dans le lot, aucune liste tapée :
   - le **sigle de l'établissement** des structures Onisep (« HEC Paris » pour 0783054W ; 94 lignes sur 342 en ont un) ;
   - les **mots du domaine web Onisep** de la formation (« FOR indexation domaine web Onisep » : « textile,
     habillement » pour ESMOD, « arts appliqués, arts graphiques » pour Besign, « informatique » pour le MSc&T).

   Ils ne feront pas passer « stylisme » ni « X-HEC ». Ces mots n'existent dans aucune source du lot, et je ne les
   tape pas. C'est une limite à dire à Matteo.
3. C3 indexe `alias_recherche_ecole` (il ne lit aujourd'hui que `alias_recherche_site`) et joint les fiches de porte L1
   et L3 dans `chercher_formations`. Le test d'accès « après » (C5) reprend ces 15 cas.

## Point 1 : durée et porte d'entrée (fait)

- Nouveau champ `ecole_entree` sur chaque fiche de la couche 1 : « On y entre après le bac, pour 4 ans ; on en sort à
  bac+4. » (Onisep ; durée, porte et sortie présentes sur les 342 lignes).
- Contrôle T-V3B-ENTREE (présent et conforme à l'action), levier `entree_absente`.
- Dans le rendu, la ligne vient AVANT la valeur du diplôme ; absente, elle le dit. Contrôle de sortie
  `sorties_v3b.entree`, levier `entree_omise`.
- 379 fiches portent le champ sur la base de travail.

## Point 2 : « concours propre » (fait)

Explication une fois par message : « concours propre : concours organisé par l'école elle-même, et non par une banque
commune (le document range les voies en « Banque / Concours propre / Admission sur dossier ») ».

## Point 5 : ce que Claire sait des concours communs, et ce qui manque (mesure, pas de collecte)

**Concours communs** (`docs/catalogue/v3b/mesures/concours_connus.py`, sortie `concours_connus.json`) : recherche
lexicale du corpus de `chercher_connaissance` (`data/procedures`, 337 sections ; mode sans vecteur, le mode mixte
coûterait un appel d'embedding), deux formulations par concours, plus les occurrences du nom.

| Concours | Sections du corpus qui le nomment | « c'est quoi le concours X » | Fiches de la base dont le nom le contient |
|---|---|---|---|
| Sésame | 0 | rien trouvé | 0 |
| ACCÈS | 0 (les 41 « accès » trouvés sont le nom commun) | 4 sections, aucune sur le concours | 0 |
| BCE | 0 | rien trouvé | 0 |
| Ecricome | 0 | rien trouvé | 0 |
| Passerelle | 0 | 1 section, sans rapport | 1 |
| Tremplin | 0 | rien trouvé | 3 |
| EGC | 0 | rien trouvé | 23 (noms d'écoles EGC) |

**Claire ne sait rien de ces concours aujourd'hui.** Elle ne connaît que leur nom, cité dans les places de la couche 1.

**Ce qui manque, sur les 342 lignes** (module en mémoire sur les tables gelées) :
- 324 lignes ont une fiche ; 18 n'en ont pas (hors base, même action, non départagé) ;
- emploi absent sur 165 lignes, places absentes sur 33, prix absent sur 2 ;
- épreuves et dates : absentes partout.

| Famille | Manque | Pourquoi | Source qui pourrait le donner | Licence |
|---|---|---|---|---|
| Emploi (devenir) | 165 lignes | 129 sans ligne InserSup relue (aucune, ou non établi) ; 28 non publiées (moins de 20 diplômés) ; 8 diplômes d'une autre école (D6) | InserSup (déjà pris) ; enquête d'insertion de la Conférence des grandes écoles | InserSup : « Licence ouverte » (déclarée dans `ecoles_v3b.SOURCES`). CGE : non établie, à vérifier |
| Places | 33 lignes | école ou programme absents du document du ministère | document du ministère (déjà pris) ; capacités des vœux Parcoursup pour les fiches Parcoursup (déjà dans la base, « places pour ce vœu ») | document : etalab-2.0 (mentions légales lues le 18/11) ; capacités Parcoursup : licence de la source de la base servie, non relue ici |
| Épreuves | 342 lignes | aucune source dans le lot | communications des banques (Sésame, BCE, Ecricome, Passerelle, ACCÈS, EGC), que l'annexe 1 désigne ; BO spécial du 16/01/2025, annexes « épreuves » (non pris : 403 à la mesure du cadrage) | banques : non établie, mentions légales à lire ; BO : non établie, à vérifier |
| Dates | 342 lignes | idem | communications des banques et des écoles (annexe 1) | non établie |
| Concours communs (ce qu'ils sont) | 7 sur 7 | rien dans le corpus | pages des banques ; annexe 1 (noms et adresses seulement) | non établie |
