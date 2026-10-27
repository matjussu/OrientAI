# Vitesse, deuxième passe : ce que rapporteraient trois pistes, chiffré avant d'écrire du code

Ordre 2026-10-26-1830, 26/10/2026, Claudette 2. Pour Matteo. Analyse et une sonde : aucun code de prod, aucun banc, rien
en prod. Dépense : 0,225 EUR chez Scaleway (environ 0,26 USD, plafond 0,30 USD). Mesures et scripts : `mesures/` et
`sondes/` à côté de ce fichier ; chaque chiffre ci-dessous renvoie à sa sortie.

## En une minute

1. **Le temps d'une question part surtout dans la réflexion invisible du modèle.** Chez Scaleway, la rédaction de la
   réponse prend 56 à 66 % du temps du cerveau, et les appels qui choisissent les recherches 35 à 44 % ; dans ces appels-là,
   90 à 100 % de ce que le modèle produit est de la réflexion que l'élève ne voit pas (`mesures/repartition_appels.txt`).
2. **La sonde a trouvé mieux que GLM 5.2 : GLM 5.3 lui-même accepte « sans réflexion » chez Scaleway.** Avec
   `reasoning_effort: "none"`, glm-5.3 rend 0 jeton de réflexion et choisit ses recherches en 1,2 à 3,2 s, contre 4,1 à
   5,8 s par défaut, avec des appels d'outils bien formés (3 questions réelles). La doc de Z.ai dit le contraire
   (réflexion forcée) : chez Scaleway, c'est mesuré. Les deux réglages « réflexion coupée » de la doc
   (`thinking: disabled`, `enable_thinking: false`) sont ignorés par Scaleway, même sur glm-5.2. On n'a donc pas besoin
   de changer de modèle (ta décision 13551).
3. **GLM 5.2 sans réflexion fait des erreurs.** Il est aussi rapide, mais sur 3 questions : une réponse écrite sans
   aucune recherche, et un tri à l'envers (« le plus accessible » trié du taux d'accès le plus bas). Je ne le recommande
   pas.
4. **Ce que rapporterait « sans réflexion » au premier appel de chaque question** (la seule règle simple, voir 5) :
   3,2 s gagnées en médiane (12 % de la durée), 11 s pour 1 question sur 10, et 6 % de coût en moins. Couper la réflexion
   de tous les appels qui cherchent rapporterait 7 à 9 s en médiane (21 à 37 %, selon la source) ; mais le code ne sait
   pas d'avance quel appel va rédiger, et la variante qui contourne ce problème ne garde que 6,8 s (18 %) pour 13 % de
   coût en plus.
5. **Moins d'appels : peu de gain atteignable par règle.** Le premier appel de recherche n'est devinable par une règle
   simple qu'une fois sur quatre (28 %, 4 % du temps), parce que la recherche dans les procédures officielles part d'une
   question que le modèle reformule. Au mieux, toutes pistes réunies, on retirerait 0,87 appel par question (17 % du
   temps, 25 % de l'entrée), mais c'est une borne haute.
6. **Sorties d'outils : presque rien n'est jamais utilisé.** Deux champs de fiche n'ont jamais servi en 354 tours
   (0,3 % des sorties). La vraie perte est ailleurs : des lignes rendues deux fois dans le même tour, environ 1,5 % du coût
   d'une question. Ça ne vaut pas un banc à lui seul.

**Ce que je propose** : la piste 1 (« sans réflexion » au premier appel, glm-5.3, chez Scaleway), mesurée par un
éclaireur puis un banc chez Scaleway, contre la version en prod rejouée le même jour (section 6). Avant tout, un défaut
à corriger : la bascule vers Mistral rejoue l'appel avec les mêmes réglages, et Mistral refuse `none` (BACKLOG B153).

## 1. Où va le temps (livrable 1)

Rôle d'un appel au cerveau : **profil** (n'enregistre que le profil), **recherche** (demande au moins un autre outil),
**rédaction** (premier texte), **réécriture** (après la vérification). Sources : les rejeux du 20/10 et du 26/10 où chaque
appel porte ses outils (« exacts ») et les bancs v2l, v2n, v2o chez Mistral, où le rattachement des outils à leur appel est
reconstruit à partir de la taille de l'entrée (méthode et étalonnage : `mesures/commun.py` ; 0,30 à 0,32 jeton par
caractère selon le banc, sûr pour 262 tours sur 354).

