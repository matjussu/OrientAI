# B685 : un Mistral principal muet ou lent bascule chez Scaleway, mesure et conception du 24/11/2026

Ordre 2026-11-24-1805 (Matteo 16006 : « B685 ce soir »). Conception envoyée à Jarvis avant le code, go de Jarvis le
24/11 vers 18h08, sonde payante sur son accord (plafond 0,05 USD). Code : `src/api/flux_mistral.py`,
`src/api/cerveau.py`, `src/api/v2.py`. Tests : `tests/api/test_flux_mistral.py`.

## 1. Le défaut

Le 24/11 à midi, le tour témoin `bts_info` a passé 171,03 s sur un seul appel au cerveau chez Mistral (sortie 1 486
jetons, environ 8,7 jetons par seconde), puis un `ReadTimeout` sur l'appel suivant : secours de l'échéance à 199,7 s,
sans bascule (`results/demo/2026-11-24-cerveau-mistral-prod-temoins/RAPPORT.md`). C'était la règle : pas de rejeu sur
un dépassement de temps (P1), et le silence de 15 s (B172) n'existait que sous le SDK de Scaleway. Sans flux, le client
ne voit rien avant la réponse complète : une panne lente, une panne muette et une longue réflexion se ressemblent
jusqu'à l'échéance.

## 2. Données (0 USD)

Instrument : `debits.py` (ce dossier), sortie dans `debits_sortie.txt` (liste des fichiers lus comprise).

- **Sans flux** : 512 appels uniques de GLM chez Mistral (652 lus dans 17 fichiers de bancs v2w du 15 au 24/11, dont
  le banc de Claudette 1 du 24/11, 13h55 à 14h20 ; dédoublonnés par question, durée et jetons : le banc du 24/11 figure
  dans deux worktrees, et les tours « servie » du train 1 recopient le 16/11). Débit = sortie / durée, premier octet
  compris : médiane 159,3 jetons par seconde, p5 35,3, minimum 4,2.
- **En flux** : 77 appels de GLM chez Mistral au rejeu du 20/10
  (`~/projets/_orientai-ref/diagnostic-latence-2026-10-20/rejeu*/tours_*.jsonl`, hors dépôt), dont 75 aboutis.
  Premier octet : 12,0 s au plus (`docs/fiabilite/b172/MESURE.md`, section 2). Débit APRÈS le premier octet : 38,2
  jetons par seconde au plus bas. Les 2 non aboutis sont coupés à l'échéance par l'instrument, qui n'a alors rien
  relevé du flux : on ne sait pas s'ils écrivaient.
- **Caractères par jeton** : médiane 3,87 sur 37 appels du rejeu du 20/10 (caractères de raisonnement sur jetons de
  raisonnement), de 2,88 à 4,48.

Ce que montrent les appels lents : les 8 appels du 24/11 sous 15 jetons par seconde (4,2 à 14,4) sont tous à sortie
courte, 127 à 2 992 jetons : 207,1 s pour 2 992 (FJ-02), 122,5 s pour 510 (FJ-05), 111,7 s pour 627 (FJ-03), le témoin
de midi 171 s pour 1 486. Même motif le 16/11 (Q09 : 102,5 s pour 426). Les longues réflexions normales vont vite :
145,2 s pour 15 639 jetons (107,7 par seconde), 111,8 s pour 22 737 (203,3), 4e témoin du 24/11 70,4 s pour 13 466
(191). **La durée ne sépare pas une panne d'une réflexion ; le débit sépare tout ce qu'on a vu**, avec un trou entre
14,4 (le plus rapide des lents, premier octet compris) et 38,2 (le plus lent des normaux en flux, premier octet exclu).

## 3. Les trois options comparées

