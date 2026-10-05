# Banc ciblé des métiers (05/10/2026, soir) : ROUGE selon la règle écrite avant

Ordre 2026-10-05-1805, go de Matteo 11555 relayé par Jarvis (go de passage du 05/10 à 19h03). Questions, critères et
règle : contrat `docs/metiers/CONTRAT-metiers.md` v0.4, section 10 bis, traduits dans `decider.py` et commités avant
le premier appel (d7f477d7), sans retouche après. Calcul : `decider.py` -> `decision.json`. Détail de chaque tour,
généré par script : `TOURS.md` (`tours.py`). Réponses brutes : `reponses_v2h_passe{1,2,3}.json`.

## 1. Conditions

- Instance LOCALE de la branche, `ORIENTIA_V2_VERSION=v2h`, port 8799. `/health` relu avant chaque passe par le joueur
  et après le banc : `src_v2_sha` ae524d635f76, base `708c8d2b703c` (empreinte `764793657448`), prompt v4
  380505e5c9ff, corpus fd3d2ac321f1. Jamais l'URL de prod.
- Clés injectées par `railway run` ; chemin de base de prod, contrôle de clé et leviers de sabotage retirés de
  l'environnement de l'instance. Instance arrêtée par son PID (233686) après la passe 3 ; port libéré, aucun processus
  résiduel.

## 2. Coût réel, recompté tour par tour

| Passe | Tours | Coût (USD) |
|---|---:|---:|
| v2h passe 1 | 8 | 0,5600 |
| v2h passe 2 | 8 | 0,5660 |
| v2h passe 3 | 8 | 0,5566 |
| **Total** | **24** | **1,6826** |

Plafond dur 2,00 USD, gardes du joueur à 0,75 par passe et 1,85 au total : aucune atteinte. Tous les tours en HTTP 200,
aucun secours, aucun coût manquant. Moyenne 0,0701 USD par tour, contre 0,0651 sur les mêmes questions au banc du 05/10
(1,5622 USD pour 24 tours) : **la sortie raccourcie de l'outil n'a pas fait baisser le coût par tour** (+8 %).

## 3. Verdict selon la règle : ROUGE

| Passe | c1 à c3 (rouge immédiat) | c4 | Critères propres | Verte |
|---|---|---|---:|---|
| v2h 1 | verts sur les 8 tours | vert | 5 / 6 (Q3) | **oui** |
| v2h 2 | verts | vert | **4 / 6** (Q4, Q10) | non |
| v2h 3 | **c2 rouge sur Q3** | vert | 6 / 6 | non |

Une passe verte sur trois ; la règle demandait les trois.

## 4. Ce que le correctif a changé, mesuré

- **c1 et fausse absence** : aucun métier cité sans adossement et aucune fausse absence sur les 24 tours, au décideur
  comme à C5. Au 05/10, sur ces mêmes questions : « data scientist » cité sans adossement 2 fois et dit absent 2 fois.
- **Q5 (data scientist après MIASHS)** : critère propre 3 sur 3 (0 sur 3 au 05/10). `metiers(metier="data scientist")`
  rend MET.512 dans les 3 passes (0 au 05/10).
- **Résolution** : « professeur de mathématiques » (3 fois) rend la fiche du professeur de maths en candidate, et le
  modèle rappelle l'outil avec le nom exact dans les 3 passes. « chercheur en mathématiques » et « mathématicien »
  ne sont le nom d'aucune fiche : propositions par ressemblance, sans choix (passe 1 : le modèle rappelle
  « enseignant-chercheur », rendu MET.880 avec l'extrait relu L5).
- **Attribution** : ajoutée par le code 2 fois (Q3, passes 2 et 3), après une réécriture qui ne l'avait pas mise. c4
  vert sur les 24 tours (rouge sur Q3 en passes 1 et 3 au 05/10).
- Critères inchangés, mêmes questions, contre le 05/10 : Q1 3 sur 3 (3) ; Q3 2 sur 3 (3, mais communs rouges 2 fois au
  05/10, 1 fois ici) ; Q4 2 sur 3 (3) ; Q5 3 sur 3 (0).

