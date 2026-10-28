# Avenant au banc vertical v2q : pause pour panne de Scaleway, et reprise (27/10, écrit pendant la pause, avant la reprise)

Décisions de Jarvis du 27/10 : « PAUSE » à 11h41 sur l'alerte de mi-parcours ; puis, sur le diagnostic corrigé, rejeu à
la reprise des conversations touchées par la panne, et reprise seulement si Scaleway rend 200 avec un débit normal, mesuré
avant par une sonde. La règle (`REGLE.md`) ne change pas ; cet avenant dit quand et comment la suite est jouée. Soumis à
la relecture de Jarvis avant tout appel de la reprise.

## 1. Ce qui s'est passé (mesuré tour par tour : modèle de chaque appel abouti au cerveau)

- **Jusqu'à environ 10h55** (conversations 1 à 23) : le cerveau est servi par Scaleway (`glm-5.3`), de plus en plus
  lentement. Médiane du débit (jetons de sortie par seconde d'appel, appels de plus de 200 jetons de sortie,
  `debit.py`) : 131 à 135 à l'éclaireur (08h27-08h57) ; 134 sur les conversations 1 à 6 ; 92 sur 7 à 12 ; 83 sur 13 à 18.
- **D'environ 11h00 à 11h34** (V-SAN-01.1 à V-SAN-07, les deux versions) : **presque plus rien n'aboutit**. 6 tours de
  la v2p et 8 de la v2q n'ont aucun appel abouti ; ils attendent l'échéance de 120 s (`ReadTimeout`) et rendent le
  secours vide (125 caractères, 0,0003 USD). Un délai dépassé ne
  déclenche jamais la bascule vers Mistral (règle P1, `src/api/cerveau.py`) : le secours n'a rien protégé (BACKLOG B172).
- **À partir d'environ 11h36** (V-SAN-08, V-SAN-09) : Scaleway rend 502 en moins de 0,2 s (sonde de Jarvis à 11h45),
  la bascule joue et tous les appels sont servis par Mistral (`zai-glm-5-3`), soit 3 tours par version.
- La prod n'a touché aucun élève : aucun tour visiteur depuis le 26/10 à 22h43 (vérifié par Jarvis).
- Pause propre à 11h41:51 : la boucle du lanceur a été arrêtée seule, après le départ de la v2p sur la 30e conversation
  (V-SAN-09). Dernier tour à 11h42:59. Dépense à la pause : **8,002233 USD**, le registre étant égal au recompte des
  tours ; 86 tours, 0 erreur technique.

## 2. Condition de reprise : une sonde, seuils écrits avant

- **Sonde** (`sonde_debit.sh`) : la v2p (la prod, archive de main) joue V-INF-17, V-INF-18 et V-MAT-11. Ce sont trois
  conversations à un tour, environ 0,15 USD, 6 appels mesurables. Même lanceur et même environnement que le banc, sous un
  tag à part (`2026-10-27_sonde_debit_<HHMM>`), avec un plafond de 0,40 USD par sonde.
- **Reprise permise si les trois tiennent** :
  - **Scaleway sert** : 0 tour en panne, c'est-à-dire que chaque tour a au moins un appel `glm-5.3` abouti (le serveur a
    rendu 200) et aucun appel servi par Mistral ;
  - **débit d'au moins 110 jetons/s** en médiane ;
  - **au moins 4 appels mesurés**.
- **Pourquoi 110** : sur ces 6 mêmes appels, à l'éclaireur de 08h27, la v2p a rendu une médiane de 124,8 (`debit.py`,
  témoin rejoué le 27/10), alors que le régime dégradé du banc était à 83 à 92. Un seuil à 120, suggéré d'abord par
  Jarvis, ne laisserait que 4 % sous la normale mesurée sur ces appels : une matinée normale pourrait échouer. À 110, on
  reste à 12 % sous la normale et nettement au-dessus du régime dégradé.
- **Au plus 4 sondes par jour**, à au moins 45 minutes d'écart (environ 0,60 USD au plus). Leur coût entre dans le
  recompte final, sous le même plafond de 25 USD. Si aucune sonde ne passe dans la journée : pas de reprise ce jour-là,
  je préviens Jarvis, et la sonde se refait un autre jour sur son go.

## 3. Reprise

- **Retrait des conversations touchées, fait le 27/10 pendant la pause** (`retirer_panne.py`) : les 8 conversations dont
  au moins un tour, de l'une ou l'autre version, est en panne (V-SAN-01, V-SAN-03 à V-SAN-09) sont retirées des sorties.
  Leurs lignes sont gardées à l'octet dans `panne_scaleway_2026-10-27/` (12 lignes par version, `bilan.json`). Contrôle :
  l'union de l'archive et des fichiers gardés est identique aux fichiers d'origine (même md5), et une seconde exécution
  est refusée. Leur coût (0,675 USD) reste au registre.
- **Lanceur** `reprendre_banc.sh` : il joue toutes les conversations que les deux versions n'ont pas complètes (autant
  de tours écrits que la conversation en a), soit les 8 retirées et les 27 jamais jouées, 35 en tout. Il les joue dans
  l'ordre du banc, avec l'alternance de la boucle d'origine selon leur rang (rang pair : la v2p d'abord), le même tag, le
  même registre et le même plafond. La réserve reste de 0,80, et la date figée reste le 2026-10-27 pour les deux versions,
  même si la reprise se fait un autre jour. Garde C: inchangée (14 Go).
- **Gardes pendant la reprise**, avant chaque conversation, sur les 3 dernières conversations jouées par la reprise
  elle-même (jamais celles d'avant la pause) :
  - un tour en panne : nouvelle pause, et je préviens Jarvis ;
  - débit médian sous **100 jetons/s**, avec au moins 6 appels mesurés : nouvelle pause. Ce seuil est plus bas que celui
    de la sonde parce qu'il porte sur un mélange de tours longs et courts ; sur les conversations 1 à 3, en conditions
    normales, la garde rend 155,8.
  Témoins joués le 27/10 sur les sorties de la pause : sur V-SAN-07 à V-SAN-09, la garde rend 8 tours en panne (elle
  coupe) ; sur V-INF-01 à V-INF-03, 155,8 jetons/s et 0 panne (elle laisse passer).
- **Coût estimé de la reprise** : environ 12,1 USD pour les 35 conversations (48 tours par version). C'est
  l'estimation de la règle, rapportée à ce que la dépense réelle valait à la pause (0,889 fois l'estimation). Total du
  banc : environ 20,1 USD, plus les sondes, sous les 25.

## 4. Raccord des 22 conversations gardées

- **Elles comptent toutes**, sans rejeu : chacune a été jouée en entier par Scaleway, par les deux versions l'une après
  l'autre, sous le même débit. La comparaison de chaque paire reste juste. Les points durs de la règle se calculent sur
  les 57 conversations : les 22 gardées et les 35 de la reprise.
- **Lecture par régime, publiée à côté** : chaque paire est classée par la médiane de débit de ses propres appels, au
  seuil de 110 jetons/s, en régime normal ou dégradé. Chaque point dur (D1a, D1b, D1c, D8, D10a, D10b, D11) est aussi
  donné sur les seules paires au régime normal.
- **Clause de lecture, écrite avant** : si un point dur change de lecture entre « toutes les paires » et « paires au
  régime normal » (tenu d'un côté, manqué de l'autre), le verdict de la règle est publié tel quel, marqué « dépend du
  débit », et Matteo tranche. Rien n'est rejoué sans go.
