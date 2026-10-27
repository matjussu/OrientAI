# B174 : garde de rendu, mesure du 27/10/2026

Ordre 2026-10-27-1515 (Jarvis), décision de Matteo 13649-13651 (chantier vitesse clos, B174 et B172 gardés).
Code : `src/api/garde_rendu.py`, appelé par `flux` (`src/api/v2.py`) avant toute trame qui lit le texte ou la trace.
Tests : `tests/api/test_garde_rendu.py`. Mesure rejouable : `mesure_b174.py`, sortie `mesure_b174.json`.

## 1. Règle

Le texte du modèle ne part pas à l'élève quand :
- il contient une balise de raisonnement (`<think>` ou `</think>`, casse et espaces indifférents) : motif `raisonnement` ;
- il contient plus d'un en-tête « Sources : » (seul ou en tête d'une ligne de liste, gras compris) : motif
  `sources_du_modele`.

Il est alors remplacé en entier par le secours du code, construit comme celui de l'échéance (`_secours` de
`src/v2/pipeline.py`) : les fiches lues dans le tour (au plus 8), chaque chiffre avec son libellé et son année, sinon la
phrase fixe. La trace suit : `secours` = `fiches` ou `vide`, formations désignées par la garde, chiffres revérifiés sur le
texte servi, `garde_rendu` = motif, secours d'avant et taille retirée (journal du tour, champ `garde_rendu`).

Hors de `src/v2` : `src_v2_sha` inchangé, aucune version ni recette nouvelle.

## 2. Pourquoi remplacer tout le texte, et pas couper avant la balise

Sur V-SAN-11.1 (banc v2q du 27/10), la partie après « </think> » affirme que la LAS maths de Nancy n'existe pas et
conseille d'abandonner la médecine ; la partie d'avant dit le contraire, et la base C porte à Nancy une LAS de la mention
Mathématiques et informatique appliquées aux sciences humaines et sociales (`psup:26957`, type `las`, université de
Lorraine), lue dans ce tour même. Le texte écrit après la balise n'est pas
plus sûr que celui d'avant. Sur V-INF-10.1, la partie après la balise semblait correcte, mais le tour est classé erreur
de fait (`classement_p2.json` : attributions sans aucun outil lancé dans le tour) : le perdre ne coûte pas une réponse
juste. Le RAPPORT du banc (section 6, point 2) demandait déjà : « ne jamais servir un texte qui contient </think> ».

## 3. Un seul en-tête « Sources » = le bloc du code

Le code écrit au plus un bloc « Sources » par réponse, en fin de texte (fusion R3 du lot « rendu propre », 12/10,
`src/v2/verificateur.py`). Mesure sur les réponses servies par les bancs d'octobre : voir section 4. Plus d'un en-tête
n'apparaît que sur V-SAN-11.1 (8 en-têtes, écrits par le modèle, liens inventés « https://www.parcoursup.fr/... »,
« pélèvementsup.fr », relevés datés de 2027) et sur G5-09 de la v2f (01/10, deux blocs du code, avant la fusion R3).
Un bloc du modèle qui serait le SEUL bloc du texte n'est pas arrêté : non observé dans le corpus, non couvert (limite 3).

## 4. Mesure

Corpus : 2 336 réponses, 51 fichiers `results/multiversion/2026-10-*` de main 8788143e, plus les deux fichiers du banc
v2q lus en lecture seule dans `origin/docs/vitesse-lot2-cloture` (a7e8dd94, PR #292) : `v2q__vertical.jsonl` (sha256
`71eb174e3068`) et `v2p__vertical.jsonl` (`6304d8992553`). Noms des formations lus dans la base C locale.

| motif | réponses |
|---|---|
| aucun | 2 332 |
| raisonnement | 3 |
| sources_du_modele | 1 |

| réponse | motif | secours d'avant | servi par la garde | chiffres servis, adossés / non adossés |
|---|---|---|---|---|
| v2q V-INF-10.1 | raisonnement | aucun | vide (aucune fiche lue dans le tour) | 0 / 0 |
| v2q V-INF-14.1 | raisonnement | aucun | vide | 0 / 0 |
| v2q V-SAN-11.1 | raisonnement | brouillon | fiches : `psup:26957`, `psup:43039` | 60 / 0 |
| v2f G5-09 (01/10) | sources_du_modele | aucun | fiches : `psup:4345` | 5 / 0 |

Rejeu du 27/10 au soir, après la phrase décidée par Matteo (13669) et la fusion de #292 : 2 366 réponses (56
fichiers, l'éclaireur v2q en plus), les mêmes 4 arrêts et eux seuls ; `mesure_b174.json` est la sortie de ce rejeu.

Les 3 cas du banc v2q, et eux seuls parmi les réponses à balise, sont arrêtés ; aucune réponse de la v2p (prod depuis
le 26/10) ne déclenche la garde. Texte servi de chaque cas : `mesure_b174.json`, champ `texte_servi`.

Témoin rouge (règle 9) : `ORIENTIA_SABOTAGE_PROD=garde_rendu_absente`, le texte à balise part tel quel par la route
(`test_route_ne_sert_jamais_le_raisonnement`, deux branches, 27/10 : 222 tests de `tests/api` verts).

## 5. Limites

1. **Les bancs ne passent pas par la route** : le lanceur (`src/eval/multiversion`) lit la réponse du pipeline. La garde
   protège ce que l'élève reçoit, pas ce que mesure un banc ; un banc continue de voir et de compter les balises.
2. **La mémoire de la conversation garde le texte du modèle** (`src/v2/pipeline.py`, `etat.historique`) : au tour
   suivant, le modèle relit son propre raisonnement, l'élève ne l'a pas vu. Corriger demande de toucher `src/v2`
   (nouvelle version) : proposé au BACKLOG.
3. Un bloc « Sources » écrit par le modèle, seul dans le texte, n'est pas distingué de celui du code.
4. **Formulation décidée par Matteo (13669, 27/10)** : « Désolée, je n'ai pas réussi à finaliser ma réponse. Tu peux
   reposer ta question ? » ; avec des fiches lues, la liste du code s'insère entre les deux phrases.
5. La v2p n'a jamais servi de balise (0 sur ses bancs et sa recette) : en prod, la garde est un filet, son effet mesuré
   aujourd'hui est nul sur la version servie.
