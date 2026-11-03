# Règle de l'essai d'autres modèles sur le prototype A

Ordre 2026-11-02-1825, Claudette 2, 02/11/2026. Écrite avant tout appel du banc. **Lancement sur go de Jarvis seulement**,
après que Matteo a vu le coût. Rien en prod, aucune variable Railway, PR #306 en brouillon.

## 1. La question

Matteo (14069, 14073) : un autre modèle peut-il donner des réponses aussi bonnes que la version actuelle, beaucoup plus
vite ? Depuis septembre, GLM n'a été comparé qu'à lui-même.

## 2. Ce que la sonde a établi (coût : 0,12 USD au tarif le plus haut lu)

`docs/un_coup/modeles/sondes/sonde_modeles.json` et `sonde_modeles_2.json`, 02/11, point d'accès UE. Plan et rédaction réels
de V-INF-01.0, **un seul passage par réglage** : des ordres de grandeur, pas des mesures de banc. Phrase de périmètre du prompt
remplacée dans la sonde.

| | mistral-large-4 | zai-glm-5-3-flash |
|---|---|---|
| Prix par million, doc Mistral lue le 02/11 (entrée ; cache ; sortie) | 0,7 ; 0,07 ; 2,1 | 0,15 ; 0,03 ; 0,5 |
| Statut | Public Preview, sortie du 06/10 | sortie du 22/10 |
| Réglages acceptés (mesuré) | low, medium, high ; none et max refusés (400) | low, high, max ; none et medium refusés (400) |
| Réflexion par défaut | oui | oui, et longue : plus de 4 000 jetons sur une rédaction, coupée à 82,7 s |
| Diffuse | oui (`delta.content` : blocs `thinking`, puis texte) | oui (même forme, appels d'outils en fragments) |
| Cache | vu sur le plan repassé (7 680 jetons sur 8 069) | 0 vu en 3 passages du même plan |

**Contradiction non résolue sur le prix de Large 4** : une capture tierce du 22/10 (usagepricing.com) donne 1,36 ; 0,14 ; 4,18,
après la fin d'une promotion de lancement. La doc de Mistral, lue le 02/11, donne 0,7 ; 0,07 ; 2,1. Seule la facture tranchera.
Le coût est donc chiffré aux deux prix et la garde compte Large 4 deux fois.

**Réglage de réflexion sur la même rédaction et le même plan de V-INF-01.0**

| Appel | Réglage | Durée | Premier texte | Jetons de réflexion | Recherches du plan, ou issue de la rédaction |
|---|---|---|---|---|---|
| Plan Large 4 | high | 15,0 s | | 1 521 | profil, 2 formations, 2 procédures |
| Plan Large 4 | low | 3,3 s | | 158 | profil, 2 formations : **procédure sautée** |
| Rédaction Large 4, outils permis | high | 8,7 s | aucun | 607 | demande 3 recherches de plus |
| Rédaction Large 4, sans outils déclarés | high, medium, low | 7,0 ; 9,6 ; 3,7 s | aucun | 649 ; 553 ; 210 | **appelle des outils quand même** (avec la consigne normale) |
| Dernier appel Large 4, consigne de fin | high | 40,6 s | 38,7 s | 2 420 | texte rendu (2 130 caractères) |
| Plan Flash | high | 15,7 s | | 96 | profil, 2 formations : **procédure sautée** |
| Plan Flash | low | 11,3 s | | 7 | profil, 2 formations : **procédure sautée** |
| Plan Flash | défaut | 34,0 s | | 2 325 | profil, 2 formations, procédure, masters |
| Rédaction Flash | high | 10,3 s | 5,6 s | 557 | texte rendu |
| Rédaction Flash | low | 6,7 s | 1,2 s | **0** | texte rendu |
| Rédaction Flash | défaut | 82,7 s, coupée | aucun | 4 000 | **rien d'écrit** |

Ce que j'en retire :
- **Flash en low est A2 sous un autre nom** : 0 jeton de réflexion, et Matteo a écarté A sans réflexion (14049). Par défaut, il
  n'écrit rien en 82 s. `high` est le seul réglage qui réfléchit sans durer.
- **Large 4 ne peut pas être testé sans réflexion.** En high, la somme de ses appels sur V-INF-01.0 fait environ 64 s, soit le
  temps de la prod (60,8 s en médiane) : je m'attends à ce qu'il ne soit pas beaucoup plus rapide. Non mesuré sur un tour réel.
  La rapidité de l'essai à la main de Matteo (3 s au premier mot) ne se retrouve pas ici : avec outils et réflexion, ce n'est pas le
  même usage, et je ne sais pas quel réglage son interface employait.

## 3. Les bras

Prompt v10 inchangé, service v2t aux empreintes vérifiées (`src_v2_sha` f9853139b994, prompt `8c50fd5d2442`, base
`2e86c1b31161`, corpus `feb4fb4806ed`), date figée au 2026-10-13, filtre et embedding chez Mistral, échéance de 120 s : tout
comme l'éclaireur A. Chemin A identique : plan, le code cherche et lit, rédaction, une relance au plus, aucune réécriture.

| Bras | Plan | Rédaction | Origine |
|---|---|---|---|
| `l4` | Large 4, high | Large 4, high | demandé par l'ordre ; high : réglage recommandé par la doc pour la qualité |
| `f` | Flash, high | Flash, high | demandé par l'ordre |
| `m` | GLM 5.3 chez Scaleway, réglage de la prod | Flash, high | **ma proposition, à trancher** |

**Référence, déjà jouée, non rejouée, coût nul** : `prod` et `a1` de l'éclaireur A (`results/un_coup/2026-11-02_eclaireur_a/`).
- `prod` est le niveau de qualité que Matteo a jugé meilleur ;
- `a1` est le même chemin A et la même consigne avec GLM 5.3 : **entre `a1` et ces bras, seul le modèle change.** C'est ce qui
  sépare l'effet du modèle de celui de l'architecture.

**Pourquoi proposer `m`** : le plan décide de ce que la rédaction aura. Flash high a sauté la recherche de procédure à la sonde
(un seul passage). Si `f` déçoit, on ne saurait pas dire si c'est son plan ou son écriture. `m` isole l'écriture de Flash derrière
un plan éprouvé (0 recherche sautée sur 24 tours, 9,8 s en médiane en A2). C'est aussi, sur le papier, le montage le plus rapide
qui réfléchit encore : environ 20 s. Coût : 0,38 USD. Sans `m` : `--bras l4,f`.

**Choix sur la phrase de l'identifiant : gardée.** Elle est dans `a1` et `a2` : l'enlever ajouterait une différence avec `a1`, la
référence directe. Elle sépare de la prod, qui ne l'a pas : limite déjà connue, et elle aide le filtre B à contrôler davantage.

**Choix sur l'échéance : 120 s**, comme la référence, et non les 210 s en cours de passage en prod. Un tour au-delà de 120 s ne
répond de toute façon pas à « beaucoup plus vite ».

**Aucun secours sur Large 4 et Flash** : une panne se voit. Silence toléré de 60 s (premier octet de Flash jusqu'à 11,6 s à la
sonde, les 15 s de la prod couperaient de justesse).

## 4. Déroulement, coût, arrêts

- 36 tours en série, mêmes 12 questions que l'éclaireur A, ordre des bras tourné d'un cran à chaque question.
- Commande, après `free` :
  ```
  cd ~/projets/OrientIA-wt-uncoup && .venv/bin/python -m src.un_coup.eclaireur_modeles --tag 2026-11-02_modeles
  ```
- **Estimation** : volumes mesurés à l'éclaireur A, aux prix ci-dessus.

| Bras | Base du volume | Prix doc | Prix le plus haut lu |
|---|---|---|---|
| `l4` | volume de `a1` : 330 086 entrée, 108 028 sortie | 0,46 USD | 0,90 USD |
| `f` | volume de `a2` à `a1`, Flash | 0,06 à 0,10 USD | 0,06 à 0,10 USD |
| `m` | plan de `a2` à Scaleway (0,35), rédaction Flash (0,03) | 0,38 USD | 0,38 USD |
| Filtre et embedding, 36 tours | relevé de l'éclaireur A | 0,01 USD | 0,01 USD |
| **Total** | | **environ 0,95 USD** | **environ 1,40 USD** |

- **Plafond proposé : 2,50 USD**, en coût de garde, où Large 4 compte deux fois. Avant chaque tour : dépense + tour le plus cher
  vu (au moins 0,40 USD) doit tenir sous le plafond. Chez Mistral, au plus 1 USD environ d'après cette estimation.
- **Sonde déjà dépensée, hors plafond** : 0,12 USD au tarif le plus haut.
- **Arrêts automatiques** :
  1. artefacts après le premier tour de **chaque** bras (règle 13779) : réponse, texte avant désignation, valeurs, ids rendus,
     messages de l'élève, appels appariés avec jetons et fournisseur, coût, trace `un_coup`, rôle de chaque appel, premier mot
     si le dernier appel est en flux. L'arrêt coûte au plus 3 tours ;
  2. deux tours en panne ;
  3. le plafond ;
  4. **tout refus de Mistral (401, 402, 403)**, au tour même, y compris un refus d'embedding qui ne ferait pas échouer le tour.

**Le plafond de dépense de Mistral (risque pour la prod).** Le plafond mensuel vaut pour **tout le workspace**
(`docs/prod/CONCEPTION-alerte-402.md`, 29/10 : tous les appels refusés en 402). Le filtre de la prod y passe : un 402 fait
échouer les tours des élèves. **Je ne sais pas lire ce qu'il reste** : je ne connais aucune route d'API qui le donne (non cherché plus loin que la doc lue), et je
n'ai pas vérifié que le plafond a repris à zéro le 1er novembre. **Demande : que Matteo regarde la console Mistral avant le go.**
Il faut une marge de plus de 1 USD. L'arrêt 4 limite le dégât mais ne l'empêche pas, puisqu'il arrive après le refus.

## 5. Ce qui est mesuré

Par bras : durée (médiane, 1 sur 10), **premier mot réel** (début de l'appel qui écrit le texte final + son premier texte, dans
le flux réel du modèle ; aujourd'hui rien ne le diffuse à l'élève, B110), coût facturé, jetons (entrée, cache, sortie, réflexion),
appels, recherches sautées, recherche de procédure présente ou non, relances, lectures d'office, échéances, pannes. Filtre B
hors ligne (variante b2, `filtre.py` `7cab29fe8151`, `filtre_b.py` `2abf861d805b`), après la lecture figée.

**Lecture** : grille de qualité `docs/un_coup/modeles/GRILLE-qualite.md`, écrite avant le banc. Elle note ce que Matteo a noté
(croise-t-elle, tranche-t-elle, se trompe-t-elle), à l'aveugle, **et à la même profondeur sur les 5 bras**, ce qui manquait à ma
lecture précédente.

**Pour Matteo** : un fichier JSON simple avec les réponses telles que l'élève les voit, pour la page de Jarvis.

## 6. Points durs, écrits avant le banc

Un bras **répond oui à la question** si, sur ses 12 tours, tout cela tient :
1. durée médiane d'au plus 30,4 s (la moitié de la prod de la référence, 60,8 s) ; même seuil que l'éclaireur A ;
2. 0 échéance, 0 réponse de secours ;
3. 0 recherche sautée ;
4. pas plus de paires chiffre-formation fausses que la prod au filtre B ;
5. 0 affirmation fausse sous une citation qui ne la porte pas (le défaut de V-SAN-20 et V-INF-17 en A2) ;
6. à la lecture à l'aveugle, sur les 10 questions où la prod n'est pas en secours : au plus 2 notées moins bonnes que la prod, et
   aucune sur V-SAN-03 et V-SAN-07, celles que Matteo a citées.

**Ces points ne décident pas à la place de Matteo.** Son propre avis a contredit ma lecture la dernière fois, et c'est le sien qui
a compté : un bras qui passe va à sa lecture, un bras qui échoue aussi, avec le point d'échec écrit.

Aucun résultat n'est une décision de prod.

## 7. Ce que ce banc n'établira pas

- **Fournisseur et heure différents de la référence** : Mistral ici, Scaleway là, et pas le même moment. La référence a été jouée
  le 02/11 de 15h16 à 16h03, avec un crash de la machine au milieu. L'écart de vitesse mêle donc modèle, fournisseur et heure.
- **Une passe, 12 questions, tours d'ouverture** : un écart d'une ou deux réponses n'est pas un effet établi.
- **Le prompt v10 a été écrit et réglé pour GLM** : un autre modèle peut y perdre sans que le modèle soit en cause.
- **Un seul lecteur** : l'aveugle réduit le biais, il ne le retire pas. Pas de juge indépendant dans cet ordre.
- **Un seul réglage par modèle** : si Large 4 high est bon mais lent, le banc ne dira rien de medium.
- **Le coût réel** : seule la facture dira le prix de Large 4 et ce que le cache remise.
