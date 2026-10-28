# Chiffres désignés : conception courte (ordre 2026-10-28-0840, livrable 2, soumise à Jarvis avant le code)

28/10/2026, Claudette 2. S'appuie sur `ETAT-DES-LIEUX.md` (mesures citées par section : EDL §n) et sur
`mesures/notions_citees.txt`. Ce qui n'est pas mesuré est marqué **supposé**.

## 1. Le principe retenu : la formation et ses chiffres sortent du même identifiant

Le modèle n'écrit plus aucun chiffre de donnée. Il écrit un **jeton** à la place de la formation qu'il présente avec ses
chiffres, dans la syntaxe des marqueurs qu'il pratique déjà :

`[[psup:39214|Places|Taux d'accès]]`

Le code remplace le jeton par **le nom de la formation et ses valeurs**, tirés de la même fiche :
« Licence Informatique, Marseille Saint-Charles (60 places, taux d'accès 44 % en 2025) ».

- La notion se désigne par **le libellé que le modèle lit dans la sortie de l'outil** (« Taux d'accès », « Candidats
  ayant postulé »). C'est le champ `libelle` des valeurs structurées : rien à apprendre, rien à changer dans
  `outils.py`. Correspondance exacte après normalisation (casse, accents). L'année par défaut est la plus récente ;
  `Taux d'accès@2023` désigne une autre année.
- **Le code écrit toujours l'année** quand la notion en a plusieurs dans la conversation. C'est le cas pour 27 % des
  chiffres adossés aujourd'hui (1 860 sur 6 802, `notions_citees.txt`), dont l'année n'est donc pas contrôlée.
- Le nom vient de `nom_carte` (déjà utilisé par R1), complété du lieu : site ou commune. Si deux formations désignées
  restent impossibles à distinguer, le code ajoute la spécialité.
- `[[id]]` sans notion garde son rôle actuel : désigner la formation, sans chiffre.

**Option écartée : le repère de valeur seul** (`{{psup:39213:taux}}` après un nom écrit librement). C'est plus souple
pour la prose, mais la paire reste écrite par le modèle : « une mauvaise valeur désignée est écrite fidèlement »
(recherche du 14/10). Il faudrait alors un contrôle de paire sur le texte, celui qui donne 1 vraie alerte sur 40
(EDL §5).

## 2. Les 4 erreurs de fait, rejouées sur le papier

