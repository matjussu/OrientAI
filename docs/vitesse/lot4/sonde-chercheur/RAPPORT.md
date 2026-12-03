# Sonde du chercheur rapide : rapport

Ordre 2026-12-02-2258 (Jarvis), go de dépense de Matteo 16386 (0,15 USD au plus). Règle écrite, commitée et poussée
**avant** le premier appel : `REGLE.md`, commit `889e9d62` (23h14:44 Paris le 02/12), aucune modification après. Sonde
jouée le 02/12 vers 23h20 : 44 appels sur 44, **0,0626 USD** lus sur l'usage rendu. Résultats bruts : `sonde.jsonl` ;
sortie du comparateur : `resultats.txt`.

## 0. Résumé pour Matteo

On voulait savoir si un petit modèle rapide (celui qui sert déjà de filtre) pouvait choisir les recherches à la place
de GLM, pour gagner du temps. Réponse : **il est très rapide, mais il ne choisit pas les mêmes recherches**.

- **Vitesse : oui.** 0,7 s par appel en médiane (1,3 s au plus), jamais de réflexion. GLM met en général plusieurs
  GLM a mis 12,8 s en médiane pour son premier appel (2,8 à 35,2 s, 9 questions du lot A, journal du 01/12).
- **Choix des recherches : non.** Il retrouve **22 %** des recherches que GLM faisait d'abord (10 sur 46), il en fallait
  70 %. Même en ne lui demandant que le bon outil, sans regarder ce qu'il cherche, on reste à 35 %.
- **Ce qu'il fait de travers**, vu sur les 44 réponses :
  - il cherche presque tout par nom de formation (« je retrouve ... ») au lieu de chercher par type et par lieu, et il
    va rarement voir les procédures officielles (Parcoursup, santé, aides) : 9 fois contre 18 pour GLM ;
  - il prend les spécialités du bac pour des licences (« suites de la licence Mathématiques complémentaires ») ;
  - **il invente des numéros de fiche** : 4 tirages sur 44 demandent à lire une fiche qu'aucune recherche n'a rendue. Les
    numéros existent, mais ce sont d'autres formations (Amiens au lieu de Saint-Étienne, Rodez au lieu de Lyon). C'est
    le défaut le plus grave pour la vérité.