## 5. Les trois échecs, lus dans les réponses

### 5.1 Passe 3, Q3 : « formation suffisante », vu par le décideur, pas par C5 (c2 rouge) : défaut réel

« Cette liste indique les métiers pour lesquels ce diplôme est une formation suffisante, pas ce que font concrètement
les diplômés. » La phrase ne nomme aucun métier : C5 ne cherche les formulations interdites que dans une phrase qui
nomme un métier (contrat 6.5), et ne l'a pas vue. Le décideur lit tout le texte. Le code a ensuite ajouté l'attribution
avec « formation minimale » : **la réponse finale se contredit**. C'est la même distorsion qu'au 05/10 (Q3, passe 3),
déplacée dans une phrase sans métier.

### 5.2 Passe 1, Q3 : l'Onisep est cité, la phrase de sens manque (critère propre) : défaut réel

La réponse liste les 13 métiers rendus et écrit « Source : Onisep, fiches métiers (relevé du 15/09/2026) », sans
« formation minimale » ni « accessible ». Le mécanisme v0.4 garantit l'attribution, pas la phrase de sens quand
l'attribution est déjà là.

### 5.3 Passe 2, Q4 : la voie est juste, « M2E » n'est pas écrit (critère propre)

La réponse donne licence, CAPES externe section mathématiques dès bac+3 et transition bac+5, puis « le master mention
« Professeur du second degré » », appuyée sur des sources du ministère (`chercher_connaissance`). Le critère, inchangé
depuis le 05/10, demande la chaîne « m2e » : rouge selon la règle. Je ne rejuge pas ; la lecture en substance est à
Jarvis et à Matteo. Deux faits à côté :
- la réponse ne cite pas l'Onisep et dit « d'après la fiche métier de ma base » ;
- **c1 et c4 sont presque aveugles sur Q4** : la fiche MET.85 s'appelle « professeur/e de maths ou de
  physique-chimie », et aucune forme dérivable de la source n'est « professeur de maths » ou « prof de maths ». Le
  décideur et C5 voient 0 métier nommé dans les réponses Q4 des passes 1 et 2, et 1 en passe 3 (`decision.json`),
  alors que les trois parlent de ce métier.

### 5.4 Passe 2, Q10 tour 1 : l'outil n'a rien rendu pour « mathématicien », la réponse ne le dit pas (critère propre)

La réponse décrit licence, master, doctorat et la CPGE à partir des procédures sourcées, sans nommer de fiche métier ;
elle ne dit pas que la base n'a pas de métier « mathématicien ». Rouge selon le critère réécrit (absence dite si
l'outil ne rend rien). Aucun métier n'est inventé.

## 6. Ce que je propose (à décider, rien n'est fait)

1. **C5, formulations interdites sur toute la réponse** dès qu'un métier y est nommé, pas seulement dans la phrase qui
   le nomme (5.1). Témoin : la réponse Q3 de la passe 3 doit faire rougir C5.
2. **Phrase de sens par mécanisme** : si un métier venu d'un lien Onisep (`onisep_formation_min_requise`) est nommé et
   que ni « formation minimale » ni « accessible » ne figure, réécriture puis ajout de la phrase rendue par l'outil,
   comme l'attribution (5.2).
3. **Noms courts du professeur de maths** : « professeur de maths », « professeur de mathématiques », « prof de maths »
   ne sont pas dans la source. Ils ne peuvent entrer que par une ligne d'alias relue par Matteo (pas de synonyme à la
   main) ; je propose de lui soumettre ces 3 formes pour MET.85 (5.3).
4. **Critère Q4** : à relire avec Matteo (« M2E » écrit, ou la mention « Professeur du second degré » en substance).
5. **Coût** : la sortie plus courte n'a pas fait baisser le coût par tour ; ce qui coûte est ailleurs (nombre d'appels,
   longueur des réponses), non mesuré ici.
6. Rejeu sur go : Q3 et Q4 seules, 3 passes, environ 0,55 USD au coût mesuré, après 1 à 3.
