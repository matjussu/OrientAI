# Lot 2 : relancer Mistral une fois avant de basculer sur Scaleway

Ordre 2026-12-03-0027 (Jarvis), décision de Matteo 16379 (relancer une fois avant de basculer : oui), go pour coder
16401 (03/12). Claudette 2, 03/12/2026. Option 1 de la conception (`CONCEPTION.md`, même dossier, sections 1.4 et 1.6).
Aucune mise en prod, aucun allumage, aucun appel payant.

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
  lenteur, et un appel facturé sans cache.
- **Le temps de la relance est pris au secours** : si la relance échoue, Scaleway reçoit moins de temps qu'aujourd'hui.
  Aucune garde « plus de secours sous une minute » (option 3 de la conception, non retenue).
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
