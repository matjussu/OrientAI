# Chantier vitesse de Clairière : phase 0 (où part le temps et le coût) et plan en lots

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Pour Jarvis et Matteo. **0 USD dépensé**, aucun code de prod touché,
aucun banc. Mesures : `mesures/phase0.py` (rejouable), sorties `mesures/phase0.txt` et `mesures/phase0.json`. Chaque
chiffre ci-dessous renvoie à une section de `phase0.txt` (§n).

## En une minute

1. **Le temps part dans les jetons que le modèle écrit, surtout ceux qu'il ne montre pas.** 89 % des jetons de sortie
   sont du raisonnement (§2). La durée d'un appel suit ses jetons de sortie (R² de 0,65 à 0,95 selon le jour), à un
   débit qui va de 119 à 228 jetons par seconde selon le jour (§8 et section 2 ci-dessous). Réduire les jetons gagne du
   temps quel que soit le débit ; le reste est le hasard de Scaleway.
2. **Le coût part dans l'entrée, pas dans la réflexion.** L'entrée fait 62 % du coût du cerveau ; 72 % de cette entrée
   est le même début de conversation (prompt, liste d'outils, historique) renvoyé à chaque appel, et Scaleway ne publie
   aucun tarif réduit pour l'entrée en cache (§9). **Le levier du coût est le nombre d'appels**, pas leur longueur : les
   appels de recherche font 50 % du coût (§2).
3. **Un quart des tours finit à l'échéance de 120 s** (43 sur 165), sauf le 29/10 sur la v2s, jour de débit haut (0 sur
   27) (§1). Ce qui est servi alors (§8) : le premier brouillon nettoyé dans 20 cas (coupés pendant la réécriture), et
   dans 23 cas, coupés avant toute rédaction, une liste de fiches (16) ou rien (7). **Ces 23 réponses sont les vrais
   dégâts des échéances.**
   *Correction du 30/10 (première version de ce rapport)* : j'avais écrit que la garde de temps avant la réécriture
   (B305) « sauvait » 14 échéances. Elle sert en fait **la même réponse** que le secours, qui rend déjà le brouillon
   nettoyé (`Pipeline._secours`) : seulement 12 s plus tôt en médiane, 168 s au total sur les 165 tours (1,3 % du
   temps), sans payer l'appel coupé. Gain réel, sans risque, mais modeste.
4. **Les réécritures viennent des chiffres** : 46 tours sur 165 en ont une, 37 pour les seuls chiffres (§3). Un tour
   avec réécriture dure 71 s en médiane, 51 s sans.