| option | bascules à tort sur nos données | appels lents attrapés | verdict |
|---|---|---|---|
| plafond par appel avec bascule | à 60 s : 20 coupés dont 13 réflexions normales (débit >= 38) ; à 90 s : 10 dont 4 ; à 120 s : 4 dont 2 | à 90 s : 5 des lents | **rejeté** : il coupe précisément les réflexions qui ont besoin de leur temps |
| silence seul (15 s) | 0 sur 75 appels en flux (premier octet max 12,0 s) | ceux qui seraient muets ; nos données sans flux ne disent pas si les lents l'étaient | nécessaire, pas suffisant |
| débit minimal sur une fenêtre glissante | 0 sur 75 appels en flux (plus bas 38,2) | les 8 du 24/11 et Q09 du 16/11, s'ils étaient lents de bout en bout | **retenu, avec le silence** |

Comptes de la ligne « plafond » : `debits_sortie.txt`, section « options ». Le premier envoi de la conception à Jarvis
donnait 26 dont 18 à 60 s et 14 dont 7 à 90 s, comptés avant dédoublonnage ; la conclusion ne change pas.

## 4. Mécanisme retenu

1. Le transport en flux de B172 se pose aussi sous le SDK de Mistral (`TransportFluxMistral`), sous Mistral principal
   avec Scaleway en secours seulement, et pour les seuls POST `chat/completions` du modèle du cerveau : le filtre
   (`mistral-small`) et l'embedding traversent tels quels.
