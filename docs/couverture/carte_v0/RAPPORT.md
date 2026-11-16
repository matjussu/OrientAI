# Carte de couverture : ce que Claire sait, ce qui existe, et le plan

Pour Matteo. Ordre 2026-11-16-1135, Claudette 2, 16/11/2026. Mesures faites sur la base qui sert les élèves aujourd'hui,
sans toucher à la prod ni rien payer. Chaque chiffre renvoie à un script de `docs/couverture/carte_v0/mesures/`.
Quand un chiffre est une estimation, c'est écrit.
Version lisible et commentable (page de revue) : https://claude.ai/artifact/C5A9qS1XKJoCHrkBsDprSq

## 1. En une page

- **Pour un lycéen, Claire est presque complète.** Elle connaît 33 677 formations : toutes celles de Parcoursup et de
  MonMaster de la session 2025, avec places, taux d'accès et coût.
- **Pour un étudiant du supérieur, il y a trois trous.**
  1. **Le milieu des études n'existe pas.** Aucune entrée en L2, en L3 ni en licence pro, et 31 entrées en M2 (celles
     de Dauphine). Les données publiques en recensent pourtant de l'ordre de 2 000 en L2, 1 900 en L3, 3 500 en M2 et
     1 200 licences pro dans les universités publiques.
  2. **Les écoles hors Parcoursup manquent.** Aucune des 2 821 formations d'écoles privées à titre reconnu (RNCP), des
     183 diplômes visés ou à grade, des mastères spécialisés. Pour les écoles d'ingénieurs et de commerce, Claire ne
     connaît que l'entrée après le bac : ni l'entrée après prépa, ni les admissions parallèles. Après prépa, elle sait
     où entrent les élèves de MP, MPI et PSI seulement.
  3. **Les métiers sont attachés au diplôme, pas à la formation.** 71 % des fiches ont un métier, mais par leur diplôme
     national (« une licence de maths mène à... »). Aucun métier n'a de salaire ni de perspective d'avenir.
- **Sur l'après-formation**, 45 % des fiches ont un chiffre d'insertion ou de poursuite d'études. Mais Claire ne sait
  vers quelle formation on poursuit que pour 1 194 fiches (4 %).
- **Banc de 30 questions d'étudiants, joué sans modèle** : la donnée est là pour 8 questions, en partie pour 7, absente
  pour 15.
- **Le calendrier impose une reconstruction.** Le catalogue 2027 ouvre le jeudi 17/12 et les inscriptions le lundi
  18/01. D'une année à l'autre, 11 % des formations de Parcoursup sortent du catalogue et 3 100 entrent.
- **Proposition pour le 18/01** (section 7) : le catalogue 2027, le sens « je veux devenir X » avec les salaires de
  début, et l'existence des L2, L3, licences pro et M2 avec les poursuites nationales. Les écoles privées, les
  admissions parallèles et les capacités par université viendraient après le lancement.
- **Quatre décisions** (section 8), dont une juridique : la licence des données Onisep.

## 2. Ce que Claire sait aujourd'hui

`mesures/mesure_base.py`, base `2e86c1b31161` (celle de la prod, relue sur `/health`).