5. **Les outils pèsent 42 % du coût et presque rien du temps** (audit des outils, section 10) : la liste d'outils
   renvoyée à chaque appel coûte 23 %, les sorties d'outils renvoyées aux appels suivants 18 %. Le délai au premier
   octet ne dépend pas de la taille de l'entrée : alléger l'entrée fait gagner du coût, pas des secondes. Le temps que
   les outils font perdre est dans le raisonnement (choix d'outil, borne 17 % du temps).
6. **Le savoir hors données en santé n'est pas un manque de données** (section 9) : la réforme de 2027 et l'accès en
   kiné sont en base, mais le modèle les reconstruit de mémoire au premier appel, avant de les chercher.

*Corrigé après l'audit des outils* : la première version comptait 70 « recherches vides », en y incluant `metiers`,
`suites` et `chercher_connaissance`, qui ne rendent jamais d'identifiant. Il y a 25 recherches de formations vides, et
26 appels ne font que relancer un outil après une erreur ou un vide (48 s, 0,62 USD). La lecture d'office des premiers
résultats, que je proposais, **coûte plus qu'elle ne rapporte** dans les 6 variantes mesurées : elle est écartée.

## 1. Données

- Bancs servis par Scaleway (la prod depuis le 20/10), bras de référence seulement, prompt v8, sans voie (b) : v2p
  (27/10, banc et éclaireur de la v2q), v2r (29/10 : capture, éclaireur (b), recette du lot des chiffres), v2s (29/10,
  éclaireur (b) 2, la prod). 165 tours, 596 appels au cerveau, tous appariés à leur relevé.
- Écartés : la recette v2s et la recette v2r (jouées chez Mistral, `ORIENTIA_CERVEAU=mistral` dans leur règle : autre
  débit, autre prix) ; les bras (b), v2q, v9.
- Rôle de chaque appel : `docs/vitesse/lot2/mesures/commun.py`, repris tel quel (outils rattachés aux appels par la
  taille de l'entrée, méthode étalonnée le 26/10). Coût au prix publié de Scaleway (`PRICES["glm-5.3"]`), filtre et
  embedding au prix de Mistral. Un appel coupé à l'échéance n'a pas de jetons relevés (B171) : son temps compte, son
  coût non.
- Journaux de prod : non lus (trop peu de tours avec le détail par appel, constat du lot 2 ; la lecture des journaux
  Railway est un geste de Jarvis). Les ordres de grandeur se recoupent : 0,131 USD par tour ici en médiane, 0,113 USD
  par question mesurés le 26/10.
- Contrôle d'instrument fait : l'entrée relevée est parfois plus petite qu'à l'appel précédent (30 fois sur 431 appels
  consécutifs). Les 30 sont des appels envoyés sans la liste d'outils, après un appel qui l'avait (6e recherche faite) :
  pas une erreur de relevé (§11).

## 2. Où part le temps et le coût

| Étape | Appels | Part du temps | Durée méd. / p90 | Raisonnement méd. / p90 (jetons) | Part du coût |
|---|---|---|---|---|---|
| Rédaction (1er texte) | 144 | **36 %** | 25,9 s / 62,0 s | 2 784 / 7 703 | 35 % |
| Recherche (choisit des outils) | 382 | **34 %** | 6,9 s / 25,9 s | 768 / 2 702 | **50 %** |
| Appels coupés à l'échéance | 43 | **15 %** | 39 s (médiane) | non relevé | non relevé |
| Réécriture (et ses recherches) | 56 | 10 % | 24,0 s / 42,5 s | 2 559 / 5 829 | 13 % |
| Profil seul | 14 | 3 % | **18,5 s** / 55,6 s | 1 626 / 5 286 | 2 % |
| Filtre, outils, code, réseau | | 2,5 % | | | |

- Le tour : 77,9 s en médiane, 121,8 s au p90 (au plafond de 120 s), 4 appels au cerveau en médiane (p90 5, max 7).
- Le plafond des 6 recherches est atteint dans 32 % des tours (§5).
- Longue traîne : 25 appels de 60 s ou plus, dont 18 rédactions ; 18 appels de 8 000 jetons de raisonnement ou plus,
  1 300 s, 10 % du temps total (§6).
- Débit et échéances par jeu : 121 à 138 jetons/s et 19 à 42 % d'échéances les 27 et 29/10 ; 199 jetons/s et 0 échéance
  sur la v2s le 29/10 au soir. Régression de la durée d'un appel sur ses jetons de sortie, par jeu : constante de 1 à
  4 s, débit de 119 à 228 jetons/s, R² de 0,65 à 0,95 (§11).

Ce que la capture du 29/10 ajoute, à l'intérieur du raisonnement (`results/multiversion/2026-10-29_capture_reflexion/
RAPPORT.md`) : dans les recherches, le choix d'outil prend 52 % ; dans les rédactions, aucun poste ne domine
(brouillon 21 %, relecture des résultats 21 %, structure 19 %, savoir hors données 18 %) ; dans les réécritures, la forme
des chiffres prend 35 %.

## 3. Les pistes : gain mesuré, risque, coût de banc

Gains lus sur les 165 tours (bornes hautes sauf mention). « Temps » = part du temps total des 165 tours.

| # | Piste (mécanisme) | Gain mesuré sur les traces | Risque sur la justesse | Banc |
|---|---|---|---|---|
| P1 | **Garde de temps avant la réécriture** (B305) : s'il reste moins de N s, servir le brouillon nettoyé sans lancer une réécriture qui finira coupée | N = 30 s : 14 des 22 tours coupés pendant la réécriture répondent **12 s plus tôt** en médiane (168 s au total, 1,3 % du temps), l'appel coupé n'est plus payé ; 0 des 43 réécritures finies sautées. N = 20 s : 12 tours, 0 sautée ; N = 45 s : 18 tours, 3 sautées (§8). **La réponse servie est la même** : le secours d'une échéance pendant la réécriture rend déjà ce brouillon nettoyé | Nul : même fonction (`_nettoyer`), mêmes arguments que le secours | aucun |
| P1b | **Garde de temps sur les recherches** : au-delà de T s, le code retire les outils (le mécanisme du plafond des 6 recherches) et le modèle rédige | T = 50 s : 14 tours touchés sur 165, dont **13 étaient déjà des échéances** (12 servies en « fiches » ou « vide ») ; un seul tour qui finissait bien serait modifié (§8). Réserve mesurée : une rédaction forcée sans outils est longue, 7 132 jetons de sortie en médiane (32 mesurées) contre 2 666 pour une rédaction libre ; elle ne tient donc pas toujours avant 120 s (projection, section 8) | Faible sur les tours qui finissaient bien (1 sur 152) ; sur les 13 autres, une vraie réponse ou de nouveau un secours | éclaireur (comportement du modèle) |
| P2 | **Réécriture des seuls chiffres sans réflexion** (`reasoning_effort: "none"` chez Scaleway, seulement sur l'appel que le code sait être une réécriture pour chiffres, sans outils) | 37 tours sur 165 (22 %) ; réécritures 9,5 % du temps et 12,8 % du coût ; médiane 25 s par réécriture. Attendu : quelques secondes (sonde du 26/10 : 0 jeton de réflexion en « none ») | **Moyen** : le raisonnement d'une réécriture est pour 35 % la forme des chiffres ; sans lui, des chiffres faux peuvent revenir. Le contrôle et le nettoyage restent derrière | éclaireur puis banc |
| P3 | **Outils améliorés** (détail : section 10 et `AUDIT-outils.md`) : outils inutilisés retirés, types de formation définis une fois, `theme` retiré de `chercher_connaissance`, noms résolus par l'outil, `chercher_masters` fondu dans `chercher_formations`. La lecture d'office des premiers résultats est **écartée** (solde de coût négatif) | Environ 2,3 USD sur 22,0 (10 %) sans le profil par le code ; temps mesuré 48 s, borne de raisonnement 567 s pour `theme` | Faible pour les retraits ; moyen pour la fusion | hors ligne d'abord, puis éclaireur |
| P4 | **Plafond de sortie par appel, repli « none » chez Scaleway** (B295, B149) | 18 appels de 8 000 jetons ou plus, 1 300 s (10 % du temps), dont 12 rédactions ; 5 au-delà de 12 000 (403 s) | **Élevé, et déjà payé une fois** : L3 a échoué chez Mistral (couper jette un raisonnement payé ; 16 échéances contre 2). Chez Scaleway, « none » répond vraiment (B152), mais la v2q a montré qu'un appel « none » peut répondre sans chercher et servir son raisonnement (B173 ; le filet B174 est en prod depuis) | banc |
| P5 | **Profil enregistré par le code** (B120), en parallèle du filtre ; `mettre_a_jour_profil` sort de la liste | 14 appels « profil seul », 340 s (2,7 % du temps) ; 1,33 USD (6,1 %) avec la place de l'outil dans la liste | Moyen : B120 avait mesuré des profils inventés par mistral-small en extraction forcée | conception, puis banc |
| P6 | **Savoir rendu d'office** : quand la question touche une voie de santé, les sections de la réforme 2027 et de l'admission en IFMK, qui sont déjà en base, rendues avant le premier appel ; petites données : alternance des masters « sans objet », frais des IFSI | 46 s de raisonnement sur 502 s des tours de santé de la capture (9 %), dont 10 tirages sur 14 au premier appel (section 9) | Faible ; gain de justesse attendu (moins de rappel de mémoire) | avec P3 |
| P7 | **Compteur de recherches dans la sortie de l'outil** | 16 raisonnements sur 235 évoquent le budget (§7) : gain petit, non chiffrable en secondes | Faible | avec P3 |
| P8 | **Contenu des diplômes, attendus, distances** (données à construire) | contenu des diplômes 29 s, attendus 11,5 s, distances 7,3 s de raisonnement sur 1 538 s de la capture (section 9) | Faible | après le 13/11 |

Écarté : « none » au premier appel du tour (v2q, B173, décisions de Matteo 13649 à 13651). Une note sur la décision
« GLM sans réflexion sur les étapes simples » : la seule étape que le code connaît d'avance comme simple est la
réécriture (P2) ; un appel de recherche ne peut pas l'être, puisque le code ne sait pas d'avance s'il va chercher ou
rédiger (lot 2, section 4). Le SDK Mistral, qui parle aussi à Scaleway, envoie `none` et `high` mais jette `low` et
`medium` sans erreur (B296) : la valeur se vérifie dans le corps de la requête, pas dans le code.

## 4. Plan en lots (réordonné le 30/10 après les questions de Matteo 13838)

Ordre fixé par les mesures des sections 8 à 10 : L2 porte le plus gros gain de durée, L3 le plus gros gain de coût ;
les gardes de temps sont utiles mais petites ; la longue traîne attend.

| Lot | Contenu | Gain mesuré (165 tours) | Dates visées | Dépense |
|---|---|---|---|---|
| **L1** | Temps normalisé (instrument de recette, indispensable quoi qu'il arrive) + B305 à 30 s (même réponse, servie plus tôt) | B305 : 168 s, 4 à 5 échéances de moins après L2 et L3 (section 8) | 02-03/11 | 0 USD, aucun banc |
| **L2** | Réécriture des seuls chiffres sans réflexion (P2) | durée médiane −11 s ; −9 échéances à 119 jetons/s, −9 à 150 ; coût −2,6 % | 03-07/11 | éclaireur ~3 USD (plafond 4), banc ~20 USD (plafond 24) |
| **L3** | Outils et savoir d'office (P3, P6, P7) : retraits sans risque d'abord (3 outils inutilisés, types définis une fois), puis `theme` (rejeu lexical hors ligne des 149 appels avant), résolution des noms, fusion de `chercher_masters` ; sections de santé rendues d'office ; alternance des masters ; frais d'IFSI | coût −2,3 USD environ (−10 %) ; temps : 48 s mesurées, plus 46 s de raisonnement en santé et une borne de 567 s pour `theme` | 04-12/11, après la fusion de Dauphine (Claudette 1 édite `outils.py`) | éclaireur ~3 USD (plafond 4) ; banc commun avec L2 si possible |
| **L3b** | Profil enregistré par le code (P5) | coût −1,33 USD (6,1 %), 340 s | conception avant le 13/11, code ensuite | banc |
| **L4** | Plafond par appel avec repli « none » (P4), et garde des recherches (P1b) | P4 : 18 appels longs, 10 % du temps (borne) ; P1b : −3 échéances après le reste | sur décision, si une longue traîne reste mesurée après L2 | banc ~20 USD (plafond 24) |
| après | Données à construire (P8) | ≈ 48 s de raisonnement sur 1 538 s de la capture | après le 13/11 | à chiffrer |

L2 et L3 ensemble, projetés : coût −12 % environ, durée médiane 88,5 s → 75,9 s à 119 jetons/s et 73,4 → 62,1 s à 150 ;
échéances 55 → 46 à 119 jetons/s, puis 41 avec B305 (section 8).

- Chaque lot : contrat écrit avant le code, test de falsification de chaque garantie, PR brouillon, CI verte, rien en
  prod sans go de Matteo.
- Bancs : contre la v2s (prod), joués en alternance le même jour (règle des bancs de la v2q), et rejeu ciblé alterné
  seulement si les délais font tomber un point dur (décision de Matteo en vigueur).
- **Aucun banc payant sans go de Matteo relayé par Jarvis** : le plan ci-dessus en chiffre les plafonds, il ne les
  engage pas.

## 5. Critères de recette proposés

| Critère | Mesure | Seuil proposé |
|---|---|---|
| Temps médian et p90 | **temps normalisé** (`src/eval/multiversion/temps_normalise.py`, branche `feat/vitesse-lot3`, f8071a70) : somme, par appel, de 2,8 s + jetons de sortie / 150, plus filtre et outils ; le temps réel apparié est rapporté à côté | médiane et p90 au plus ceux de la v2s, et le gain visé par le lot atteint |
| Coût par question | médiane au prix publié de Scaleway, appels coupés estimés à leur durée × débit médian (B171) | au plus celui de la v2s |
| D1a, erreurs de fait | lecture prudente, comme aux recettes | au plus la v2s |
| Échéances | **simulées** sur le temps normalisé à 120 s (indépendantes du débit du jour) ; échéances réelles rapportées, décisives seulement à débit normal (110 jetons/s ou plus, avenant de la v2q) | simulées au plus la v2s |

Ce que l'instrument établit, mesuré le 30/10 sur le banc de la v2q (79 tours) : sans biais au débit du jour (écart
signé médian -0,2 s sur 53 tours complets), mais bruité tour à tour (écart absolu médian 10,7 s) : il compare des
médianes, il ne tranche pas un tour isolé. Un tour coupé n'a qu'une borne basse : son échéance simulée est
« indéterminée » sauf si la borne dépasse déjà 120 s. **Recommandation pour les bancs du chantier et pour la reprise du
vérificateur : jouer avec une échéance longue (aucun tour coupé), puis appliquer les 120 s en temps normalisé.** Plus
aucun tour indéterminé, et le hasard du débit disparaît du critère. Coût : les tours qui auraient été coupés vont au
bout (ils étaient payés en partie de toute façon).

Pourquoi le temps normalisé : la durée d'un appel suit ses jetons de sortie (R² 0,65 à 0,95), mais le débit de
Scaleway varie du simple au double d'un jour à l'autre (119 à 228 jetons/s). Compter en jetons garde ce que le code
change et retire ce que Scaleway change. C'est aussi le critère d'échéance « qui ne mesure pas le hasard » demandé pour
la reprise du vérificateur (16-20/11).

## 6. La branche (tranché par Jarvis le 30/10)

**Branche neuve `feat/vitesse-lot3` depuis `main` 989e3634** (worktree `~/projets/OrientIA-wt-vitesse3`), comme
recommandé, pour quatre raisons :
- les lots se mesurent contre la v2s de la prod ; `feat/verificateur-chiffres` porte la voie (b), la v2sb et les
  correctifs B302 et B303, qui changent déjà le `src_v2_sha` (3a82c050f7fa au 29/10) ;
- la voie (b) est en pause : la mêler aux lots de vitesse rendrait chaque banc indéchiffrable ;
- B305 est le seul morceau de la branche du vérificateur utile ici ; il se reprend seul, avec ses 3 tests et son
  levier, depuis `d172595a` ;
- un merge des lots de vitesse dans `main` ne doit pas emporter de code en pause.

Coût de la recommandation : à la reprise du vérificateur, `feat/verificateur-chiffres` devra intégrer `main` (lots de
vitesse compris). Claudette 1 touche aussi `src/v2` pour Dauphine : chaque fichier de `src/v2` édité te sera annoncé
avant.

## 7. Limites

- 165 tours sur trois jours, un seul domaine de questions (le banc vertical : informatique, santé, maths). Les tours
  du 27/10 viennent de la v2p (même prompt v8, couverture plus petite).
- Les gains sont des bornes hautes lues sur les traces : un appel retiré change les appels qui suivent, ce que seul un
  banc mesure.
- Le temps normalisé suppose un débit et une constante par appel fixes : à valider sur un banc avant d'en faire un
  point dur.
- Les « recherches vides » sont désormais celles des seuls outils de formations (`trouver_formation`,
  `chercher_formations`, `chercher_masters`) qui ne rendent aucun identifiant (correction de l'audit des outils).

## 8. Question de Matteo (13838, 1) : les gardes de temps servent-elles encore si on réduit la réflexion ensuite ?

Simulation tour par tour sur les 165 tours à débit fixé (`mesures/projection.py`, sortie `mesures/projection.txt`) :
un appel dure 2,8 s + ses jetons de sortie / débit (régression du §11 de `phase0.txt`). L2 = réécriture des seuls
chiffres sans réflexion ; L3 = appels « profil seul » retirés (profil par le code, P5) et appels qui ne font que relancer
un outil après une erreur ou un vide (noms résolus par l'outil, P3), soit 37 appels et 379 s ; B305 = garde avant
réécriture à 30 s ; garde R = garde des recherches à 50 s, avec une rédaction forcée de taille médiane mesurée. Les 43
tours coupés dans les bancs sont complétés par hypothèse (leur appel coupé n'a pas de jetons relevés) : leurs chiffres
sont des estimations.

| Scénario | Échéances à 119 jetons/s | à 150 | à 200 | Durée médiane à 119 / 150 |
|---|---|---|---|---|
| référence (v2s) | 55 | 37 | 4 | 88,5 s / 73,4 s |
| B305 seul | 43 | 28 | 3 | 88,5 / 73,4 |
| garde R seule | 51 | 32 | 4 | 88,5 / 73,4 |
| L2 seul | 46 | 28 | 3 | 77,3 / 63,7 |
| L3 seul | 54 | 37 | 3 | 82,9 / 68,8 |
| L2 + L3 | 46 | 28 | 2 | 75,9 / 62,1 |
| L2 + L3 + B305 | 41 | 23 | 1 | 75,9 / 62,1 |
| L2 + L3 + B305 + garde R | 38 | 21 | 1 | 75,9 / 62,1 |

Ce que ça dit :
- **Aux débits bas, réduire la réflexion ne suffit pas** : après L2 et L3, il reste 46 échéances sur 165 à 119 jetons/s
  et 28 à 150. Les gardes en retirent encore 8 et 7. À 200 jetons/s, presque plus rien n'est nécessaire.
- **B305 garde son utilité après L2 et L3** (5 échéances de moins à 119 et à 150), mais rappel : elle sert la même
  réponse plus tôt, elle ne l'améliore pas.
- **La garde R est la seule qui change ce que l'élève reçoit** (une vraie réponse au lieu de fiches ou de rien), et elle
  rapporte peu : 3 et 2 échéances de moins après le reste, parce qu'une rédaction forcée est longue (48 s en médiane,
  contre 23 s pour une rédaction libre). Elle n'est pas prioritaire.
- **L2 porte l'essentiel du gain de durée** (11 s de médiane en moins, parce que les tours autour de la médiane sont des
  tours à réécriture : 47 tours changent, de 22 s en médiane). **L3 porte le coût** (section 10) et peu d'échéances.
- **Indispensable quoi qu'il arrive** : le temps normalisé pour juger les bancs (le même code donne 55 échéances à 119
  jetons/s et 4 à 200 : un critère en échéances réelles mesure le débit du jour, pas le code) ; et B305, qui ne coûte
  rien et ne change aucune réponse.

## 9. Question de Matteo (13838, 3) : le savoir hors données

Sujets relevés dans les raisonnements de la capture du 29/10 (`mesures/savoir.py`, sortie `mesures/savoir.txt`) : les
71 tirages « savoir hors des données » de l'échantillon (59 paragraphes distincts), classés à la main par sujet. Ils
pèsent 212 s de raisonnement sur 1 538 s de durée des 19 tours (14 %).

| Sujet | Tirages | Secondes | Au 1er appel | Ce qui est en base aujourd'hui | Ce qu'il faudrait lui fournir |
|---|---|---|---|---|---|
| Sens d'un indicateur (InserSup, alternance d'un master, part des bacs pro, libellé PASS) | 11 | 34,5 | 0 | les définitions « dit / ne dit pas » de certains champs | 4 des 11 portent sur un défaut de donnée : la fiche d'un master affiche « Existe en alternance : non », champ propre à Parcoursup, alors que MonMaster le donne en alternance. Rendre « sans objet hors Parcoursup ». Le reste relit des définitions déjà rendues |
| Réforme des études de santé 2027 | 9 | 30,1 | **6** | **oui** : 12 sections (`sp-reforme-sante-a18890-*`) | **rien à construire** : le modèle les cherche, mais il raisonne de mémoire au 1er appel, avant de les avoir. Les rendre d'office quand la question touche PASS, LAS, kiné, médecine, maïeutique, odontologie ou pharmacie |
| Contenu d'un diplôme ou d'un parcours | 8 | 29,2 | 2 | non | un bloc « ce que la formation enseigne », sourcé (référentiels : options de BTS, parcours de BUT, parcours de licence comme DEFI) ; donnée à construire |
| Prudence sans donnée (verdict sur une moyenne, « atout ») | 8 | 16,1 | 0 | sans objet | aucune donnée ne la retire (règle du prompt) |
| Règles et calendriers (vœux, réorientation, MonMaster 2027, jury) | 4 | 15,7 | 1 | vœux et réorientation : oui ; calendrier MonMaster 2027 : non | calendrier MonMaster de la campagne à venir, quand il est publié |
| Accès en kiné et paramédical | 5 | 15,5 | **4** | **oui** : arrêté d'admission en IFMK (2020), article D4321-16 | comme la réforme : rendu d'office |
| Frais et aides (IFSI, CVEC, privé) | 9 | 15,2 | 0 | CVEC et droits d'université : oui ; frais d'IFSI : **non** (corrigé le 30/10 : la recherche de V-SAN-20.0 sur le coût des IFSI a rendu 4 sections, et non 0 ; aucune ne donne les droits du diplôme d'État d'infirmier, absents du corpus ; dossier `docs/vitesse/lot3/b307/` sur `feat/vitesse-lot3`) | section sur les frais des formations paramédicales et les aides des Régions |
| Complétude des résultats (« liste complète ? », écoles privées) | 5 | 15,2 | 0 | sans objet | la sortie des outils dit son périmètre (voir l'audit des outils) |
| Poursuites d'études | 5 | 13,0 | 1 | en partie (`suites`, InserJeunes) | à préciser dans l'audit des outils |
| Spécialités attendues | 3 | 11,5 | 1 | non | les attendus et spécialités conseillées des fiches Parcoursup |
| Distances | 2 | 7,3 | 1 | non | distance depuis la commune de l'élève dans chaque résultat |
| Identité d'un établissement, durée d'un diplôme | 2 | 8,4 | 0 | | |

- **Le cas de la santé n'est pas un manque de données** : 10 des 14 tirages sur la réforme et sur l'accès en kiné
  tombent dans le **premier appel du tour**, avant tout résultat d'outil. Le modèle reconstruit de mémoire ce que dit la
  réforme pour savoir quoi chercher (« I genuinely think I recall… »), puis la cherche et la trouve. C'est aussi un
  risque de justesse : l'accès en kiné est le terrain d'une des hallucinations relevées aux tests d'avril (« VAP
  kiné », liste des erreurs interdites tenue depuis le 18/04).
- **Gain** : réforme et kiné font 46 s de raisonnement sur 502 s de durée des 6 tours de santé de la capture (9 % du
  temps des tours de santé ; 3 % de l'ensemble). Le reste du savoir hors données se répartit en petits sujets, dont un
  seul se corrige vite (l'alternance des masters, une donnée mal rendue).
- **Faut-il remonter ce chantier avant le 13/11 ?** Pour la santé, **oui** : rien à construire, c'est un mécanisme de
  lecture d'office (comme M5), à faire dans le lot des outils. L'alternance des masters et les frais d'IFSI aussi (petits,
  sans banc propre). Le contenu des diplômes et les attendus restent après le 13/11 : ce sont des données à construire.

## 10. Question de Matteo (13838, 2) : les outils donnés au modèle

Détail : `AUDIT-outils.md` (mesures `mesures/audit_outils.py`, sortie `mesures/audit_outils.txt`, rejoué le 30/10 :
sortie identique). 11 outils dans la liste, 874 appels d'outils sur les 165 tours.

- **Les outils pèsent 42 % du coût** : la liste renvoyée à chaque appel coûte 5,1 USD (23 %), les sorties renvoyées aux
  appels suivants 4,0 USD (18 %, dont `lire_fiche` 1,97 USD à elle seule). **Presque rien du temps** : le délai au
  premier octet ne dépend pas de la taille de l'entrée (228 appels, R² 0,001).
- **Le temps que coûtent les outils est dans le choix d'outil** : borne de 2 211 s (17 % du temps), mesurée par motif
  sur l'échantillon de la capture. Le plus gros motif est le `theme` de `chercher_connaissance` (borne 567 s), un
  paramètre qui ne fait que départager deux sections à score égal (`src/v2/connaissance.py:195`, relu le 30/10).
- **Outils inutilisés** : `trouver_commune` (0 appel), `comparer` (1 ; `lire_fiche` à plusieurs fiches le fait 106 fois),
  `lister_valeurs` (3). Leur place dans la liste : 0,73 USD (3,3 %).
- **Chevauchements** : `trouver_formation` et `chercher_formations` dans 24 tours ; `chercher_masters` reprend les filtres
  de `chercher_formations` ; la définition des types de formation est écrite deux fois (0,46 USD).
- **Arguments mal choisis** : 20 erreurs de `chercher_formations` sur un nom de filière inexact (« Ergothérapie » pour
  « D.E Ergothérapeute ») ; voies de santé sans entrée directe demandées comme filière (« Maïeutique », « Kinésithérapie »)
  sans la note PASS/LAS, que la même demande reçoit par un autre paramètre ; suggestions par ressemblance de chaîne sans
  rapport (« Maïeutique » proposé « Mécanique ») ; communes homonymes sans département. Le cas Dauphine (« Paris ») n'est
  pas dans ces 165 tours ; il est mesuré et corrigé ailleurs (B240, en prod).
- **Pistes, coût en équivalent v2s** : profil par le code 1,33 USD (6,1 %) ; retrait des 3 outils inutilisés 0,73 USD ;
  noms résolus par l'outil 0,62 USD et 48 s ; détail ciblé de `lire_fiche` au plus 0,61 USD ; fusion de
  `chercher_masters` 0,53 USD ; types définis une fois 0,23 à 0,46 USD ; `theme` retiré 0,13 USD de liste et une borne
  de 567 s de raisonnement. Cumul sans double compte : environ 3,6 USD sur 22,0 (16 %).
- **Écartées par la mesure** : lecture d'office des premiers résultats (solde de −0,3 à −4,5 USD), deux extraits au lieu
  de quatre dans `chercher_connaissance` (73 citations viennent des rangs 3 et 4), recherche limitée à 10 lignes (100
  formations lues ou citées viennent du rang 11 et au-delà).
- **Réserve** : si Scaleway publiait un tarif de cache, les pistes sur la liste d'outils perdraient l'essentiel de leur
  gain en coût ; elles garderaient celui sur le choix d'outil.
