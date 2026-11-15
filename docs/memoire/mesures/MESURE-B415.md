# B415 : mesure à blanc du contrôle « taux d'une ligne à paire cité sans sa population » (15/11, sans modèle)

Ordre de Jarvis (nuit du 15/11, délégation de Matteo 15430) : mesurer, sans dépense, ce qu'un contrôle en relevé
seulement relèverait, chaque relevé relu à la main. Rien n'est codé dans `src/`, rien ne réécrit une réponse. Le chiffre
va à Matteo, qui décide de la suite.

Script : `docs/memoire/mesures/mesure_b415.py` (définition du contrôle dans sa docstring) ; relevés bruts :
`mesure_b415.json`. Traces lues : les 77 fichiers `results/multiversion/*/v2*__*.jsonl` des bancs v2 (v2i à v2w).

## Ce que le contrôle voit

- **309 tours** où un outil a rendu une ligne d'insertion à paire (sortants et poursuivants, `_chiffres_insertion`).
- **370 phrases** de leurs réponses parlent d'emploi et citent un des taux de ces lignes (pourcentage à 1 point près, ou
  fraction « N sur M », « la moitié », « deux tiers », à 5 points près).
- **225 relevés** (phrase sans la population du taux), soit **74 phrases distinctes** (le reste : les mêmes tours rejoués
  par plusieurs bancs).

## Relecture à la main des 74 phrases distinctes

| Classe | Phrases | Vrai ou faux | Exemple |
|---|---|---|---|
| Écrites par le code (secours « fiches », libellé `outils.py:1984`) | 39 | **vrais** : la population n'y est pas | « Insertion, taux d'emploi salarié en France à 12 mois (InserSup, promotion 2024, INFORMATIQUE) : 59,09 % » |
| Écrites par le modèle, ligne de la formation, taux seul | 13 | **vrais** | « 84 % sont en emploi salarié en France 12 mois après le diplôme » (REP-05, v2r) ; « 7 sur 10 » (V-MAT-14, v2s) |
| Écrites par le modèle, taux juxtaposé aux poursuivants (la forme de B415) | 3 | **vrais**, les plus trompeurs | « 62 % en emploi salarié 12 mois après, et 34 diplômés ont poursuivi leurs études » (V-INF-20, v2s) |
| Modèle, population dite juste avant (titre ou phrase précédente) | 2 | **faux** (le contrôle lit la phrase seule) | PIE-02 et REP-05 de la v2l : « diplômés sortis des études » dans le titre de la liste |
| Lignes nationales (« toutes formations de la mention ») | 14 | **faux pour ce contrôle** : pas une ligne à paire ; le taux tombe à moins d'un point d'un taux de la fiche par coïncidence. Même omission sur le fond : le chiffre national ne compte pas non plus les poursuivants | « À l'échelle nationale, toutes formations de la mention : 64 % en emploi à 12 mois » |
| Salaire médian (« la moitié gagne plus ») | 3 | **faux** | « la moitié des diplômés en emploi salarié gagne plus, l'autre moins » |

Bilan : **55 vrais sur 74** (39 du code, 16 du modèle), **19 faux** (14 nationaux, 3 salaires, 2 dont la population est
dans la ligne d'avant). Sur le seul texte du modèle : 16 vrais sur 35 relevés.

## Ce que la mesure dit pour la décision (à Matteo)

1. **Le défaut est surtout écrit par le code** : 39 des 55 vrais viennent du secours « fiches » (texte sans modèle,
   servi quand le tour n'a pas fini à temps), dont le libellé du taux ne reprend pas la phrase à paire validée en 11372.
   Mécanisme possible, non écrit : que ce libellé porte la même population que la ligne de l'outil. Changement de texte
   servi, donc à faire valider.
2. **Côté modèle, 16 phrases sur 370 qui citent un taux** (vers 4 %), dont 3 de la forme exacte de B415. Le contrôle en
   relevé, tel que mesuré, en trouverait 16 avec 19 faux ; trois retouches évidentes, **estimées, non rejouées** : écarter
   les lignes nationales et les médianes de salaire, et lire aussi la ligne de titre qui précède une liste. Elles
   ramèneraient les faux à 0 sur cet échantillon, à re-mesurer avant de s'y fier.
3. Limites : motif, pas compréhension ; une phrase qui nomme la population en d'autres mots peut être relevée à tort, et
   une phrase trompeuse qui contient « sortis » pour une autre raison passe. Une seule lecture, la mienne ; à relire par
   Jarvis. La phrase du scénario (C2.1 du 14/11) n'est pas dans ces traces (jeu hors du lanceur).
