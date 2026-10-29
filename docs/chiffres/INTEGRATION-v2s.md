# Intégration du vérificateur des chiffres après la v2s : ce qui est prêt (29/10, Claudette 2)

Demande de Jarvis du 29/10 : préparer l'intégration dans la v2s, pour **après la recette P2 de Claudette 1**. Rien n'est
fusionné ni codé dans la zone de Claudette 1 (`src/api/v2.py`, `src/v2/outils.py`). Les états cités sont relevés le
29/10 sur `origin/feat/couverture-l4-specifiques` (3c718cc5) et sur `feat/verificateur-chiffres`.

## 1. Ce que la v2s sert, et ce que le lot change

- La v2s sert le prompt **v8** (`src/api/v2.py`, `PROMPTS["v2s"] = "v8"`). Le mécanisme des chiffres ne s'active qu'avec
  un prompt de `chiffres.PROMPTS_CHIFFRES` (v9, v9l) : fusionner le code du lot ne change donc **rien** à ce que sert
  la v2s tant que son prompt reste v8. Mais `src_v2_sha` change, donc ses empreintes attendues aussi : la fusion du lot
  se fait dans une version suivante, pas dans la v2s servie.
- Version proposée : **v2t** = v2s + le lot. Déclaration dans `src/api/v2.py`, zone de Claudette 1, à arbitrer par
  Jarvis :
  - `PROMPTS["v2t"]` ;
  - empreintes `ATTENDU_V2T` ;
  - mêmes fonctions de version que la v2s.

## 2. Fichiers du lot, et ceux que les deux branches touchent

Le lot touche :
- `src/v2/chiffres.py` (nouveau), `src/v2/pipeline.py`, `src/v2/designation.py` ;
- `src/v2/prompt.py`, `Dockerfile`, `.dockerignore` (enregistrement de v9 et v9l) ;
- `src/eval/multiversion/versions/v2r9*.py` ;
- les docs et mesures.

Fichiers modifiés des deux côtés depuis `main` (relevé `comm` du 29/10) :
- `src/v2/pipeline.py` : une seule ligne côté v2s (`catalogue(..., l4=...)`, ligne 395), loin des parties du lot
  (`_completer`, `_controler`, `_fin`). Pas de conflit attendu (supposé : à vérifier par une fusion d'essai dans une
  copie jetable, jamais dans l'arbre de travail).
- `docs/couverture/BACKLOG.md` et `results/jarvis_analyse_2026-09-05/REPRISE.md` : documents, fusion à la main.

## 3. Le prompt de la v2t

Il dépend de la recette du lot (bras B, v9, ou bras C, v9l, `results/multiversion/2026-10-29_recette_lot_chiffres/`).
Au prompt retenu s'ajoute la **ligne B241** : la v2s rend des ensembles `ens:` (`Outils._bornes_ensemble`, Claudette 1),
que ni la v9 ni la v9l ne mentionnent. Ligne proposée (`docs/chiffres/RAPPORT-implementation-rejeu.md`, section
1 quater) :

> « - Pour une fourchette ou un « au mieux » sur toute une recherche, désigne l'ensemble que l'outil donne :
> [[ens:...#coût de scolarité annuel]] pour la fourchette, ou [[ens:...#taux d'accès:max]] pour une borne ; le code
> écrit la portée. Ne tire jamais une fourchette des seules fiches listées. »

Ce sera un nouveau texte (v9.1 ou v9l.1), écrit depuis le prompt retenu à l'octet, à valider par Jarvis puis Matteo.
- Côté code, B241 est déjà prêt : jeton de valeur d'ensemble, portée écrite par le code, hors règle de même proposition,
  jamais nommé par B285 ; levier `portee_absente` rouge.
- Ce qui n'a jamais été joué : un ensemble réel dans un banc. Les ensembles n'existent qu'en v2s, et les tests portent
  sur le format exact de son code. Le banc de la v2t est le premier où ils seront joués.

## 4. Ordre proposé, après la recette P2

1. Fusion d'essai `feat/verificateur-chiffres` dans `feat/couverture-l4-specifiques`, dans une copie jetable : relevé des
   conflits, suite de tests du lot et des tests de la v2s (`tests/test_v2s_p2.py`), sur tour de mémoire.
2. Texte v9.1 (ou v9l.1) avec la ligne B241, à valider.
3. Déclaration de la v2t (zone de Claudette 1), empreintes relevées.
4. Banc de la v2t chez Scaleway : les tours de la recette du lot, et ceux de la v2s qui rendent des ensembles. Budget
   et critère soumis avant tout appel.
