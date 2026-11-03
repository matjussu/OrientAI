# Règle de l'éclaireur du prototype A (« un appel décide, le code cherche, un appel rédige »)

Ordre 2026-11-02-1500, Claudette 2, 02/11/2026. Écrite avant tout appel payant. **Lancement sur go de Jarvis seulement**
(go de Matteo 14009 et 14012 pour le prototype, plafond 6 USD).

## 1. La question

Peut-on rendre Claire 3 à 4 fois plus rapide et moins chère sans perdre la justesse ? Étude du 02/11
(`_orientai-ref/seance-moteur-2026-11-02/ETUDE-architecture.md`) : la rédaction sans réflexion a un plafond de 11 s par
tour (39 s aujourd'hui chez Scaleway), avec un premier mot vers 5 s. Sa justesse n'est pas établie. L'éclaireur la
regarde sur 12 questions avant tout banc.

## 2. Ce qui tourne

- **Code** : branche `feat/archi-un-coup`, depuis origin/main 4a71b4aa. Le commit lancé est inscrit dans `runs.jsonl`
  à la fin du passage.
- **Service** : celui de la prod v2t, construit par `src/api/v2.py`, `demarrer()`. Les empreintes sont vérifiées au
  démarrage, et le lanceur refuse tout écart :
  - `src_v2_sha` f9853139b994 ;
  - prompt v10 `8c50fd5d2442` ;
  - base `2e86c1b31161` (`data/embeddings/base_c_20261030_v2t/`) ;
  - corpus `feb4fb4806ed`.
- **Cerveau** : glm-5.3 chez Scaleway (`ORIENTIA_CERVEAU=scaleway`), Mistral en secours appel par appel, comme en prod.
  La correction B153 est comprise : un secours chez Mistral retire `reasoning_effort: "none"`. Le filtre et l'embedding
  restent chez Mistral, comme en prod.
- **Date figée** : 2026-10-13, celle du rejeu du fil rouge du 02/11.
- **Aucun levier de test** : le lanceur refuse de démarrer si un `ORIENTIA_SABOTAGE_*` est posé.
- **Rien en prod** : aucune variable Railway, aucun déploiement.

## 3. Les trois bras

Les trois bras sont construits sur le même pipeline (`fabriquer()`), donc avec le même client, les mêmes outils, le
même filtre, le même prompt et la même échéance.

| Bras | Conduite du cerveau |
|---|---|
| `prod` | La v2t telle qu'elle est servie : boucle d'outils, vérificateur, réécriture, lecture d'office M5. |
| `a1` | Prototype A (`src/un_coup/pipeline.py`) : plan, puis le code exécute les recherches et lit les fiches, puis la rédaction **avec** réflexion. |
| `a2` | Le même, avec la rédaction **sans** réflexion (`reasoning_effort: "none"`, 0 jeton de réflexion chez Scaleway, sonde du 26/10). |

Le chemin A, dans les deux bras :

1. **Le plan.** C'est le premier appel, avec les outils et la note du plan, et avec la réflexion de la prod.
   - Pourquoi garder la réflexion : à la sonde du 26/10, « none » au premier appel a sauté la recherche de procédure
     2 fois sur 2 où le réglage par défaut la demandait.
   - Gain perdu : environ 2 à 3 s, soit 4,1 à 5,8 s par défaut contre 1,2 à 3,2 s en « none » (même sonde).
2. **Le code exécute tout le plan.** C'est le même traitement que la boucle de la prod (équivalence testée), y compris
   le plafond de 6 recherches.
3. **Le code lit d'office**, réglé sur le test d'accès du 02/11 (`docs/un_coup/acces/acces.txt`) :
   - les candidats au meilleur score d'un `trouver_formation`, s'ils sont 5 au plus ;
   - les résultats d'une liste de 3 au plus ;
   - en détail si l'élève parle de coût, de budget ou d'alternance ;
   - au plus 10 fiches par série.
4. **La rédaction.** Elle a le droit à une seule série de recherches ou de lectures de plus ; après elle, un dernier
   appel rédige sans outils.
5. **Aucune réécriture.** Le brouillon est contrôlé pour la trace, puis rendu par le même `_fin` que la prod :
   citations, sources, désignation, aide.

**Textes exacts ajoutés par A.** Le prompt v10 et son fichier ne changent pas.

- Fin du message système du plan (`NOTE_PLAN`) :
  > Déroulement de ce message : tu demandes d'abord, en une seule fois et ensemble, toutes les recherches et lectures
  > dont ta réponse aura besoin (mettre_a_jour_profil compris si l'élève s'est décrit). Le système les exécute, puis lit
  > lui-même les fiches des formations que tes recherches identifient clairement (en détail si l'élève parle de coût, de
  > budget ou d'alternance). Tu rédiges ensuite ta réponse avec tous ces résultats. Si la question ne demande aucune
  > recherche, réponds directement.
- Consigne de rédaction (`NOTE_REDACTION`, puis la phrase de l'identifiant) :
  > Tes recherches ont été exécutées, et le système a lu les fiches des formations qu'elles identifient clairement
  > (résultats ci-dessus). Une recherche qui rend plusieurs candidats à égalité, ou une longue liste, n'a pas été lue.
  > Rédige maintenant ta réponse à l'élève à partir de ces résultats. Si un résultat t'oblige à chercher ou à lire encore
  > (un nom à corriger, une recherche à élargir, une fiche indispensable non lue), tu peux demander une seule série de
  > recherches ou de lectures de plus, toutes ensemble ; sinon, rédige directement. Chaque chiffre que tu donnes sur une
  > formation porte, dans la même phrase, l'identifiant de cette formation entre doubles crochets, tel que l'outil le
  > rend, par exemple [[psup:2495]].
- Consigne après une relance (`NOTE_FIN`, puis la même phrase) :
  > Tes recherches sont terminées : tu ne peux plus appeler d'outil. Rédige maintenant ta réponse finale à l'élève avec ce
  > que tu as, sans annoncer de recherche à venir. Chaque chiffre que tu donnes sur une formation porte, dans la même
  > phrase, l'identifiant de cette formation entre doubles crochets, tel que l'outil le rend, par exemple [[psup:2495]].

**La phrase de l'identifiant** (« Chaque chiffre que tu donnes sur une formation porte... », Matteo 14017, relayée par
Jarvis le 02/11) :
- elle est dans les deux bras A, jamais dans la prod. C'est une mesure, pas une décision ;
- référence : 37 à 41 % de chiffres sans identifiant selon les versions, 39 % en v2t (mesure de Claudette 1) ;
- **limite** : l'effet de cette phrase et celui de l'architecture A ne se séparent pas sur ce banc ;
- quand le plan répond sans aucune recherche, il n'y a pas de consigne de rédaction, donc pas de phrase.

## 4. Les 12 questions

Tours d'ouverture du banc vertical (empreinte du banc vérifiée par `charger_banc`), une passe chacune. Ce sont des
questions d'ouverture parce qu'une question de deuxième tour dépend de la réponse du premier, qui diffère d'un bras à
l'autre.

| Question | Type (lot 3) | Pourquoi elle est là |
|---|---|---|
| V-INF-01.0 | B, comparer | fil rouge, sonde du 26/10 ; deux formations nommées |
| V-SAN-03.0 | C, critères | sonde du 26/10 ; liste d'IFSI triée, que A ne lit pas d'office |
| V-INF-17.0 | G, vague | sonde du 26/10 ; procédure |
| V-INF-08.0 | A, mes chances | relance dans 5 passages sur 6 ; master nommé retrouvé par une liste |
| V-MAT-15.0 | H, indicateur | relance dans 5 passages sur 7 |
| V-SAN-07.0 | B, comparer | relance dans 3 passages sur 4 ; listes de diplômes de santé |
| V-INF-20.0 | G, vague | relance dans 4 passages sur 4 ; métiers |
| V-INF-06.0 | D, voie d'accès | réorientation ; deux formations nommées et une procédure |
| V-SAN-20.0 | E, coût | budget paramédical (voir B310) |
| V-MAT-14.0 | F, débouchés | métiers |
| V-INF-05.0 | I, école privée | noms d'école, 10 à 24 candidats au meilleur score : A doit relancer pour lire |
| V-MAT-09.0 | A, mes chances | master nommé, métier et salaire |

Ce que couvre ce choix :
- les 9 types A à I sont présents. A, B et G sont doublés ; D et C, pourtant les plus fréquents (54 et 41 des 275 tours
  classés par l'étude, section 3), ne sont présents qu'une fois : le banc ne pèse pas les types à leur fréquence ;
- 4 questions relancent dans la majorité de leurs passages enregistrés, d'après le classement de l'étude
  (`etude-architecture/sorties/un_coup.json`) ;
- 4 questions dépendent de la relance d'après le test d'accès : V-INF-05, V-SAN-03, V-INF-08, V-SAN-07 ;
- deux remplacements : V-SAN-14.0 (E) et V-SAN-05.0 (D) n'ont aucune trace au rattachement sûr. Elles sont remplacées
  par V-SAN-20.0 et V-INF-06.0.

## 5. Déroulement, budget, arrêts

- **Déroulement** : 36 tours, en série (Scaleway refuse au-delà de 2 ou 3 conversations simultanées, B113).
  - L'ordre des bras tourne d'un cran à chaque question : prod, a1, a2 ; puis a1, a2, prod ; etc.
  - Chaque tour part d'une conversation neuve.
- **Commande** :
  ```
  cd ~/projets/OrientIA-wt-uncoup && .venv/bin/python -m src.un_coup.eclaireur --tag 2026-11-02_eclaireur_a
  ```
  - Le lanceur lit les deux clés dans le processus, jamais en sourçant `.env`.
  - Sorties : `results/un_coup/<tag>/tours.jsonl` (un tour par ligne) et `runs.jsonl` (bilan).
- **Estimation** : 12 × (0,15 + 0,13 + 0,09) USD, environ 4,5 USD.
  - Ce sont les coûts par bras de l'étude (section 7), au tarif plein de Scaleway : la facture du 02/11, rapprochée par
    Jarvis, montre que le cache n'est pas remisé.
  - A paie en plus les lectures d'office et la phrase de l'identifiant, non chiffrées.
- **Plafond : 6 USD**, gardé sur le coût facturé mesuré (`comptage.cout_facture`).
  - Avant chaque tour : dépense + tour le plus cher déjà vu (au moins 0,40 USD) ≤ 6, sinon arrêt.
  - Le dépassement possible est donc au plus l'écart entre un tour réel et le tour le plus cher vu.
- **Arrêts automatiques** :
  1. **Artefacts (règle 13779)** : après le premier tour de **chaque** bras, si un champ attendu manque.
     - Champs exigés : réponse, texte avant désignation, valeurs, ids rendus, messages de l'élève, appels appariés au
       journal du client avec jetons et fournisseur, coût facturé.
     - En plus, pour A : la trace `un_coup`, le rôle de chaque appel, et le premier mot mesuré quand tout est servi
       par Scaleway.
     - Le premier tour de chaque bras tombe aux tours 1, 2 et 3. L'arrêt coûte donc au plus 3 tours.
  2. Deux tours en panne.
  3. Le plafond.

## 6. Ce qui est mesuré, par bras

| Mesure | Source |
|---|---|
| Durée du tour, médiane et 1 sur 10 | `latence_s` |
| Premier mot possible | prod : la durée du tour (la réponse part entière à la fin, rejeu du 02/11) ; A : début de l'appel qui écrit le texte final + son `premier_texte_s` (transport en flux) |
| Coût facturé, total et par tour | `cout_facture_usd` |
| Appels au cerveau, jetons d'entrée, de sortie, de réflexion | `appels` |
| Relances et lectures d'office (A) | `trace.un_coup` |
| Secours chez Mistral | `appels[].fournisseur` |

**Justesse** :
- **chiffres non adossés** de la réponse finale : vérificateur de la prod, relevé seulement ;
- **paires chiffre-formation** : le filtre B, appliqué hors ligne aux 36 réponses par Jarvis ou Claudette 1. Il lit le
  texte avant désignation, les valeurs, les ids rendus et les messages de l'élève, tous au journal ;
- **part de chiffres sans identifiant** : comparée entre bras, effet de la phrase de l'identifiant compris ;
- **recherches sautées** : un tour qui répond sans aucune recherche alors que la question en demande une. Les 12 en
  demandent toutes une ;
- **échéances et réponses de secours** ;
- **répond-elle à la question** : lecture humaine des 36 réponses côte à côte, par moi, avec une grille écrite avant
  la lecture : oui, en partie (ce qui manque), non (pourquoi). Un seul lecteur.
- Le juge du banc n'est pas lancé : il n'est pas dans l'ordre. Il peut l'être ensuite, sur l'abonnement, sur go.

## 7. Points durs, écrits avant le banc

Ils viennent de l'étude, section 7. **A2 passe** si, sur ses 12 tours, toutes ces conditions tiennent :
1. 0 recherche sautée ;
2. pas plus de paires chiffre-formation fausses que la prod ;
3. 0 échéance et 0 réponse de secours ;
4. une durée médiane d'au plus la moitié de celle de la prod, mesurée le même jour. C'est le seuil d'un gain qui vaut un
   banc vertical ; la question de Matteo vise 3 à 4 fois ;
5. aucune réponse jugée « non » à la lecture, là où la prod répond « oui ».

Les mêmes conditions sont rapportées pour A1.

Ce que l'éclaireur décide :
- si A2 passe : le rapport propose un banc vertical, à chiffrer, sur go ;
- s'il échoue : le rapport dit sur quel point et sur quelles questions.

Aucun de ces deux résultats n'est une décision de prod.

## 8. Ce que l'éclaireur n'établira pas

- **Une passe par question et par bras**, 12 questions : un écart d'une ou deux réponses n'est pas un effet établi.
- **Tours d'ouverture seulement** : la conversation (profil, historique, valeurs des tours précédents) n'est pas
  regardée.
- **Le débit de Scaleway varie dans la journée** (après-midi lent de L3) : l'alternance l'équilibre entre bras, elle ne
  le retire pas.
- **Consigne et architecture confondues** : la phrase de l'identifiant n'est que dans A.
- **Le premier mot de A est « possible »** : le texte n'est pas diffusé à l'élève aujourd'hui (B110). On mesure quand
  il pourrait l'être.
- **La lecture humaine est faite par un seul lecteur**, qui a écrit le prototype.
