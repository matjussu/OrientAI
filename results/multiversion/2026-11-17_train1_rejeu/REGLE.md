# Règle du rejeu ciblé du train 1 (écrite avant le premier tour, 17/11/2026)

Demande de Jarvis du 17/11 après le juge du banc (ordre 2026-11-16-1340) : rejeu ciblé, **version du train seule**, une
passe, avant tout changement de la base (le 5(i) attend la fin de ce rejeu).

## 1. Ce qui est rejoué

- Supérieur (`superieur_avant`, sha 2367a55410da), date figée 2026-11-16 : **Q01, Q03, Q18**, les 3 échéances du banc
  (Q18 : erreur 500 de Mistral au banc). Question : Mistral est-il revenu ? Q03 est la seule mesure de ce que le train
  apporte aux licences pro en alternance.
- Lycéens (`vertical`, sha f467374be3d7), date figée 2026-10-13 : les conversations **V-INF-15** (1 tour) et **V-MAT-02**
  (2 tours, rejouée entière : le tour 1 suppose le tour 0). Ce sont les 3 tours qui font franchir le seuil (ii) de la
  règle du banc. Question : bruit d'un tirage, ou vraie perte ?

## 2. Version et base

Exactement celles du banc (`results/multiversion/2026-11-17_train1/REGLE.md`, sections 2, 6 et 7) : v2w, même code de
`src/v2` et `src/api` (src_v2_sha b1b84e41afe7, vérifié par `demarrer()` contre `ATTENDU_V2W`), base promue
22f16f78ce20. Seul écart dans l'arbre : `src/collect/base_etape_c.py` modifié pour le 5(i), non importé par le service
(`grep` du 17/11 sur `src/v2`, `src/api`, `src/base_c`, `src/eval/multiversion` : aucun import).

## 3. Garde

Plafond Mistral **0,80 USD** (registre propre à ce tag), réserve 0,30 par conversation, une conversation par appel du
lanceur, sous le verrou `clairiere-lourd`, au premier plan. Une seule passe : rien n'est rejoué une deuxième fois.

## 4. Juge

Juge aveugle, passe à part (même juge que le banc : Opus 5.5 effort low, `claude -p`, sans clé API), contre les **mêmes
réponses de référence** que le banc, copiées du banc et non rejouées : v2w du 16/11 et ChatGPT du 16/11 pour Q01, Q03,
Q18 ; v2t du 30/10 pour les 3 tours lycéens.

## 5. Lecture (écrite avant le jeu)

- Échéances : une question rejouée sous 210 s, avec un appel final normal, dit que l'échéance du banc venait du
  fournisseur ; une nouvelle échéance la laisse ouverte.
- Lycéens : si le rejeu repasse les 3 tours à moins de 3 points sous la v2t, la perte du banc est lue comme un bruit de
  tirage, et la condition (ii) est recomptée sur le rejeu **en le disant** ; si 2 tours ou plus perdent encore 3 points,
  la perte est lue comme réelle. Dans tous les cas, le banc reste tel quel et c'est Matteo qui tranche la zone grise.
