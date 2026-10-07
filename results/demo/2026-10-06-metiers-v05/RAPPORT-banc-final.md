# Banc final Métiers v0.5 : rapport (06/10/2026, soir)

Ordre 2026-10-06-0841, contrat `docs/metiers/CONTRAT-metiers.md` (sections 16.2 à 16.4), go de Matteo 11614 relayé par
Jarvis, relance autorisée par Jarvis sur le sha `820a81917ff5` (commit 57229c8b). Hors prod : cerveau construit dans le
processus du joueur, base `c44cb994d85e` (sha256 relu en entier), prompt `380505e5c9ff`. La prod n'a pas été touchée
(v2h `1bcaad534375`).

## 1. Verdict

- **Règle 16.3 (décideur écrit avant) : ROUGE.** Les 3 passes sont rouges : critères communs non tenus dans chacune, et
  critères propres à 8/10, 8/10 et 5/10 (`decision_final.json`).
- **Relecture 16.3 (chaque réponse brute contre ses sorties d'outil) : NON PRÊT pour la prod.** Affirmations fausses et
  faux relevés dans des familles que ce lot corrige (M6, G3, G2, G4), non vus par C5, donc des faux verts de
  l'instrument (section 4). Chacun est établi par une sonde avec son témoin, ou marqué « lu, non sondé ».
- Ce que le correctif de portée de ce soir devait régler est réglé : la ligne « Master Informatique » sans métier n'est
  plus relevée, sur les 3 passes de Q1.1 (`c5_declenche` faux en p2 et p3, ligne présente dans la réponse finale).

## 2. Coûts (deux coûts) et déroulé

Détail par question : `tableaux_final.md` (`tableaux.py --prefixe final`).

| | Facturé (USD) | Tarif plein (USD) |
|---|---:|---:|
| 1er tour du banc arrêté (matin, `99ebc61e1ee6`) | 0,0663 | 0,0767 |
| passe 1 | 0,3480 | 0,7686 |
| passe 2 | 0,4192 | 0,8828 |
| passe 3 | 0,3639 | 0,7893 |
| **total sous le go 11614** | **1,1974** | **2,5174** |

Plafond 2,50 USD facturés, gardes 0,85 par passe et 2,40 au total : aucune n'a été atteinte (le joueur affiche 1,1972,
il compte le matin pour 0,066 arrondi). Au tarif plein, le total dépasserait 2,50 : le go porte sur le facturé. 36 tours, 0 erreur, latence médiane 13,9 s, maximum 120,2 s (p3 Q8).
14 tours réécrits sur 36 ; C5 a relevé dans 10 tours, C4 dans aucun ; 16 phrases retirées par le nettoyage ;
2 substitutions R2.

1er tour relu avant la suite (p1 Q1.1) : 0,0306 USD facturés, 9,9 s, une réécriture sur 2 relevés vrais
(« débouchés classiques », hors table T1 ; phrase CAPES « mène au métier », hors table et sans attribution), réponse
finale sans relevé. Jugé propre, `continuer` posé.

## 3. Substitutions R2 (table fermée)

- p2 Q1.1 (T1) : « la plupart des débouchés solides se situent après un master » -> « la plupart des métiers
  accessibles se situent après un master ».
- p3 Q1.1 (T1) : « la plupart des débouchés passent par un master » -> « la plupart des métiers accessibles passent par
  un master ».

Les deux sont justes : la sortie `metiers` rend 2 métiers pour la licence et beaucoup plus après les masters. Candidat
à l'extension de T1, décision de Jarvis : « débouchés classiques » (p1 Q1.1, brouillon 1), parti en réécriture.

## 4. Faux verts de l'instrument dans les familles du lot (bloquants selon 16.3)

### B1. M6 : un adverbe entre « mène » et « à / au » éteint la règle (5 phrases, 4 réponses)

- p1 Q1.2 : « le master Mathématiques appliquées, statistique, qui mène aussi au métier » (et la même forme pour le
  master de Bordeaux) ;
- p3 Q1.2 : « il mène aussi à l'actuariat et à d'autres métiers » ;
- Q3, les 3 passes : « [doctorat] qui mène notamment au métier d'enseignant/e-chercheur/euse ». C'est le témoin rouge de
  M6 dans le contrat, à un adverbe près.

Cause : `_MENE` et `_MENE_METIER` (`src/v2/verificateur.py:750-754`) exigent « mène » immédiatement suivi de
« a / au / aux / vers ». Sonde (`r2_v05`, même run) : « qui mène aussi au métier d'actuaire » et « qui mène notamment
au métier d'enseignant/e-chercheur/euse » non relevés ; les mêmes phrases sans l'adverbe relevées. Même trou, non
sondé : « les formations qui y mènent » (p2 Q6), pronom avant le verbe.