- **Conséquence** : l'option D, telle que je l'avais recommandée, s'arrête ici, à la première condition d'arrêt écrite
  dans le cadrage. Rien n'a été codé, rien n'a été dépensé d'autre. L'option C (le texte s'affiche pendant qu'il s'écrit)
  reste la suite, sans dépense pour la concevoir.

## 1. Verdict contre la règle

| Critère (REGLE.md, section 5) | Mesure | Verdict |
|---|---|---|
| S1 : recherches de R1 retrouvées, lot A, 2 tirages | 10/46, **22 %** (seuil d'échec : sous 50 %) | **ÉCHEC** |
| S1 : fini trop tôt | 0/20 tirages (`fini` jamais appelé au premier tour) | sans effet |
| S2 : réflexion | 0 appel sur 44 avec `reasoning_tokens` > 0 ou bloc `thinking` | tenu |
| S2 : durée | médiane 0,72 s, max 1,28 s (seuils : 3 s et 10 s) | **TENU** |

Le lot B (12 questions du 02/11, lu sans seuil) dit la même chose : 13 recherches retrouvées sur 68 (19 %).

## 2. L'échec vient-il du critère ? Lecture après coup, sans effet sur le verdict

Trois lectures du même lot A, du plus strict au plus lâche (script en fin de section, joué sur `sonde.jsonl`) :

| Critère | Retrouvées |
|---|---|
| Règle (même outil, même lieu, mêmes types ou même thème) | 10/46 (22 %) |
| Règle sans le lieu (n=20 et n=43 : le chercheur ajoute « Lyon » ou « Villepinte », GLM ne filtrait pas sur le lieu) | 14/46 (30 %) |
| Même outil seulement, arguments ignorés | 16/46 (35 %) |

Même la lecture la plus lâche reste sous le seuil d'échec de 50 % : le défaut est dans le choix des outils, pas dans la
précision du comparateur. Les témoins du comparateur étaient verts avant la sonde (`comparer.py --temoins` : 23/23
contre lui-même, 3/23 sur des questions permutées, lecteur 27/27 contre les arguments).

Répartition des outils sur le lot A (2 tirages ; GLM : R1 compté deux fois pour comparer) :

| Outil | Chercheur | GLM (R1) |
|---|---|---|
| `trouver_formation` (par nom) | 21 | 12 |
| `chercher_formations` (par type et lieu) | 8 | 14 |
| `chercher_connaissance` (procédures) | 9 | 18 |
| `suites` | 4 | 0 |
| `metiers` | 0 | 2 |
| `lire_fiche` (numéro inventé) | 1 | 0 |
| `mettre_a_jour_profil` | 0 | non compté (GLM le fait presque à chaque tour) |

Exemples (lot A) :
- n=12 (marketing digital après un bac STMG) : GLM cherche Parcoursup, le métier, les BUT TC ; le chercheur tente 3
  noms de formation et une question libre aux procédures. 0/3 sur les deux tirages.
- n=59 (LLCER anglais et maths complémentaires, parents qui veulent la santé) : GLM va voir les études de santé et
  Parcoursup ; le chercheur demande « les suites officielles de la licence LLCER anglais » et « de la licence
  Mathématiques complémentaires », qui sont des spécialités du bac. 0/2 sur les deux tirages.
- n=68 (kiné autour de Sceaux) : GLM cherche les études de santé, puis les PASS, LAS et STAPS ; le chercheur tente
  « PASS kiné Sceaux », « licence kinésithérapie Sceaux »... par nom. 0/4.
- Réussites : n=4 (licence ou BUT d'info à Lyon, 1/1), n=29 (comparer deux formations nommées, 2/2), n=32 tirage 2
  (MPSI Louis-le-Grand et Henri-IV, 2/2) : quand la question nomme les formations, il fait comme GLM.

## 3. Numéros de fiche inventés

Sur 44 tirages, 4 appellent `lire_fiche` au premier tour, avant toute recherche, sur 5 numéros qu'aucun outil n'a rendus
(lus dans la base servie, `formation`, le 02/12) :

| Question | Numéro demandé | Ce que la base y met | Ce que la question visait |
|---|---|---|---|
| V-MAT-15.0 (2 tirages) | `psup:10204` | Licence Mathématiques, Université d'Amiens | portail maths accès santé, Saint-Étienne |
| V-INF-06.0 tirage 2 | `psup:2495`, `psup:2496` | BUT Informatique et BUT QLIO, IUT de Rodez | BUT info de la Doua, licence de Lyon 1 |
| n=46 tirage 2 | `but:info:3` | absent de la base | BUT informatique de Nantes |

Supposé, non vérifié : rien dans le moteur n'empêche `lire_fiche` de lire un numéro jamais rendu dans la conversation.
La seule recherche faite est un `grep ids_rendus src/v2/*.py` : ce nom sert à la désignation (`designation.py`), à la
liste (`memoire.py`) et au vérificateur, pas à l'exécution de `lire_fiche`. Ce n'est pas propre au chercheur : la sonde
n'a pas mesuré si GLM le fait.

## 4. Établi, non établi

**Établi** (sur ces 44 appels) :
- `mistral-small-2603`, `tool_choice` « any », 12 outils : 0,4 à 1,3 s par appel, aucune réflexion, entrée de 9 229 jetons
  sans cache au premier appel, 51 jetons de sortie en médiane, 0,0014 USD par appel.
- Au premier appel, il ne choisit pas les recherches de GLM : 22 % retrouvées (seuil d'échec 50 %), 35 % en ne
  comparant que les outils.
- Il invente des numéros de fiche dans 4 tirages sur 44.

**Non établi** :
- Ce qu'il ferait aux tours suivants, avec les résultats sous les yeux (la sonde ne joue que le premier appel ; c'était
  le rôle du banc éclaireur, qui n'a plus lieu d'être pour ce modèle).
- Si GLM retrouverait ses propres recherches à un second tirage : la référence est un seul tirage de GLM (rejeu non
  joué). Le seuil de 70 % laissait cette marge ; à 22 %, elle ne change pas le verdict.
- Si un autre modèle sans réflexion ferait mieux (aucun autre essayé).
- Si la consigne du rôle, écrite pour cette sonde, a poussé vers `trouver_formation` : une seule formulation essayée.
  Changer la consigne pour corriger un modèle serait une micro-correction de prompt, pas un mécanisme : je ne le
  propose pas.

## 5. Étape suivante, chiffrée

1. **Recommandé : arrêter D et passer à C** (le texte s'affiche pendant qu'il s'écrit ; cadrage, section 3.3 et plan,
   étape 5). Conception : 0 USD. Gain attendu, sur le papier : 3 s en médiane, 6 s sur les plus longues ; pas de
   risque pour la vérité. Il touche le moteur et le site (B828).
2. **Possible, si tu veux encore tenter D** : la même sonde, sans rien changer d'autre, sur un modèle plus fort et sans
   réflexion, par exemple `mistral-medium-2604`. Le script prend le modèle et ses prix en tête de fichier. Au tarif de
   `src/eval/battery/config.py` (1,50 USD le million en entrée, 7,50 en sortie), 44 appels de 9 200 jetons coûtent
   environ 0,63 USD, 22 appels (un tirage) 0,32 USD : au-delà du plafond accordé, donc sur un nouveau go. Son temps de
   réponse est à mesurer : ce qui rendait D intéressant, c'était la seconde par appel. Je ne le recommande pas en
   premier : rien ne dit qu'un modèle moyen choisit mieux, et le gain fond s'il est lent.
3. Dans les deux cas : une garde « `lire_fiche` ne lit qu'un numéro rendu dans la conversation » se discute à part
   (B831), car elle protège aussi GLM.

## 6. Fichiers

| Fichier | Rôle |
|---|---|
| `REGLE.md` | règle écrite avant tout appel (commit `889e9d62`) |
| `capturer.py`, `entrees.json` | entrée exacte du premier appel au cerveau, capturée par le code de prod réseau coupé |
| `extraire_lot_b.py`, `lot_b_reference.json` | les 12 questions du 02/11 et les outils de leur tour |
| `phrase_ancienne.py` | générateur de phrases d'avant B810, recopié de `42b760ae^` |
| `comparer.py` | lecteur de phrases, comparateur, témoins, verdict |
| `sonde.py`, `sonde.jsonl` | les 44 appels et leurs réponses brutes |
| `resultats.txt` | sortie de `comparer.py` |

Lecture de la section 2 et durée du premier appel de GLM : `python3 -I comparer.py --lectures` (sortie reproduite
dans `resultats.txt`, en fin de fichier).
