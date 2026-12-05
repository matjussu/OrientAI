# Lot 2 : relancer Mistral une fois avant de basculer sur Scaleway

Ordre 2026-12-03-0027 (Jarvis), décision de Matteo 16379 (relancer une fois avant de basculer : oui), go pour coder
16401 (03/12). Claudette 2, 03/12/2026. Option 1 de la conception (`CONCEPTION.md`, même dossier, sections 1.4 et 1.6).
Aucune mise en prod, aucun allumage, aucun appel payant.

> **Correction du 03/12 (ordre 2026-12-03-1045, Claudette 1)** : allumée le 03/12 à 08h41, la relance a coûté sa
> réponse au premier cas réel, puis Jarvis l'a éteinte à 10h43 (décision de Matteo 16445). La règle est corrigée,
> toujours éteinte par défaut : **section 7**. Les sections 0 à 6 décrivent la règle de #384, gardée pour la trace ; ce
> que la section 7 change y est signalé.

## 0. En bref, pour Matteo

Aujourd'hui, quand Mistral se tait ou écrit trop lentement, Claire passe tout de suite sur Scaleway, et y reste
jusqu'à la fin de la question. Avec ce changement, elle redemande d'abord une fois à Mistral. S'il répond, la question
continue chez lui. S'il échoue encore, elle passe sur Scaleway comme aujourd'hui.

C'est derrière un interrupteur, **éteint**. Tant que tu ne l'allumes pas, rien ne change pour les élèves.

Ce qu'on ne sait pas encore : si Mistral repart vraiment quand on le relance tout de suite. Le gain annoncé par la
conception (175 s vers 150 s environ sur les questions touchées) est une estimation sur le papier. Une fois
l'interrupteur allumé, chaque relance est écrite dans le journal, et le premier épisode de pannes donnera la vraie
réponse, sans dépense en plus.

À savoir avant de fusionner : fusionner cette PR sur `main` redéploie le moteur (elle touche `src/`, `CLAUDE.md`,
section 7). Interrupteur éteint, la prod se comporte comme avant, mais c'est un déploiement.

## 1. Ce qui est fait

`src/api/cerveau.py`, `_ChatCerveau.complete` :
- sous `ORIENTIA_CERVEAU_RELANCE=1`, et seulement avec Mistral principal et Scaleway en secours, un appel muet
  (`FournisseurMuet`, aucun octet en 15 s, au début ou en cours d'écriture) ou lent (`FournisseurLent`) repart **une
  fois** chez Mistral, avec ce qui reste du délai que le pipeline a donné à l'appel ;
- la relance répond : la réponse est rendue, Scaleway n'est pas appelé, le tour ne colle pas ;
- la relance échoue (muet ou lent) : bascule chez Scaleway avec ce qui reste du délai, et le collant est posé, comme
  aujourd'hui (le reste du tour va chez Scaleway) ;
- une relance par appel, pas par tour : deux appels du même tour peuvent chacun être relancés une fois, tant que le
  tour ne colle pas ;
- panne franche (refus HTTP 401, 402, 403, 404, 410, 423, 429, 5xx, erreur réseau) : bascule tout de suite, sans
  relance, comme aujourd'hui ; une relance refusée de cette façon bascule appel par appel, sans coller ;
- dépassement de temps : ni relance ni bascule (P1), au premier essai comme à la relance ;
- interrupteur absent ou `0` : le code d'avant. Valeur inconnue : aucune relance, et `anomalie` dans `/health` (le
  canary rougit).

Autres fichiers :
- `src/api/v2.py` : la fabrique passe l'interrupteur au client ; la ligne du tour porte `relance` quand il y en a eu
  une (section 3) ; un avertissement au démarrage sur une valeur inconnue ;
- `src/api/garde_version.py` : quatrième réglage comparé à la prod au démarrage local, `ORIENTIA_CERVEAU_RELANCE` ;
- `/health` : la clé `relance` (valeur 1) n'apparaît dans le bloc `cerveau` qu'interrupteur allumé, sous Mistral
  principal avec secours. Éteint, le bloc a exactement les clés du `/health` réel de prod du 28/11 (vérifié par
  `test_r5_sante_eteinte_identique_a_la_prod_et_allumee_le_dit`).