2. **Silence** : 15 s (`SILENCE_S`), au-dessus du plus long premier octet mesuré chez Mistral en flux (12,0 s).
3. **Débit** : à partir de 20 s après le premier octet, à chaque paquet reçu, moins de 1 548 caractères (texte,
   raisonnement, arguments d'outils) sur les 20 dernières secondes lève `FournisseurLent`. 1 548 = 20 jetons par
   seconde x 20 s x 3,87. Aux bornes du ratio : un appel normal à 38,2 jetons par seconde rend au moins 2 200
   caractères en 20 s (2,88 par jeton) ; un appel à 14,4 en rend au plus 1 290 (4,48 par jeton).
4. **Bascule collante** : après un silence ou une lenteur, les appels suivants du même tour vont directement chez
   Scaleway. La lenteur dure : le banc de Claudette 1 l'a eue de 13h55 à 14h20, FJ-03 a eu trois appels lents et FJ-04
   deux dans la même question, les deux premiers témoins de midi étaient lents. Le 429 et le 5xx gardent la règle
   appel par appel. Effet de bord : la règle est générique, donc sous Scaleway principal (non servi aujourd'hui), un
   Scaleway muet colle aussi.
5. Inchangé : un flux qui écrit au moins à ce débit jusqu'à l'échéance reste un dépassement de temps, sans bascule (P1,
   emballement). Scaleway en secours garde son silence de 15 s, sans débit minimal (rien derrière lui).

6. **Temps actif** (relecture indépendante du 24/11, point 1) : la fenêtre se mesure en temps actif, où un trou entre
   deux paquets ne compte que pour 2 s au plus (`TROU_S`). Un trou relève du silence, déjà surveillé à 15 s ; le débit
   ne juge que le temps où les octets arrivent. Sans cela, au débit normal le plus bas (38,2 jetons par seconde, environ
   148 caractères par seconde), une pause de P secondes faisait basculer dès que 148 x (20 - P) < 1 548, soit P > 9,5 s
   (simulation du relecteur : 25 s de raisonnement puis 12 s de pause, 1 264 caractères sur 20 s, bascule à tort).
   Avec 2 s : il reste au moins 148 x 18 = 2 664 caractères après une pause de durée quelconque, et il faudrait cinq
   trous de plus de 2 s dans 20 s actives pour basculer. Ce que le temps actif laisse passer (contre-relecture du
   24/11, mesurée par le relecteur) : un trou de 2 à 15 s ne compte que pour 2 s, donc 11 paquets tiennent dans une
   fenêtre de 20 s actives (ses deux bornes comprises), et des rafales d'au moins 141 caractères (environ 36 jetons)
   espacées de moins de 15 s y échappent quel que soit leur débit réel : 154 caractères toutes les 5 s (8 jetons par
   seconde) ne basculaient jamais sur 200 s. La taille des paquets d'un appel LENT n'est pas mesurée (la sonde, 3,3 à
   3,5 jetons par paquet, vient d'appels rapides) : la brèche se ferme par le point 10, pas par une hypothèse sur les
   paquets. Le premier envoi de ce point annonçait 155 caractères ; le bon compte est 141 (borne de fenêtre comprise).
7. **Après la raison de fin, plus aucun contrôle** (point 2) : le dernier morceau peut arriver après une pause, et
   l'usage de Scaleway arrive dans un morceau à part ; une réponse finie n'est jamais jetée ni payée deux fois.
8. **Un secours qui échoue rend le tour au principal** (point 3) : sous collant, Mistral lent une fois puis Scaleway en
   503 faisait échouer le tour, les nouveaux essais du pipeline (jusqu'à 3, `src/v2/pipeline.py`, `_appel`) restant chez
   le secours. Coût mesuré : 3 lignes et un test ; le nouvel essai retente Mistral, qui peut rebasculer après une
   fenêtre. Le cas « Scaleway principal muet » (collant aussi, B709) est documenté, non servi.
9. **Battement et morceau illisible** (point 4) : une ligne `data:` vide est ignorée (SSE permet un battement : des
   octets arrivent, rien à lire ; le silence se remet à zéro, le débit de Mistral continue de juger) ; un morceau qui
   n'est pas un objet JSON lève `RemoteProtocolError`, une erreur de transport qui bascule : la demande se rejoue
   entière chez l'autre fournisseur, rien n'a été écrit à l'élève. Avant, `ValueError` ou `AttributeError` coupaient le
   tour sans bascule. Choix : basculer plutôt qu'ignorer un morceau illisible, parce qu'un morceau ignoré peut porter un
   bout de réponse ou d'appel d'outil, et que le rassemblement rendrait alors une réponse fausse sans erreur.

10. **Plancher en temps réel** (contre-relecture du 24/11) : à partir de 60 s après le premier octet, moins de 2 322
   caractères (10 jetons par seconde x 60 s x 3,87) sur les 60 dernières secondes RÉELLES lève aussi `FournisseurLent`,
   quelle que soit la forme des paquets. Ce qui ne le franchit pas : une pause de 15 s (au-delà, le silence coupe) au
   débit normal le plus bas laisse 148 x 45 = 6 660 caractères ; il faudrait plus de 44 s de trous dans 60 s. Sur les 20
   appels de 60 s ou plus de la mesure (sans flux, dédoublonnés), seuls 4 sont sous 10 jetons par seconde en moyenne :
   les lents du 16/11 (Q09, 4,2) et du 24/11 (FJ-05 4,2, FJ-03 5,6, FJ-01 6,2) ; le suivant est à 13,2 (FJ-04, même banc
   lent) ; toutes les réflexions normales sont au-dessus de 40. Levier `plancher_reel_ignore`. Tests : rafales de 160
   caractères toutes les 5 s et toutes les 14 s, coupées vers 60 s ; réflexion normale à 38,2 jetons par seconde avec une
   pause de 14 s toutes les 20 s, non coupée.

Témoins des corrections : `tests/api/test_flux_mistral.py`, tests `r1` à `r4`, `c1`, leviers `pause_comptee`,
`controle_apres_fin`, `collant_garde_apres_echec`. Joués aussi sur la version fautive 19e56027 (copie jetable par
`git archive`, nouveaux tests seuls) : 12 rouges sur 18 ; les 6 verts sont les variantes à levier (inconnu de l'ancien
code, qui garde donc l'ancien comportement), la connexion fermée et la fabrique sans secours, deux garanties qui
tenaient déjà (structurelles).

Journal : chaque appel à Mistral porte désormais `premier_octet_s`, `silence_max_s` et `fenetre_min_car` (le plus petit
nombre de caractères reçus sur une fenêtre entière ; absent si l'appel a fini avant la première fenêtre). `/health` :
l'actif porte `silence_s` et `debit` (`jetons_s`, `fenetre_s`, `caracteres_min`).

## 5. Sonde du 24/11 (environ 0,005 USD, accord de Jarvis, plafond 0,05)

`sonde/sonde_mistral_flux.py` : GLM chez Mistral (`api.eu.mistral.ai`), une demande avec outil et une de texte, chacune
sans flux (SDK de la prod) puis en flux brut SANS `stream_options`. Corps bruts dans
`tests/fixtures/b685_sonde_mistral/`. `sonde/comparer.py` : la réponse rassemblée passe par le SDK de la prod.

1. **L'usage arrive sans `stream_options`** : dans le dernier morceau (celui de `finish_reason`), suivi de `[DONE]`,
   avec `prompt_tokens_details.cached_tokens` et `completion_tokens_details.reasoning_tokens`. Premier octet 0,42 et
   0,31 s. Le rejeu du 20/10 ne l'envoyait pas non plus (`mesure_latence.py`, ligne 222) ; qu'il soit accepté n'est
   pas établi, et un 422 ne basculerait pas : le transport ne l'envoie pas.
2. **Même forme lue par le SDK** : `content` = `[ThinkChunk]` avec outil, `[ThinkChunk, TextChunk]` sans ;
   `tool_calls` identiques (`multiplier`, `'{"a": 17, "b": 23}'`, chaîne ; les morceaux suivants portent `name` vide) ;
   `detail_appel` avec les mêmes clés, toutes renseignées. Les nombres diffèrent d'un appel à l'autre (deux tirages),
   pas la forme.
3. **Le comparateur sait rougir** : avec le rassemblement de Scaleway (B172), qui ne lit pas les listes de Mistral, il
   dit ROUGE sur les deux cas (contenu vide avec outil, liste de chaînes sans). Repris en test
   (`test_m1_temoin_le_rassemblement_de_scaleway_donne_une_autre_forme`).

Un premier essai a planté dans l'enregistreur de la sonde (en-tête de compression recopié) après un appel déjà facturé,
compté dans les 0,005 USD.

## 6. Coût et temps

- **Temps gagné** : le témoin de midi aurait basculé vers 32 s au plus (premier octet, 12 s au pire, plus la fenêtre de
  20 s), avec environ 178 s pour Scaleway (appel médian 7 s), au lieu de « Je n'ai pas pu terminer ». FJ-02 : 207 s
  ramenés à environ 32 s.
- **Double paiement** : que Mistral facture un flux coupé n'est pas établi. Borne haute : toute l'entrée de l'appel
  coupé au plein tarif (médiane 10 323 jetons, max 28 960, à 1,40 USD par million : 0,014 à 0,041 USD), plus au plus
  environ 600 jetons de sortie (0,003). Une fois par tour au plus, grâce au collant ; plus l'écart de prix de Scaleway
  sur le reste du tour.

## 7. Ce que cette mesure n'établit pas

- **La variabilité à l'intérieur d'un appel Mistral normal** n'est mesurée que par des moyennes (75 appels en flux,
  débit moyen après le premier octet) ; le plus long silence entre deux morceaux n'est connu que chez Scaleway (0,68 s,
  sonde du 27/10). Une pause longue d'un appel normal, entre raisonnement et appel d'outil par exemple, n'est pas
  exclue. Pendant la surveillance de la semaine, les bascules pour lenteur se comptent à part, avec leur
  `fenetre_min_car` (procédure, section 6).
- **La forme de la lenteur du 24/11** : sans flux, on ne sait pas si ces appels étaient muets puis rapides, ou lents
  d'un bout à l'autre. Les deux sont couverts (silence, débit) ; une lenteur par à-coups (trous de moins de 15 s,
  paquets de plus de 40 jetons) ne l'est pas.
- **Un flux entre 10 et 20 jetons par seconde en rafales** de plus de 141 caractères espacées de 2 à 15 s échappe aux
  deux contrôles de débit : il n'est ni sous le plancher réel, ni vu par le temps actif. Non observé ; un tel flux rend
  une réponse de 1 500 jetons en 75 à 150 s.
- **Un flux de battements seuls** chez Scaleway (aucun contenu, des lignes `data:` vides) attend l'échéance : le silence
  se remet à zéro et Scaleway n'a pas de débit minimal (B708). Non observé.
- **La latence en flux contre sans flux chez Mistral** en prod : les témoins après déploiement la relèvent.
- **La facturation d'un flux coupé** (section 6).