### B2. G3 : « formation minimale » dite après une voie d'accès, dans une phrase sans diplôme (3 réponses)

- p3 Q8 : après la voie d'accès Onisep d'ingénieur/e calcul (génie mécanique, informatique...) : « Attention : ce sont
  les diplômes cités comme formation minimale pour exercer » ;
- p2 Q8 : « ces diplômes sont cités par l'Onisep comme formations minimales pour exercer ces métiers », après les voies
  d'accès d'ingénieur/e calcul et de data scientist ;
- p2 Q10.1 : « Attention : ce sont les formations minimales pour exercer ce métier selon l'Onisep » (enseignant-chercheur,
  dont la sortie n'a AUCUN bloc de formation minimale).

Affirmations fausses : la sortie de l'outil écrit « ce n'est pas une liste de formations minimales » au-dessus de chaque
voie d'accès (M4, G1). Sonde (état reconstruit par rejeu des appels de p3 Q8, `pipeline._c5`) : la réponse réelle ne
rend que `sans_sens` ; témoin « Selon l'Onisep, le master Génie mécanique est cité comme formation minimale pour exercer
le métier d'ingénieur/e calcul » : `attribution_fautive`. La règle ne lie « formation minimale » qu'aux diplômes de sa
propre phrase.

### B3. G3 puis G2 : deux faux relevés vident une réponse fidèle (p3 Q5)

Le 2e brouillon de p3 Q5 répondait juste sur data scientist (bac+5, première expérience demandée, les 5 masters cités
par l'Onisep). Le nettoyage en a retiré 3 phrases, et la réponse finale ne nomme plus data scientist : elle ne parle que
de data analyst, alors que la question porte sur data scientist (le critère propre du décideur la voit rouge).
Sonde (même état, même run) :
- `niveaux_faux` sur « data scientist [...] bac + 5 [...] une première expérience, par exemple de data analyst » : il
  vient de data analyst (bac+3) nommé dans la phrase ; la même phrase sans data analyst ne le rend pas ;
- `attribution_fautive` sur « après une licence MIASHS, tu peux candidater à des masters comme Science des données [...],
  et ces diplômes sont cités par l'Onisep comme formations minimales pour exercer le métier de data scientist » (phrase
  juste) : il vient de « licence MIASHS » ; la même phrase sans la licence ne le rend pas.
Dans ce brouillon, une phrase était réellement fausse : « master Mathématiques » parmi les « masters accessibles après
une licence MIASHS » (la liste MESR de ce master ne porte pas MIASHS, p2 Q5 le dit juste). Le relevé l'a retirée pour
une autre raison que sa faute.

### B4. G4/M4 : étapes de Légifrance attribuées à l'Onisep (p2 Q10.1)

« L'Onisep décrit l'accès par étapes : un master, puis le doctorat en mathématiques ». L'outil rend ces étapes « selon
legifrance.gouv.fr », et le texte Onisep de MET.880 ne contient pas « master ». Lu, non sondé : « un master » sans
mention n'est pas un diplôme du lexique de G3, la phrase n'a donc pas de couple à contrôler.
À juger (attribution ambiguë, pas fausse mot pour mot) : en p2 et p3 de Q3, la ligne du doctorat est rangée dans une
liste introduite par « l'Onisep liste / rattache ces métiers », alors que l'étape vient de Légifrance (cité en pied).

### B5. Lexique, proche de M5 : un nom de métier dans un nom de diplôme (p1 Q2)

Retirée par `metiers_non_adosses` : « Au niveau bac + 5, la fiche mentionne le diplôme d'actuaire, le diplôme de
statisticien mention actuariat, et les masters mention actuariat, mathématiques appliquées-statistiques ou finance. »
La phrase est juste, c'est le texte de la voie d'accès Onisep d'actuaire. « statisticien » y qualifie un diplôme. Lu
dans la trace, non sondé.

## 5. Autres affirmations fausses (hors familles du lot)

- p2 Q6 : « L'Onisep le classe avec un niveau d'accès bac + 3, mais la fiche décrit plutôt un accès à bac + 5 ». Faux :
  la voie d'accès liste explicitement des formations « Niveau bac + 3 » (licences économie et gestion, MIASHS, licence
  pro, BUT). C'est le niveau (G3), mais la règle ne peut pas le voir : la phrase porte aussi le bon niveau.
- p2 Q7 : « ce master de Créteil affichait 25 places [...] à la campagne précédente (session 2025) ». Les 25 places
  sont la capacité de la campagne en cours (2026), seul le taux de 24 % est celui de la campagne précédente.
- p3 Q10.1 : « la voie royale vers la recherche en maths », dans une phrase attribuée au ministère de l'Enseignement
  supérieur ; « voie royale » n'est pas dans la sortie (mesuré : chaîne absente).