| Famille | Formations | Insertion chiffrée | Salaire | Sait vers quoi on poursuit | Métier (par le diplôme) |
|---|---|---|---|---|---|
| BTS | 14 900 | 4 359 | 0 | 0 | 12 935 |
| Master (M1) | 8 167 | 6 957 | 6 506 | 500 | 5 966 |
| Licence (L1) | 3 050 | 2 672 | 1 565 | 659 | 2 319 |
| Santé (PASS, LAS, IFSI...) | 1 329 | 0 | 0 | 0 | 529 |
| CPGE | 1 007 | 0 | 0 | 0 | 0 |
| BUT | 961 | 961 | 338 | 0 | 912 |
| Écoles d'ingénieurs post-bac | 585 | 140 | 140 | 0 | 0 |
| Écoles de commerce post-bac | 261 | 0 | 0 | 0 | 0 |
| Autres (travail social, art, sport, titres pro, DCG, DEUST, IEP, CS...) | 3 287 | 0 | 0 | 1 | 1 261 |
| Dauphine (site de l'université) | 130 | 0 | 0 | 34 | 34 |
| **Total** | **33 677** | **15 089** | **8 549** | **1 194** | **23 956** |

Les chaînes de procédure (prépas, santé, droit, IEP, écoles d'art, travail social) vivent hors de la base, dans des
fichiers que Claire lit aussi (`src/v2/*_chaine.json`). Elles répondent aux questions de parcours de ces filières.

## 3. Ce qui existe et que Claire ne sait pas

Référence : l'Onisep recense 28 499 formations du supérieur, chacune dans un lieu précis (version du 20/10/2026,
`mesures/compare_onisep.py`). Une formation Onisep compte comme « connue » si Claire a une formation du même type
dans le même établissement (pour les licences et masters, la même mention dans le même département).

- **Formations reconnues par l'État** (diplôme national, d'État, visé, à grade, CTI, RNCP) : 25 682, dont **18 362
  connues (71 %)**.
- **Ce qui est bien couvert** : BTS 94 %, BUT 95 %, CPGE 97 %, écoles de commerce post-bac 84 %. Ces trois premiers
  chiffres servent aussi de **contrôle de la méthode** : on sait que la base les a en entier, et la méthode les retrouve.
- **Licences et masters** : 79 % et 78 % par la méthode. Sur 20 « manques » relus à la main, 14 étaient des différences
  de nom et 3 de vrais manques (`relecture/echantillon_licence_master.md`). La couverture réelle est donc plutôt
  **autour de 90 %** (estimation sur 20 cas). Les vrais manques : la nouvelle licence professorat des écoles (2026) et
  les licences qui n'ouvrent qu'en L3.
- **Ce qui manque entièrement** :