| Erreur | Avec les jetons |
|---|---|
| Saint-Charles « 47 % » (c'est Aix) | Impossible à écrire : `[[psup:39214\|Taux d'accès]]` rend 44 %, `[[psup:39213\|...]]` rend « Aix-en-Provence (Montperrin), 47 % ». Reste le cas « à Saint-Charles, [[psup:39213\|...]] » (nom libre à côté du jeton d'une autre fiche) : contrôle du **lieu concurrent**, section 4. |
| « 710 places et 21 % » | Impossible : un jeton ne rend que les valeurs d'une seule fiche. |
| Beaune (« plus d'un admis sur 3 » pour deux IFSI) | Impossible : une valeur appartient toujours à une fiche. Le modèle écrit deux jetons, rendus « Semur-en-Auxois (2 admis sur 5 venaient d'un bac techno) et Beaune (environ 1 sur 3) ». La phrase collective n'est plus écrivable. |
| « entre 0 et 175 € » pour tout le paramédical public | Le nombre n'est plus écrivable librement. La fourchette passe par le jeton d'agrégat (section 3), et le code écrit toujours sa portée : « de 0 à 175 € par an (sur les 3 formations lues ici) ». La généralisation en mots reste possible (« les formations publiques coûtent peu ») mais n'est plus chiffrée. **Rendue visible, pas impossible.** |

## 3. Les trois restes

- **Calculs.** Pas d'outil `calculer`. Mesure du 14/10 (B122 de la branche v2m) : 3 échéances sur 12 venaient d'un
  raisonnement de 64 à 88 s dans l'appel qui demande `calculer`, et les tours avec `calculer` ont une latence médiane
  de 107 s contre 28 s.
  À la place, deux mécanismes :
  - (a) **des valeurs dérivées calculées par le code à la lecture d'une fiche**, d'une table fermée, chacune avec son
    hypothèse dans son libellé : coût du cycle (droits x durée + CVEC x durée), part avec mention (100 - sans mention),
    mention bien ou mieux (B + TB + TBF). Elles entrent dans `etat.valeurs` et sont ajoutées au texte de l'outil par le
    pipeline. Le modèle les désigne comme les autres et n'a rien à calculer. Les calculs relus à l'état des lieux
    (« environ 280 € », « 850 € pour 3 ans », 84 % « bien ou mieux », EDL §4) sont tous de ce type ;
  - (b) **un seul agrégat**, la fourchette `[[plage|Taux d'accès|psup:a,psup:b,psup:c]]`, calculé au rendu, avec sa
    portée.
  Le modèle ne fait plus aucun aller-retour d'outil pour calculer. Que le raisonnement ne s'allonge pas quand même
  est **supposé** : c'est à mesurer à l'éclaireur, sur les questions de coût (V-INF-05, V-INF-16).
- **Montants du texte non structurés** (EPITA 10 400 € puis 9 900 €, Croix-Rouge 1 070 €). Ils représentent 1,1 % des
  chiffres (123 sur 11 589, EDL §4). **Reco** : non désignables en P2. Le modèle donne le total structuré et renvoie au
  détail de la fiche, que le panneau montre déjà. Leur structuration par année (B108 de la branche v2m) relève d'un
  lot de données. Option : un jeton de citation qui recopie la phrase de la source (plus lourd, rendu peu lisible).
- **Fractions et arrondis.** Règles du 14/10, appliquées par le code seul :
  - places et frais : exacts ;
  - pourcentage : à l'unité ; ou en fraction (dénominateur 2, 3, 4, 5 ou 10) si le modèle la demande (`Taux d'accès~`)
    ET que l'écart est de 2,5 points au plus, sinon le pourcentage ;
  - candidats : exacts sous 1 000, « près de » au-dessus, à la centaine (centaine **à confirmer**) ;
  - salaire médian : « environ », à la centaine ;
  - dérivés : « environ », avec l'hypothèse ;
  - tableaux et cartes : exacts.
  Le modèle choisit la forme, le code la borne. Les 9 « au-delà de la règle » et les lectures fautives de fractions
  (B247, B248) disparaissent.

## 4. Ce qui reste contrôlé, ce qui part

- **Reste ou arrive** :
  - **validité du jeton** : identifiant rendu dans la conversation (G2 actuel) et libellé présent pour lui, sinon
    réécriture ;
  - **aucun chiffre libre** : %, €, places, effectifs ou fraction hors jeton. On réutilise la mécanique actuelle
    (réécriture, puis retrait de la phrase). Restent libres : les années, les durées, les rangs, les ECTS, les niveaux
    (bac + 3), les dates, les notes, les distances, les chiffres repris de l'élève, et les nombres d'une phrase qui
    cite une section de procédure (C2 inchangé) ;
  - **lieu concurrent** : un jeton dont la proposition nomme le site ou la commune d'une autre formation désignée de
    la conversation, mais pas le sien, déclenche une réécriture (le cas Saint-Charles). Contrôle déterministe et
    étroit : le code sait à quelle fiche appartient le chiffre ;
  - inchangés : absences, C1 et C2, C4, C5, garde de rendu.
- **Part** : l'adossement des chiffres libres (`verifier`), les contrôles de libellé (`mal_nommes` : le libellé est
  écrit par le code), les fractions orales, les lectures B247 à B250. Le code reste dans le dépôt pour les versions
  antérieures.

## 5. Latence et coût

- **Réécritures** : aujourd'hui 191 tours sur 1 188 sont réécrits pour des chiffres, soit 3 286 s, 7,8 % du temps du
  cerveau (EDL §0). Gain maximal : ces 7,8 %, moins les réécritures nouvelles (chiffre libre, jeton invalide). Leur
  taux est **supposé** faible, et inconnu tant que l'éclaireur ne l'a pas mesuré : c'est le risque n°1.
- **Prompt** : environ 500 jetons de plus (**supposé**), dans le préfixe en cache.
- **Sorties d'outils** : 1 à 3 lignes dérivées par fiche lue (**supposé** : +2 à 5 % de jetons d'entrée).
- **Sorties du modèle** : un jeton à la place de « 60 places, taux d'accès 44 % », donc légèrement plus court
  (**supposé**).
- **Rendu** : quelques millisecondes, sans appel de modèle.
- **Coût du banc** : budget d'éclaireur calculé sur les tours mesurés, soumis avant toute dépense (ordre, livrable 6).

## 6. Branchement, fichiers, preuve

- **Drapeau** : le mécanisme est lié au prompt qui l'enseigne. `Pipeline(prompt="v9")` l'active
  (`src/v2/chiffres.py`, `PROMPTS_CHIFFRES`). On ne peut servir l'un sans l'autre : des jetons sans rendu
  s'afficheraient bruts, un rendu sans prompt resterait inerte. La v2s le prend en déclarant `prompt_version()` à
  « v9 », une ligne de la déclaration de Claudette 1 dans `src/api/v2.py` (je n'y touche pas). **Le prompt v9 = le
  prompt de la v2s + une section « chiffres » d'environ 15 lignes**, texte soumis à Jarvis et Matteo avant le banc (le
  prompt est un fichier porteur).
- **Fichiers** (annoncés avant édition) :
  - neuf : `src/v2/chiffres.py` (grammaire, rendu, règles d'arrondi, dérivés, contrôles) ;
  - modifiés : `src/v2/pipeline.py` (trois points d'accroche : texte d'outil, `_controler`, `_designer`),
    `src/v2/designation.py` (le motif des marqueurs accepte `|libellés` ; R1 et R7 inchangés), `src/v2/prompt.py`
    (`CHEMINS`), le fichier du prompt v9, `Dockerfile` et `.dockerignore` (prompt dans l'image).
  - Ni `outils.py` ni `src/api/v2.py`.
- **Preuve** : chaque garantie a son levier `ORIENTIA_SABOTAGE_V2` et son témoin rouge puis vert (règle 9) : rendu
  décalé, jeton d'une fiche non rendue, chiffre libre laissé, lieu concurrent ignoré, arrondi hors règle.
- **Rejeu hors ligne (0 USD)** : les archives d'octobre converties automatiquement en jetons là où la paire est juste
  et lisible (4 878 chiffres, EDL §5), puis rendues. Critère : 100 % des valeurs rendues égales à l'original aux
  règles d'arrondi près, et les 4 phrases fautives impossibles à reproduire à partir d'un jeton.
- **Puis l'éclaireur** (sur go, budget soumis) : taux de chiffres libres et de jetons invalides, latence des questions
  de coût, lisibilité du rendu.

## 7. Ce que je recommande

Jeton formation-et-chiffres (section 1), dérivés calculés par le code à la lecture, un seul agrégat (la fourchette),
montants du texte renvoyés à la fiche en P2, branchement par le prompt v9. À trancher par Jarvis ou Matteo :
- l'arrondi des candidats au-dessus de 1 000 (centaine ?) ;
- la table fermée des dérivés (les 3 proposés suffisent-ils ?) ;
- le prompt v9 construit sur celui de la v2s, à coordonner avec Claudette 1.