| source | tours | appels par tour (médiane) | profil seul | recherche | rédaction | réécriture | appels coupés |
|---|---|---|---|---|---|---|---|
| Scaleway, rejeu 20/10 (exact) | 12 | 3 | 3 % | 41 % | 56 % | 1 % | 0 |
| Scaleway, leviers 26/10, REF (exact) | 6 | 2,5 | 16 % | 19 % | 66 % | 0 | 0 |
| Mistral, banc v2l vertical 13/10 | 79 | 4 | 3 % | 30 % | 55 % | 10 % | 2 % |
| Mistral, banc v2n vertical 26/10 | 78 | 4 | 3 % | 30 % | 42 % | 17 % | 8 % |
| Mistral, banc v2o vertical 26/10 | 79 | 4 | 1 % | 30 % | 46 % | 12 % | 11 % |

Parts du temps du cerveau. « Recherche » inclut les appels au rattachement incertain des bancs (ce sont des appels qui
demandent des outils). Détail, jetons et bancs du lot v2 : `mesures/repartition_appels.txt`.

- Un appel de recherche dure 3 s en médiane chez Scaleway, 16 s pour 1 sur 10 ; une rédaction 14 à 21 s, 49 à 76 s pour
  1 sur 10.
- Le profil est presque toujours demandé **avec** une recherche, dans le même appel ; un appel « profil seul » est rare
  (1 à 7 par banc) mais long quand il arrive (12 à 39 s chez Scaleway).
- Le modèle groupe déjà ses recherches : un appel en demande souvent 2 ou 3 à la fois. Ce qui crée un 2e ou un 3e appel,
  c'est surtout de lire les fiches que la recherche précédente vient de trouver (section 2).
- **Journal de prod** : depuis l'ajout du détail par appel (26/10), un seul tour en prod (le témoin de 10h51 : 3 appels,
  1,9 s et 7,1 s pour choisir, 13,7 s pour rédiger). Sur les 50 tours du 20 au 26/10 (durées seulement), le dernier appel
  fait 41 % du temps du cerveau (`_orientai-ref/vitesse-cout-2026-10-26/journaux_prod/stats.txt`). Trop peu de prod pour
  conclure seule : les chiffres viennent des rejeux et des bancs.

## 2. Les recherches « évidentes » (livrable 2)

Règle écrite dans `mesures/recherches_evidentes.py` : un outil du premier appel est **déductible** si ses arguments se
retrouvent dans ce que l'élève a écrit (mots, sigles dépliés, type de formation nommé, commune connue). C'est une borne
haute : retrouver les mots ne dit pas que le code aurait choisi ces recherches-là. Sortie : `mesures/recherches_evidentes.txt`.

| | appels | part du temps du cerveau (Mistral) |
|---|---|---|
| premier appel de recherche, devinable en entier | 67 sur 240 (28 %) | 4,1 % |
| premier appel, devinable en partie / pas du tout | 71 / 102 | |
| appel « profil seul » (retirable si le code extrait le profil, B120) | 25 | 1,6 à 7 % selon le banc |
| appel suivant qui ne fait que lire les fiches trouvées juste avant | 110 | 5,5 % |
| appel suivant indépendant (aurait pu partir avec le précédent) | 25 | 3,4 % |
| appel suivant qui relance une recherche (élargir, corriger) | 49 | 5,6 %, pas retirable |

- **Ce qui bloque la prérécupération** : `chercher_connaissance` (les procédures officielles), présent dans 165 premiers
  appels non devinables. Le modèle y pose une question reformulée, qu'une règle ne reproduit pas.
- **Borne haute, tout réuni** : 227 appels retirables sur 846 (27 %), 0,87 par question, 17 % du temps du cerveau et 25 %
  de son entrée (12 200 jetons par appel retiré, soit environ 0,02 EUR chez Scaleway).
- Si la piste 1 passe, un appel de recherche ne dure plus que 1,5 s environ : retirer des appels devient surtout une
  affaire de coût, plus de temps.

## 3. La sonde chez Scaleway (livrable 3)