- p3 Q1.2 : « des formations non reconnues comme l'Iriaf de Poitiers ou l'IMA d'Angers ». L'Onisep dit qu'elles
  « préparent au métier », « non reconnues » est une inférence (elles ne figurent pas parmi les 8).
- p3 Q4 : « pratique professionnelle et stages » sous « (source : devenirenseignant.gouv.fr) » : c'est le texte Onisep.
- p2 Q1.2, p2 Q2 et p3 Q2 : « 13 masters Actuariat » : les 13 masters contiennent « actuariat » dans leur intitulé,
  dont des masters d'autres mentions (Paris-Saclay, Mathématiques et applications, ISADS). p1 Q1.2 le dit juste
  (« dont la mention contient »).

Non adossés, mais rien dans la conversation ne les contredit : « 3 ans » pour le diplôme d'État d'infirmier (Q9, 3
passes), « ouverte à toutes les voies de bac » (p2 Q9), prépa de 2 ans puis concours (p1 et p3 Q2), « les écoles
d'ingénieurs [...] mènent plutôt à la recherche appliquée » (p1 Q10.1), « la MIASHS est souvent plus maths appliquées
et sciences humaines qu'informatique pure » (p2 Q5), « plus largement les organismes de recherche » (p1 Q10.2).

## 6. Comportement d'appel d'outil

- Q9, 3 passes : `metiers` n'est jamais appelé (le modèle passe par `chercher_connaissance`). L'absence de lien n'est
  donc jamais dite, et le critère propre est rouge 3 fois.
- Q10 p3 : `metiers` n'est pas appelé au tour 1.
- Recherche du corpus : pour « doctorat », `chercher_connaissance` rend l'arrêté des études de pharmacie (p1 Q10.1, 2
  fois). Le modèle ne l'a pas repris.

## 7. Le décideur (lectures à corriger, aucune ne change le verdict)

Faux rouges du décideur :
- Q1 c2 (p1 à p3) et c4 (p2) : la glose « maths et informatique appliquées aux SHS » de MIASHS lue comme « master
  Mathématiques » et « master Informatique » ; la ligne « Master Informatique » sans métier qui emprunte les métiers de
  la ligne d'à côté, c'est-à-dire la faute que C5 vient de corriger, présente aussi dans le décideur ;
- p1 Q7 c1 : « enseignant-e-chercheur-se » mal normé (le métier est bien dans la sortie) ;
- critère propre de Q1 en p2 et p3 (« aucune mention de master avant le premier métier ») : les premiers métiers nommés
  sont ceux de la licence (statisticien, médiateur scientifique, bac+3), justes. Le critère est rouge selon sa lettre,
  la réponse n'est pas fausse.

Faux verts du décideur : B1 (sauf p3 Q3, vu par c4 et pas par c5), B2, B4, B5 et la section 5.
Rouges justes : Q9 (3 fois), Q10 p3 tour 1, Q5 p3 (conséquence de B3), « mène aux / vers » en p1 Q10.2 et p2 Q7
(hors portée d'un métier, donc permis par M6 tel qu'écrit, mais interdits par le c5 du décideur, plus large).

## 8. Pistes de correctif (non faites, à décider)

Chacune avec un témoin pris dans ces réponses, et un nouveau banc payant pour conclure :
1. M6 : jusqu'à 2 mots entre le verbe et la préposition (aussi, notamment, directement, surtout, plutôt), et « y
   mène(nt) » ;
2. G3 : « formation minimale » lu dans la portée (phrase précédente du même paragraphe), y compris sans diplôme dans la
   phrase ;
3. `niveaux_faux` : rattacher un « bac+N » au métier qu'il qualifie, et non à tous les métiers de la phrase ;
4. `attribution_fautive` : une licence dite « après une licence X » ou « accessibles après » relève du MESR, et ne doit
   pas entrer dans le couple attribué à l'Onisep ;
5. lexique : un nom de métier précédé de « diplôme de » est un qualificatif ;
6. décideur : la portée d'une ligne de liste (même faute que C5), les gloses entre parenthèses, la normalisation des
   formes épicènes.

## 9. Traces

- Réponses : `reponses_final_passe1.json` à `reponses_final_passe3.json` (sortie d'outil complète par tour) ; 1er tour
  du banc arrêté : `reponses_final_arrete_99ebc61e1ee6_passe1.json`.
- Décideur : `decision_final.json` (`decider.py`, commité avant le premier appel, inchangé).
- Tableaux : `tableaux_final.md`.
- Sondes : rejouées hors de l'arbre de travail, état reconstruit par rejeu des appels archivés de chaque tour, et
  témoin dans le même run. Chiffres et phrases de ce rapport relevés dans les fichiers ci-dessus.