| Famille Onisep | Formations | Connues |
|---|---|---|
| Écoles privées, titre RNCP | 2 821 | 0 |
| Licences professionnelles | 810 | 0 |
| Préparations aux concours (agrégation, fonction publique) | 592 | 0 |
| Mastères spécialisés et MSc (labels CGE, pas des diplômes d'État) | 415 | 0 |
| Diplômes d'université | 237 | 0 |
| Écoles spécialisées : visa, grade de licence, grade de master | 76 + 75 + 32 | 0 |
| Écoles d'architecture | 111 | 3 fiches en base sur 43 au catalogue Parcoursup |

- **Le milieu des études**, d'après les inscriptions publiques de 2024-25 (`mesures/mesure_sise.py`) : 2 059 formations
  en L2, 1 909 en L3, 3 527 en M2, 1 193 licences pro. Claire n'en a aucune, hors 31 M2 de Dauphine.

## 4. Par public

`mesures/mesure_publics.py`.

| Public | Ce qui marche | Ce qui manque |
|---|---|---|
| Lycéen | 25 380 formations Parcoursup, places, taux d'accès (14 220), coût (22 532) | session 2025 seulement ; la 2026 n'est pas publiée |
| Licence (L1 à L3) | entrées en L1 (3 050), insertion, masters compatibles après chaque mention de licence | L2, L3, licences pro ; réussite par formation ; passerelles BTS ou BUT vers L3 |
| Master (M1, M2) | M1 (8 167), sélectivité, origine des admis, insertion et salaire (6 506) | entrées en M2 ; parcours nommé pour une partie des masters |
| Prépa vers grandes écoles | banques de concours, règles, intégrations par école en MP, MPI, PSI | PC, PT, TSI, BCPST, ECG, littéraires ; les écoles elles-mêmes, côté entrée après prépa |
| Admissions parallèles | rien, hors passerelles de santé | tout : aucune donnée publique ouverte n'existe (relevé des sources) |
| Écoles reconnues | écoles post-bac de Parcoursup | écoles hors Parcoursup ; visa, grade et titre ne sont pas affichés |
| Alternance | 11 521 formations en apprentissage, 1 158 masters ouverts en alternance | rythme ; insertion de l'apprentissage pour 1 522 seulement |

## 5. Métiers

`mesures/mesure_metiers.py`, `relecture/metiers_sans_formation_en_base.md`.

- Claire connaît **707 métiers** ; l'Onisep en décrit 1 124 dans le fichier lu (1 138 dans sa version du 06/11).
- **« Je veux devenir X »** : pour 782 métiers sur 1 124, la formation que l'Onisep donne comme minimale existe déjà
  dans la base. C'est le sens le plus rentable : les données sont là, il faut les relier.
  - 55 métiers mènent à une formation du supérieur que Claire n'a pas : 15 passent par un concours de la fonction
    publique (policier, juge), les autres par des écoles privées, des licences pro, des diplômes d'État (ostéopathe).
- **« Après ces études, quels métiers »** : aujourd'hui par le diplôme national ; l'Onisep relie 2 349 formations à
  leurs métiers (6 756 liens), le RNCP relie les titres aux codes métier de France Travail.
- **Salaire d'un métier** : aucun dans la base ; 889 fiches Onisep ont un texte « salaire du débutant », à extraire et à
  relire. Les salaires par diplôme (InserSup) sont déjà là pour 8 549 formations.
- **Avenir d'un métier** : la projection « Métiers en 2030 » de la DARES est en local depuis le printemps, jamais
  branchée ; elle date de 2022, et sa licence est à revérifier.

## 6. Banc de 30 questions, joué sans modèle

Questions écrites et figées avant d'être jouées (`banc_a_sec/questions.json`, commit `dc15f261`). « Oui » veut dire que
la donnée est dans la base ou les fichiers de Claire ; cela ne garantit pas que Claire la trouve en conversation, ce
qui se teste à part (test d'accès, gratuit, au moment d'un lot). Preuve de chaque verdict : `banc_a_sec/resultats.json`.

| | Question | À sec |
|---|---|---|
| Q01 | L1 psycho, réorientation en L2 d'éco | non |
| Q02 | Après une licence d'informatique, quels masters | oui |
| Q03 | Licences pro en alternance, logistique, Lille | non |
| Q04 | BTS SIO vers L3 informatique | non |
| Q05 | Taux de réussite en licence de droit à Assas | non |
| Q06 | Licence de lettres : métiers et salaire | partiel |
| Q07 | Masters de finance à Paris, sélectivité | oui |
| Q08 | Entrer en M2 d'un autre master | non |
| Q09 | Salaire après un master MIAGE | oui |
| Q10 | Master en alternance en data à Lyon | partiel |
| Q11 | En PC à Lyon, quelles écoles | non |
| Q12 | En ECG, écoles de la BCE et places | non |
| Q13 | En MPSI, quels concours | oui |
| Q14 | Rater les concours en MP, aller en L3 | oui |
| Q15 | BUT GEA vers école de commerce (admission parallèle) | non |
| Q16 | BTS vers école d'ingénieurs sur titre | non |
| Q17 | Epitech est-elle reconnue | non |
| Q18 | Bachelor ESSEC : grade et coût | partiel |
| Q19 | Écoles d'architecture et accès | partiel |
| Q20 | Mastère spécialisé contre master | non |
| Q21 | BTS MCO en alternance à Nantes, emploi | partiel |
| Q22 | Rythme d'alternance en BUT info à Bordeaux | non |
| Q23 | Devenir ingénieur du son | oui |
| Q24 | Devenir avocat | oui |
| Q25 | Devenir data scientist | oui |
| Q26 | Devenir ostéopathe | non |
| Q27 | Devenir expert-comptable | partiel |
| Q28 | BUT informatique : métiers et salaire | partiel |
| Q29 | Développeur : recrute-t-on encore en 2030 | non |
| Q30 | Salaire d'un infirmier débutant | non |

## 7. Plan des vagues et proposition pour le 18/01

Détail, sources, licences et risques : `PLAN-vagues.md`. Les durées sont des **estimations**, appuyées sur des lots
passés (la couverture totale du 27 au 29/10, le lot Dauphine du 22 au 30/10).

| Vague | Ce que l'élève y gagne | Volume | Durée estimée | Tient au 18/01 |
|---|---|---|---|---|
| 1. Catalogue 2027 | les formations de l'année où il candidate | ~25 800, dont ~3 100 neuves | répétition maintenant (2-3 j), puis 2-3 j après le 17/12 ; ~15 USD de recette | **oui**, si la répétition est faite avant le 17/12 |
| Métiers | « je veux devenir X », salaires de début, métiers manquants, avenir | 1 124 métiers, 889 salaires en texte | 3-4 j, plus 2-3 j (salaires), plus 2-3 j (avenir) | **oui** pour les deux premiers ; l'avenir sous condition |
| 2. Milieu des études | L2, L3, licences pro, M2 ; « après cette formation, laquelle » | ~8 700 formations publiques | 6-9 j sans les capacités ; des semaines avec | **en partie** : existence et poursuites oui, capacités non |
| 3. Écoles et admissions parallèles | écoles privées reconnues, entrées après prépa ou bac+2/3 | ~3 100 formations d'écoles | 5-8 j (écoles) ; 2-3 j (prépas autres filières) ; semaines (admissions parallèles) | **non**, sauf les prépas des autres filières |

Proposition : vague 1 entière, métiers (sens « devenir X » et salaires), vague 2 sans les capacités, et les prépas des
autres filières. Charge estimée : 15 à 22 jours d'agent et environ 45 USD de recettes. Hors de portée pour une seule
Claudette avant le 18/01, tenable à deux sur le papier.

## 8. Décisions demandées

1. **Licence des données Onisep (ODbL)**. L'Onisep publie sous une licence qui impose de partager à l'identique une base
   dérivée utilisée publiquement. Claire s'en sert déjà (métiers), et les vagues 2, 3 et métiers s'en serviraient
   davantage. La portée exacte pour nous est notée « non vérifiée, avis juridique » depuis le 03/10 (plan du rangement par domaine).
2. **Ordre des vagues** pour le 18/01 (proposition en section 7).
3. **Écoles privées** : relever des faits sur leurs sites « selon l'école » sans licence explicite, ou attendre des
   accords écrits.
4. **Conférence des grandes écoles** : demander l'autorisation de reprendre ses labels, ou s'en passer.

## 9. Ce qui rend ces chiffres fiables, et leurs limites

- Base mesurée = base servie : même empreinte de fichier que `/health` (`2e86c1b31161`).
- Le rapprochement avec l'Onisep a été contrôlé sur des familles connues (BTS, BUT, CPGE à 94-97 %), et ses manques
  relus sur un échantillon de 20 : il **surestime** la couverture au niveau de l'établissement, et **sous-estime** celle
  des licences et masters à cause des noms.
- Trois requêtes du banc à sec ont été rattrapées : un filtre « architecture » ramenait des BTS de métallerie, un filtre
  « data » ne voyait pas des masters d'informatique sans parcours nommé, et un indicateur d'insertion avait un autre
  nom. Les preuves corrigées sont dans `resultats.json`.
- Les disparitions du catalogue sont de vraies sorties, pas des changements de numéro (64 sur 2 696, contrôle à 89 %).
- Sources, licences et dates : `SOURCES.md`. Règle de collecte des sites, tirée de l'incident de Dauphine :
  `REGLE-collecte-sites.md`. Backlog du moteur : B420 à B437 dans `docs/couverture/BACKLOG.md`.