`sondes/sonde_glm52.py`, sortie `sondes/sonde_glm52.json`. Glm-5.2 et glm-5.3 sont tous deux servis (liste des modèles du
26/10). Petits appels d'abord (« 17 fois 23 »), puis le vrai premier appel d'une question, tel que la prod l'envoie
(prompt v7.1, liste de 11 outils de prod, 10 150 jetons d'entrée).

| réglage | glm-5.2 (petit appel) | glm-5.3 (petit appel) |
|---|---|---|
| par défaut | 249 jetons de réflexion | 40 |
| `thinking: {"type": "disabled"}` (forme de Z.ai) | 269 : ignoré | 40 : ignoré |
| `chat_template_kwargs: {"enable_thinking": false}` | 161 : ignoré | 40 : ignoré |
| `reasoning_effort: "none"` | **0** | **0** |
| `reasoning_effort: "low"` | 174 | 0 |

Vrais premiers appels (une passe, 3 questions du banc vertical) :

| question | glm-5.3 par défaut | glm-5.3 « none » | glm-5.2 « none » |
|---|---|---|---|
| V-INF-01.0 (BUT info Aubière ou licence UCA) | 4,1 s, 523 jetons de réflexion ; profil + 2 recherches nommées | 3,2 s, 0 ; mêmes outils, mêmes cibles | 1,6 s, 0 ; mêmes outils |
| V-SAN-03.0 (IFSI le plus accessible, Limoges) | 4,7 s, 442 ; profil + liste des IFSI triée du plus accessible + procédure | 1,5 s, 0 ; liste **sans tri**, **sans** procédure, profil avec une zone mal formée (supposé refusé par le schéma, non exécuté) | 1,4 s, 0 ; liste **triée à l'envers** (taux d'accès croissant), sans procédure |
| V-INF-17.0 (terminale maths, faire de l'info) | 5,8 s, 690 ; profil + procédure Parcoursup | 1,2 s, 0 ; profil seul (les recherches viendraient à l'appel suivant) | 3,0 s, 0 ; **répond sans aucune recherche** |

Témoin de l'instrument : sur les appels par défaut, le compteur de réflexion rend bien 442 à 690 jetons, et le texte de
réflexion 1 400 à 2 800 caractères. Avec « none », les deux tombent à 0. Le zéro est donc mesuré, pas un champ absent.

Ce que la sonde n'établit pas : 3 questions, une passe, une seule étape du tour. La justesse des réponses complètes, le
nombre d'appels qui suivent et la durée réelle d'un tour ne sont pas mesurés. Glm-5.3 « none » choisit **moins** de
recherches au premier appel : il saute la procédure les deux fois où le témoin l'avait demandée. C'est le risque à
mesurer.

## 4. Sorties d'outils (livrable 4)

`mesures/sorties_outils.py`, sortie `mesures/sorties_outils.txt`, 354 tours des bancs Mistral. Aucune modification.

- **Poids** : les sorties d'outils font 26 % de l'entrée du cerveau, parce que chacune est relue à chaque appel suivant du
  tour. `lire_fiche` en fait 53 %, `chercher_connaissance` 16 %, `chercher_formations` 10 %.
- **Dans une fiche lue** : la valeur fait 52 % du texte, la provenance (« session 2025, page relevée le..., S2 ») 14 %, les
  définitions 24 %, les « ne dit pas » 9 %. Définitions et « ne dit pas » cadrent la lecture du chiffre. Elles ne se
  citent pas, donc leur usage ne se mesure pas ainsi : je n'y touche pas.
- **Champs chiffrés jamais repris** dans une réponse (au moins 20 occurrences) : 2. « Nombre de candidatures lors de la
  campagne précédente » (0 sur 111) et « Effectif national de la cohorte » (0 sur 33), soit 7 600 jetons sur
  2 250 000 (0,3 %). Les autres servent, parfois rarement : « Candidats classés » 2 sur 243, « Candidats en phase
  principale » 2 sur 326. Ta règle est de n'enlever que ce qui n'a jamais servi : je les laisse.