`src/v2` n'est pas touché : `src_v2_sha` ne bouge pas. Le changement ne se voit qu'au commit servi et, allumé, à la clé
`relance` de `/health`.

## 2. Écarts relevés entre la conception, l'ordre et le code de `main`

Relus avant de coder, `main` à ef89ac81 :
- **Code** : aucun écart. `git diff b017ee24 ef89ac81 -- src tests` est vide ; les lignes citées par la conception
  sont celles d'aujourd'hui.
- **Défaut de l'interrupteur** : la conception proposait `1` par défaut (allumé). L'ordre demande éteint par défaut :
  `0`, retenu.
- **`/health`** : la conception proposait un bloc `relance` toujours présent. Pour que la prod reste strictement
  inchangée interrupteur éteint, la clé n'apparaît qu'allumé.
- **Périmètre** : la relance ne joue que sous Mistral principal. Sous Scaleway principal (plus servi depuis le 24/11),
  la valeur est ignorée (`ClientCerveau.relances` vaut 0).
- **Cas non tranché par la conception** : une relance refusée en HTTP (503 par exemple) bascule sans poser le collant,
  par la règle existante des pannes franches. Choix de ma main, à relire.

## 3. Le journal : une entrée par relance

Interrupteur allumé, chaque tour relancé porte dans sa ligne de journal (`route` `/v2/answer/stream`) :

```json
"relance": [{"perdu_s": 15.2, "motif": "FournisseurMuet", "secondes": 21.0, "issue": "repartie"}]
```

- `perdu_s` et `motif` : l'appel muet ou lent qui a provoqué la relance ;
- `secondes` : la relance elle-même ;
- `issue` : `repartie`, ou le motif de son échec (suivi de la bascule, visible dans `cerveau`).

Sans relance, la clé est absente : la ligne garde sa forme d'avant. Le champ `cerveau` du tour marque aussi l'appel
relancé (`"relance": true`).

Pour mesurer le gain réel après allumage : compter les `issue` `repartie` sur le total (c'est le taux que la
conception supposait à 75 %), et comparer la `latence_s` des tours relancés repartis à celle des tours basculés.

## 4. Ce que la relance ne règle pas

- **« Mistral repart-il ? » reste non établi.** Aucune relance réelle n'a été observée. Tant qu'aucun incident n'a eu
  lieu interrupteur allumé, le gain est une estimation (conception, section 1.5).
- **Les questions perdues ne bougent pas** (conception, section 1.4, supposé) : les 4 emballements du 01/12 restent
  coupés à 210 s ; les 3 coupés faute de temps restent incertains. C'est le sujet B826 (rédiger à temps).
- **Une relance ratée coûte** : au moins 15 s de plus pour juger un nouveau silence, 20 s actives pour une nouvelle
  lenteur, et un appel facturé sans cache. **Démenti le 03/12** : une lenteur peut n'être jugée que bien plus tard
  (83,7 s pour la relance du cas réel) ; c'est ce qui a privé le secours de son temps (section 7).
- **Le temps de la relance est pris au secours** : si la relance échoue, Scaleway reçoit moins de temps qu'aujourd'hui.
  Aucune garde « plus de secours sous une minute » (option 3 de la conception, non retenue). **Corrigé le 03/12** :
  réserve du secours de 89 s, section 7.
- **Les autres rôles** (filtre, embedding, et un éventuel chercheur, B829) n'ont ni relance ni bascule.

## 5. Tests

`tests/api/test_relance_cerveau.py`, 33 tests, faux SDK et horloge simulée, aucun réseau :
- relance qui repart, pour un muet et pour un lent ; une relance par appel, pas par tour ;
- relance qui échoue puis bascule et colle ; appel suivant du tour directement chez Scaleway ;
- relance refusée en 503 : bascule sans coller ;
- panne franche (503, 429, 401, réseau) : aucune relance ; dépassement : ni relance ni bascule, au premier essai et à
  la relance ; 400 : remonté tel quel ;
- limite de 210 s : chaque essai reçoit ce qui reste ; plus de temps, pas de relance ni de secours ; bout en bout par
  le pipeline à échéance de 210 s ;