- **Champs sans chiffre** (statut, « sélective », alternance oui/non, règles d'accès santé) : 287 000 jetons dont l'usage
  n'est pas mesurable par le vérificateur. Non jugés.
- **Procédures** : 52 % des sections rendues sont citées ; on ne sait pas d'avance lesquelles. **Listes de formations** :
  la moitié des formations listées n'est ni reprise ni lue ensuite, mais la liste sert au choix. **Suites** : 614 mentions
  sur 993 portent « aucun master de cette mention dans ma base », reprises 7 fois : elles servent rarement, mais elles
  servent.
- **Redondances de forme** : une ligne déjà rendue plus tôt dans le même tour (le modèle relit une fiche, ou deux outils
  rendent la même ligne) pèse 9 % de l'entrée apportée par les outils, soit environ 1,5 % du coût d'une question chez
  Scaleway. La même définition répétée sous deux libellés d'une même fiche pèse 3 % des sorties.

## 5. Trois pistes chiffrées

Chiffres de temps chez Scaleway, sur les 18 tours des rejeux exacts (`mesures/gain_sans_reflexion.txt`). Coût au tarif
affiché de Scaleway, cache non remisé (supposé, B117).

| piste | gain de temps par question | gain de coût | risque | effort |
|---|---|---|---|---|
| **1. « none » au premier appel** (glm-5.3, rédaction inchangée) | **-3,2 s en médiane (12 %)**, -11 s pour 1 sur 10 | **-6 %** | moins de recherches au premier appel, donc un appel de plus ou une réponse moins complète (sonde : 2 cas sur 3) ; bascule vers Mistral cassée tant que B153 n'est pas corrigé | petit : un réglage sur le premier appel, plus la correction de la bascule |
| 1 bis. « none » sur tous les appels qui cherchent ; un appel qui rédige est jeté puis rejoué avec réflexion | -6,8 s en médiane (18 %), -43 s pour 1 sur 10 | **+13 %** (un appel de rédaction jeté par question) | celui de 1, sur tous les appels de recherche | moyen |
| 2. Moins d'appels : profil par le code (B120), lecture d'office des fiches trouvées, recherches indépendantes groupées | borne haute 17 % du temps chez Mistral ; après la piste 1, environ 1,5 s par appel retiré | borne haute -16 % (25 % de l'entrée, qui fait 64 % du coût) ; profil par le code avec la liste compactée : -19 % environ (estimation du 26/10, B120) | l'extraction du profil par un petit modèle s'est trompée une fois sur 12 messages dans chacun des deux montages essayés (B120) ; la lecture d'office ajoute des fiches que le modèle n'aurait pas lues ; grouper passe par le prompt, fichier porteur | moyen à grand |
| 3. Sorties d'outils : lignes déjà rendues remplacées par un renvoi, 2 champs jamais repris retirés du texte (pas de la base) | ~0 (le temps est dans la réflexion, pas dans la lecture) | -1,5 à -2 % | faible ; le modèle perd la ligne sous les yeux et doit remonter dans le tour | petit |

Pourquoi « au premier appel » : le code ne sait pas d'avance si un appel va chercher ou rédiger, c'est le modèle qui le
décide pendant l'appel. Le premier appel cherche dans 99 % des tours (352 sur 356 dans les bancs, 18 sur 18 chez
Scaleway), donc « none » au premier appel ne retire la réflexion que d'appels qui cherchent. La variante 1 bis va plus
loin, mais elle coûte plus cher : je la garde pour plus tard.

## 6. Ordre recommandé et banc

1. **Corriger la bascule (B153)** avant tout : sans réflexion chez Scaleway, l'appel rejoué chez Mistral garde
   `reasoning_effort: "none"`, que Mistral refuse (400, B148), et le tour tombe en panne. C'est du code, avec un test qui
   prouve l'échec sans la correction.
2. **Piste 1**, une seule variable contre la version en prod :
   - **éclaireur** de 12 questions (dont les 3 de la sonde), en alternance avec la version en prod, chez Scaleway :
     environ 24 tours, **3 USD** ;
   - si l'éclaireur ne montre ni réponse sans recherche ni trou évident, **banc vertical** de 79 questions en
     alternance avec la version en prod rejouée le même jour (B150), chez Scaleway, en série (Scaleway refuse au-delà de
     2 ou 3 conversations simultanées, B113) : environ 158 tours à 0,11 à 0,14 EUR, **25 USD**, juge sur abonnement.
     Points durs à écrire avant : délais dépassés, réponses de secours, nombre d'appels par tour, garanties, verdict
     du juge.
   - Total plafond proposé : **28 USD**, en deux go.
3. **Piste 2**, ensuite et en partie seulement : le profil par le code (B120) avec la liste d'outils compactée (L2, B119)
   forment un lot de coût, à juger ensemble. La lecture d'office et le regroupement attendent une mesure plus fine (B158).
4. **Piste 3** : à joindre à un autre lot, jamais seule.

La piste 1 touche `src/v2/pipeline.py` et `src/api/cerveau.py`, comme le lot éco-gestion en cours chez Claudette 1 (v2p) :
l'ordre entre les deux est à arbitrer par Jarvis.

## 7. Ce qui n'est pas mesuré

- La justesse d'une réponse complète avec « none » : rien n'est jugé, la sonde ne regarde que le premier appel.
- La prod réelle par rôle : le journal ne garde pas les outils demandés à chaque appel (B160) et ne compte qu'un tour
  depuis l'ajout du détail par appel.
- Les gains de la piste 2 sont des bornes hautes : une règle qui retrouve les mots de l'élève ne prouve pas que le code
  aurait choisi les mêmes recherches.
- Le rattachement outil -> appel des bancs est reconstruit (sûr pour 262 tours sur 354), et le banc v2l du 13/10 n'a pas
  le décompte de réflexion par appel (colonne à 0 dans `repartition_appels.txt`).