- éteint : mêmes appels et même relevé qu'avant, client par défaut sans relance, `/health` aux clés de la prod réelle ;
- fabrique : l'interrupteur arrive au client (absent, 0, 1, valeur inconnue) ;
- journal : une entrée par relance, aucune clé sans relance ;
- un test par le vrai transport en flux de B685 : appel lent à 8,7 jetons par seconde, puis relance sur le corps réel
  de la sonde du 24/11.

**Témoins de sabotage** (`ORIENTIA_SABOTAGE_CERVEAU`, règle 9), joués dans les tests ci-dessus, chacun rougit le cas
protégé :
- `relance_absente` : l'interrupteur allumé ne relance pas, le tour bascule comme avant (rougit la relance qui repart,
  muet, lent, et par le vrai transport) ;
- `relance_sans_borne` : relance tant qu'il reste du temps, au lieu d'une fois (rougit la relance qui échoue puis
  bascule : Mistral est appelé trois fois et Scaleway jamais).

`tests/api/test_garde_version.py` : quatre réglages au lieu de trois ; relance allumée en local, la garde dit l'écart
avec la prod.

Garanties structurelles, sans levier, vérifiées autrement : la limite du délai (recalculé à chaque essai, vérifié à
l'horloge simulée) et l'interrupteur éteint (une branche du code, vérifiée par comparaison au comportement d'avant et
au `/health` réel de prod).

## 6. Allumer, revenir en arrière

- **Allumer** (sur go de Matteo, après la fusion) : `ORIENTIA_CERVEAU_RELANCE=1` sur Railway (le changement de variable
  redéploie le dernier commit de `main`), puis `/health` doit montrer `"relance": 1` dans `cerveau` ; ajouter la même
  ligne à `scripts/reglages_prod.env`.
- **Revenir en arrière** : supprimer la variable ou la mettre à `0` (un redéploiement, sans code), puis `/health` sans
  `relance` ; avec code, revert de la fusion.

## 7. Correction du 03/12 : relancer sur un silence seulement, et garder au secours de quoi écrire

Ordre 2026-12-03-1045 (Jarvis), décision de Matteo 16445 (éteindre maintenant, corriger avant de rallumer). Claudette 1,
03/12/2026. Aucun appel payant, aucune mise en prod, aucun allumage. Code de `main` relu à 986e24e8 (la prod du jour).

### 7.0 En bref, pour Matteo

Le premier vrai cas a montré le défaut : Mistral écrivait trop lentement, Claire l'a relancé, la relance a été lente
aussi, et quand elle est passée sur Scaleway il ne restait que 5 secondes. L'élève n'a eu que les fiches.

Deux changements :
- Claire ne relance plus Mistral quand il est **lent**, seulement quand il se **tait**. Un silence se voit en 15 s ; une
  lenteur peut mettre plus d'une minute à se voir.
- Elle ne relance que s'il restera ensuite au moins **89 secondes** à Scaleway, le temps qu'il lui faut pour écrire une
  réponse dans 9 cas sur 10 (mesuré sur le 01/12). La relance ne reçoit que ce qui dépasse ces 89 s.

Sur le cas du 03/12, Claire n'aurait pas relancé, et Scaleway aurait eu 89 s au lieu de 5. Sur les 22 bascules du
01/12, 14 auraient été relancées (des silences), aucune des 6 lenteurs.

Toujours derrière l'interrupteur, **éteint**. Fusionner redéploie le moteur, sans rien changer pour les élèves tant que
l'interrupteur reste éteint. C'est toi qui décides de le rallumer.

### 7.1 Le cas réel, relu

Pièces : `<CLAIRIERE_REF>/controle-trace-2026-12-03/journal_controle.txt` (ligne du tour, 09:21:43Z, requête
`fumee-c797a6621f294adbbd534085`) et `controle_trace.json`. Question de contrôle posée par Jarvis vers 10h35 Paris,
relance allumée.

| appel | fournisseur | durée | issue | mesure du flux |
|---|---|---|---|---|
| 1 | Mistral | 4,55 s | recherche | premier octet 1,23 s |
| 2 | Mistral | 3,08 s | recherche | premier octet 2,08 s |
| 3 | Mistral | 36,24 s | recherche | 6 862 jetons |
| 4 | Mistral | 75,61 s | `FournisseurLent` | plus petite fenêtre active 1 135 car. (seuil 1 548), fenêtre réelle 6 290 (seuil 2 322) |
| 5 | Mistral, relance | 83,66 s | `FournisseurLent` | fenêtre active 1 508 car., fenêtre réelle 8 667 |
| 6 | Scaleway, secours | 5,46 s | `ReadTimeout` | premier octet 0,96 s |

Tour : 211,6 s, `secours` « fiches ». Ligne `relance` : `perdu_s` 75,61, motif `FournisseurLent`, `secondes` 83,66,
issue `FournisseurLent`.

**La lecture de Jarvis est juste**, point par point :
- les deux lenteurs ont été jugées par la fenêtre de temps ACTIF (20 s actives sous 1 548 caractères), pas par le
  plancher réel, resté au-dessus de son seuil ; un appel qui écrit d'abord vite puis ralentit n'est jugé qu'une fenêtre
  après le ralentissement, d'où 75,6 s et 83,7 s ;
- la conception (section 1.4, rejeu) comptait une relance ratée à « au moins 15 s », le silence qui la juge : vrai pour
  un muet, faux pour un lent ;
- sans relance, Scaleway aurait reçu 83,66 + 5,46 = 89,12 s (le délai de chaque appel est ce qui reste du tour :
  `timeout_appel_ms` = max(120 s, échéance) = 210 s, `src/v2/pipeline.py` l. 333 et 355) ;
- Scaleway répondait : premier octet en 0,96 s, coupé faute de temps, pas en panne ;
- un seul cas.

Ce que le cas n'établit pas : que Scaleway aurait écrit sa réponse en 89 s (sa rédaction p90 est de 88,7 s, ci-dessous).

### 7.2 La règle

`src/api/cerveau.py`, `ClientCerveau.relance_permise`, interrupteur `ORIENTIA_CERVEAU_RELANCE=1` (inchangé) :
1. **Silence seulement.** Seul un `FournisseurMuet` (aucun octet en 15 s, au début ou en cours d'écriture) peut être
   relancé. Un `FournisseurLent` bascule tout de suite chez Scaleway et pose le collant, exactement comme interrupteur
   éteint.
2. **Réserve du secours.** Au moment de la panne, soit `reste` le délai restant de l'appel. La relance n'a lieu que si
   `reste - réserve - marge >= 15 s`, et elle reçoit ce budget comme délai, pas plus.
   - réserve `RESERVE_SECOURS_S` = **89 s** : p90 de la durée d'une rédaction aboutie chez Scaleway (raison de fin
     `stop`), 88,7 s sur 15 appels du journal du 01/12, arrondi à la seconde ;
   - marge = `SILENCE_S` = 15 s : le transport en flux ne contrôle le délai total qu'à l'arrivée d'un paquet, et chaque
     lecture attend jusqu'à 15 s (`flux_scaleway.TransportFlux.handle_request`, même transport sous Mistral). Un appel
     peut donc finir jusqu'à 15 s après son délai ; mesuré par `test_plafond_flux_reel_depasse_de_moins_d_un_silence`
     (coupé à 74,4 s pour un délai de 60 s) ;
   - minimum de 15 s pour la relance : le temps de juger un nouveau silence.
   Seuil qui en découle : relance seulement s'il reste au moins **119 s** au moment du silence.
3. **Relance coupée par son délai** : c'est notre plafond, pas l'échéance du tour ; elle bascule chez Scaleway et pose
   le collant (motif `ReadTimeout`). Le premier essai, lui, garde la règle P1 : un dépassement ne bascule pas.

Garantie : ratée de n'importe quelle façon (muette, lente, coupée par son délai), la relance laisse au secours au moins
la réserve. Sans `timeout_ms` (aucune échéance, bancs seulement), ni réserve ni plafond.

Choix de ma main, à relire :
- la réserve vaut pour tout appel, recherche comme rédaction : après une recherche, il reste de toute façon une
  rédaction à faire ;
- la relance coupée par son plafond rebascule chez Scaleway, au risque d'y rejouer un emballement (P1 l'interdit pour
  l'échéance du tour) ; si c'en était un, Scaleway est coupé à l'échéance, comme sans relance, avec un appel facturé
  en plus.

`/health`, interrupteur allumé : `relance` = 1 et `relance_reserve_s` = 89 dans le bloc `cerveau`. Éteint : inchangé
(aucune des deux clés). Le canary tolère les clés en plus (`scripts/prod/canary_health.py`, `ecarts_cerveau`).

### 7.3 Ce que la règle aurait donné

Rejeu sur le papier, hors ligne : `rejeu_regle_reserve.py`, sortie `rejeu_regle_reserve_sortie.txt` (même dossier).
Délai restant à la panne donné en fourchette (le journal reporte le temps des outils en bloc, environ 1 s par tour) ;
aucune décision ne change d'une borne à l'autre.

Le 01/12, 22 bascules :

| rang | panne | restant à la panne | règle corrigée | secours si la relance rate | secours le 01/12 (mesuré) | issue le 01/12 |
|---|---|---|---|---|---|---|
| 3 | muet en écrivant | 164 à 166 s | relancé, 60 s | 89 s au moins | 165 s | coupé, fiches |
| 11 | muet, aucun octet | 192 à 194 s | relancé, 88 s | 89 s au moins | 111 s | réponse |
| 12 | muet en écrivant | 88 à 96 s | pas de relance | 88 à 96 s | 89 s | coupé, vide |
| 14 | lent | 141 à 143 s | pas de relance | 141 à 143 s | 142 s | coupé, vide |
| 17 | muet en écrivant | 161 à 162 s | relancé, 57 s | 89 s au moins | 162 s | coupé, fiches |
| 20 | lent | 171 à 173 s | pas de relance | 171 à 173 s | 159 s | réponse |
| 21 | lent | 182 à 183 s | pas de relance | 182 à 183 s | 183 s | coupé, vide |
| 24 | muet, aucun octet | 188 à 189 s | relancé, 84 s | 89 s au moins | 18 s | réponse |
| 28 | muet, aucun octet | 182 à 185 s | relancé, 78 s | 89 s au moins | 12 s | réponse |
| 29 | muet, aucun octet | 179 à 181 s | relancé, 75 s | 89 s au moins | 76 s | réponse |
| 30 | muet, aucun octet | 176 à 179 s | relancé, 72 s | 89 s au moins | 21 s | réponse |
| 33 | muet, aucun octet | 179 à 181 s | relancé, 75 s | 89 s au moins | 138 s | réponse |
| 38 | muet en écrivant | 86 à 87 s | pas de relance | 86 à 87 s | 57 s | réponse |
| 42 | muet, aucun octet | 191 à 194 s | relancé, 87 s | 89 s au moins | 168 s | réponse |
| 46 | muet, aucun octet | 137 à 139 s | relancé, 33 s | 89 s au moins | 91 s | réponse |
| 50 | muet, aucun octet | 187 à 188 s | relancé, 83 s | 89 s au moins | 22 s | réponse |
| 51 | muet, aucun octet | 194 s | relancé, 90 s | 89 s au moins | 195 s | coupé, vide |
| 59 | lent | 104 à 106 s | pas de relance | 104 à 106 s | 85 s | réponse |
| 63 | muet, aucun octet | 122 à 123 s | relancé, 18 s | 89 s au moins | 14 s | réponse |
| 67 | muet en écrivant | 160 à 161 s | relancé, 56 s | 89 s au moins | 26 s | réponse |
| 68 | lent | 51 s | pas de relance | 51 s | 51 s | coupé, fiches |
| 69 | lent | 111 à 113 s | pas de relance | 111 à 113 s | 43 s | réponse |

(« relancé, N s » : le délai donné à la relance, borne basse. « 89 s au moins » : la garantie ; une relance muette dès
son début laisse son reste moins 15 s, par exemple 149 à 151 s au rang 3.)

Bilan : 14 relancés sur 22 (les 11 silences sans aucun octet, 3 des 5 silences en cours d'écriture), 8 non relancés
(les 6 lenteurs, et 2 silences tardifs, rangs 12 et 38, sous le seuil de 119 s). Les 8 non relancés se passent
exactement comme le 01/12 : la règle ne change rien quand elle ne relance pas. Sous la règle de #384, les 22 étaient
relancés, avec tout le délai restant.

Le 03/12 : panne lente, donc pas de relance ; même muette, 89,12 s restants sont sous le seuil de 119 s, pas de relance
non plus. Scaleway aurait reçu 89,1 s au lieu de 5,5 s.

Ce que ce rejeu n'établit pas :
- que les relances auraient réussi (toujours non établi, section 4) ; la règle borne ce qu'un échec coûte, elle ne
  rend pas la réussite plus probable ;
- qu'une rédaction chez Scaleway tienne dans 89 s : 2 rédactions sur 15 le 01/12 duraient plus (90,9 et 92,3 s) ; et
  quinze appels d'une seule journée, c'est peu, la réserve est à recalculer quand le journal en aura davantage.

### 7.4 Tests

`tests/api/test_relance_cerveau.py`, 50 tests, faux SDK et horloge simulée, plus le vrai transport en flux de B685 :
- C1 : lent avec tout le temps devant lui, aucune relance ; muet, une relance ; vrai transport à 8,7 jetons par
  seconde, aucune relance ;
- C2 : seuil à la milliseconde (119 s : relance de 15 s ; une milliseconde de moins : aucune) ; réserve insuffisante,
  aucune relance et le secours reçoit tout le reste ; relance lente jugée au bout de son délai, le secours garde
  89 s ; relance coupée par son délai, bascule et collant ; premier essai en dépassement, toujours P1 ; la marge du
  transport mesurée (coupé moins de 15 s après son délai) ; bout en bout par le vrai transport, relance coupée après
  son délai, le secours garde au moins la réserve ;
- C3 : le cas du 03/12 rejoué avec les durées du journal (75,61 s lent dans un délai de 164,73 s) : une seule demande à
  Mistral, 89,12 s au secours ; le même moment en silence, pas de relance non plus ;
- les tests de #384 qui décrivaient la règle d'avant (lent relancé, relance qui reçoit tout le reste, relance en
  dépassement qui remonte) sont réécrits pour la nouvelle règle, et la forme d'avant reste jouée sous levier.

**Témoins de sabotage** (`ORIENTIA_SABOTAGE_CERVEAU`), chacun joué dans les tests qu'il doit rougir :
- `relance_sur_lenteur` : un lent est relancé (C1 rougit, faux SDK et vrai transport) ;
- `reserve_ignoree` : la relance reçoit tout le reste, sans condition ni plafond (C2 rougit : le secours n'a plus que
  5 s, ou n'est jamais appelé) ;
- `relance_d_avant` : les deux, la règle de #384. Sous ce levier, le test du 03/12 rend **exactement** les chiffres du
  journal : 5,46 s au secours, et la même ligne `relance` (75,61 s, `FournisseurLent`, 83,66 s, `FournisseurLent`).

`tests/api/test_garde_version.py` : la prod du jour (relance éteinte, `/health` relu le 03/12 à 09:53Z,
`tests/fixtures/health_prod_v2_2026-12-03-eteinte.json`) ; défaut local, trois écarts, et aucun sur la relance ; relance
allumée en local, un écart ; témoin : les réglages d'avant cette PR (ligne `ORIENTIA_CERVEAU_RELANCE=1` de #386)
rougissent contre la prod éteinte et passent contre celle de 08:57Z, allumée.

`scripts/reglages_prod.env` : la ligne `ORIENTIA_CERVEAU_RELANCE=1` (écrite par #386, vraie de 08h41 à 10h43) est
retirée ; un commentaire dit quand la remettre.

### 7.5 Rallumer, revenir en arrière

- **Rallumer** (décision de Matteo, après la fusion) : comme en section 6, `ORIENTIA_CERVEAU_RELANCE=1` sur Railway, puis
  `/health` doit montrer `"relance": 1` et `"relance_reserve_s": 89.0` dans `cerveau` (la seconde clé est le témoin que
  c'est la règle corrigée qui tourne, pas celle de #384) ; remettre la ligne dans `scripts/reglages_prod.env`.
- **Mesurer** : dans la ligne `relance` du journal, `issue` `repartie` sur le total, et pour chaque relance ratée, le
  temps laissé au secours (champ `cerveau`, entrée `secours`). Une entrée `relance` au motif `FournisseurLent` ne doit
  plus jamais apparaître.
- **Revenir en arrière** : interrupteur à `0`, sans code ; avec code, revert de la fusion.

