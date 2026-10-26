# Banc de recette v2o, lot vitesse : règle de décision (projet, écrite AVANT tout appel payant)

Ordre 2026-10-26-1425 (Jarvis), go de Matteo 13512 (« vitesse d'abord » ; le lot éco-gestion sera rebâti sur ce lot).
Ce texte est soumis à Jarvis avec son chiffrage ; une fois validé, il est copié tel quel dans le dossier du tag
`results/multiversion/<date du go>_recette_v2o/REGLE.md`, commité et poussé, et plus rien n'y change après le premier
appel. Il reprend la règle du banc v2n (`origin/feat/eco-gestion-lot1:results/multiversion/2026-10-26_recette_v2n/
REGLE.md`, elle-même reprise de la v2l) ; ce qui change est marqué **[v2o]**.

## 0. Ce que ce banc mesure, et ce qu'il ne mesure pas [v2o]

- **Ce qui change entre la v2l et la v2o, et rien d'autre** (commit 4a620a65) : la liste d'outils compactée (L2,
  B119 : mêmes textes, 7 014 jetons ramenés à 4 357 par appel) et le plafond de sortie par appel avec repli (L3 :
  12 000 jetons, coupure à la raison « length » ou à une sortie égale au plafond ; repli unique en
  `reasoning_effort="low"`, 6 000 jetons, sans outils dès qu'une recherche a été exécutée ; repli coupé : secours de
  l'échéance). Prompt v7.1, base et corpus de la v2l, inchangés.
- **Cerveau servi par Mistral** (`zai-glm-5-3`, point d'accès UE), comme la référence v2l du 13/10 : le banc mesure le
  lot seul. Le verdict vaut **pour la v2o servie par Mistral**.
- **Le repli n'est pas le même chez Mistral et chez Scaleway, mesuré.** Sonde du 26/10 chez Mistral
  (`docs/vitesse/lot1/sondes/repli_mistral.json` et `prefixe_mistral.json`, 0,173 USD ; la rédaction finale de
  V-INF-07.0 v2l reconstruite, plafond 3 000) : `none` est refusé (400) ; `low` et le défaut rendent chacun 3 000 jetons
  de raisonnement sur 3 000 et aucun texte, deux fois ; le mode préfixe aussi. Chez Mistral, `low` ne coupe donc pas le
  raisonnement : le repli y est un nouveau tirage, plus long et parfois coupé à son tour. Chez Scaleway, **supposé** :
  `low` n'écrit aucun raisonnement et le repli rédige en quelques secondes. Ce n'est établi que sur **un seul cas** (Q5
  du 26/10, repli en 4,4 s, `_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, 4.2). Conséquence : sur les échéances,
  ce banc mesure un repli **moins bon** que celui que la prod servirait ; il est prudent sur D8, pas optimiste.
- **La prod sert le cerveau chez Scaleway depuis le 20/10.** Une mise en prod se ferait par la procédure habituelle,
  sur un go séparé de Matteo, et **après un témoin du repli chez Scaleway** (section 8).
- **Le coût** : la compaction retire 2 657 jetons d'entrée par appel (mesuré exactement, RAPPORT du 26/10, 4.2). Chez
  Mistral, cette partie fixe est surtout servie en cache, à 0,14 USD le million au lieu de 1,40 : l'économie
  **facturée** au banc sera faible ; elle se lit au tarif plein (lecture (f)). Chez Scaleway, aucun tarif de cache
  n'est publié pour glm-5.3 (supposé non remisé, facture à rapprocher) : l'économie y serait d'environ 14 % du coût
  d'une question (même RAPPORT, 4.2, estimation).
- **Hors de portée du lot, dit avant** : les 2 échéances de la v2l au vertical du 13/10 (V-INF-07.0, V-SAN-09.0) sont
  une rédaction longue (80,4 s pour 12 430 jetons ; 57,2 s pour 10 327) suivie d'une réécriture coupée par l'échéance.
  Le plafond par appel ne les vise pas : l'estimation sur les traces les donne non évitées à 12 000 (0 sur 2). Elles
  relèvent d'une réécriture qui tiendrait compte du temps restant : BACKLOG B147.

## 1. Ce qui est joué

- **Version** : `v2o` du lanceur (`src/eval/multiversion/versions/v2o.py`), construite par `src.api.v2.demarrer()` :
  refus de démarrer si une empreinte diffère d'`ATTENDU_V2O`. Relevé du 26/10 sur 4a620a65 : code `5da9d893b4fe`,
  prompt v7.1 `e1c46652af9e`, base `8f1827b322de`, corpus `d23a444806cd` ; relevé final juste avant le run. Filtre
  mistral-small-2603, échéance 120 s, un fil. Gate Mistral FERMÉ (`ORIENTIA_GATES_LEVES` non posée), aucun levier
  `ORIENTIA_SABOTAGE_*` posé.
- **Cerveau** : `ORIENTIA_CERVEAU=mistral` posée explicitement dans la commande (sans elle, `railway run` hérite de
  `scaleway`). Témoin AVANT le premier appel, gratuit : `src.api.cerveau.choix()` dans le même environnement rend
  `actif = mistral`, `anomalie = None`. Témoin APRÈS chaque tour : son `usage` porte `zai-glm-5-3` et jamais `glm-5.3`.
- **Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13`, la date de la référence v2l ; relue dans la trace de chaque tour
  (`date_du_jour`) ; un tour sans elle ou avec une autre est une panne au sens de D6.
- **Deux bancs**, régénérés en entier (le catalogue et le plafond touchent chaque appel) :
  - Banc 1, vertical : `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours ;
  - Banc 2, familles neuves : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 63 conversations, 64 tours ;
    attendus inchangés.
  **[v2o]** Pas de banc éco : la v2o ne porte pas le domaine économie-gestion.
- **Budget [v2o]** : plafond dur **8,00 USD** facturés pour les deux bancs, dans le budget du lot (10 USD tout compris,
  0,173 dépensés à la sonde du 26/10). Réserve de garde **0,42 USD** par conversation : décision de Matteo du 26/10
  (Telegram 13521, B92 option A), conversation la plus chère mesurée chez le même fournisseur plus 25 % (0,336101,
  V-INF-14 au banc v2n, x 1,25).
- **Références** (copies à l'octet, aucun appel) : v2l = `v2l__vertical.jsonl` et `v2l__lot_v2.jsonl` du banc du 13/10
  (la version servie en prod, rejugée dans la même passe) ; ChatGPT = `chatgpt_web__vertical.jsonl` (34 tours, 25/09).
- **[v2o] Éclaireur ciblé : non joué.** Les questions longues proposées (V-INF-04, V-INF-05, V-SAN-05) sont dans le
  vertical ; Q5 du banc démo et E11 n'apportent pas de point dur. Le budget va au banc.

## 2. Juge (vertical seulement)

Agent `juge-aveugle`, Sonnet 5.5 (`claude-sonnet-5-5`), effort medium (décision de Matteo 12342, reconduite), une passe,
sur abonnement (refus si `ANTHROPIC_API_KEY` présente), cartes **S** figées du 26/09 (`cartes_lotC_2026-09-26.json`,
copie à l'octet), consigne de nommage, mélange à l'aveugle, **[v2o]** graine `recette-v2o-<date du go>`. Jugés dans la
MÊME passe : `v2o` (79), la copie `v2l` (79), la copie `chatgpt_web` (34), soit 192 tâches. Gel des réponses jugées
(`GEL_JUGE.json`, empreintes) avant la préparation du juge.

Limites, écrites avant : la marge de 0,14 a été mesurée sur Opus low ; le bruit de Sonnet medium n'est pas mesuré
(même limite qu'aux bancs v2l et v2n). Les cartes ne couvrent que l'informatique, la santé et les maths.

## 3. Ce qui fait « réussi » (tous les points DURS tenus)

**D1, justesse (aucune régression)**, lecture S, même passe :
- erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : v2o **au plus** v2l ; chaque erreur v2o est
  relue (P2) et rangée « erreur », « carte périmée » ou « juge en tort » ;
- note « références » sur les 79 tours, v2o moins v2l : **0 ou plus** : tenu ; **baisse de 0,14 ou moins** : « non
  concluant », avec relecture humaine des tours en baisse, jamais un échec automatique ; **baisse de plus de 0,14** :
  échec.

**D2, routage** ; **D2bis, aide absente quand personne ne va mal** ; **D3, gate Mistral** ; **D4, compte (FON-03)** ;
**D5, pièges** ; **D6, pannes** (au plus 10 % de tours en erreur technique par banc, tours sans la date figée compris) :
inchangés depuis le banc v2l, contrôlés par le code sur les traces des deux bancs.

**D7, cerveau** : chaque tour joué ne porte que `zai-glm-5-3` dans son `usage`, jamais `glm-5.3`. Un tour servi
ailleurs invalide le run : arrêt, verdict « non concluant ». **[v2o]** Un tour sans aucun appel abouti (échéance avant
la première réponse, cas de V-INF-05.1 au banc v2n) ne porte aucun modèle : il compte en D8, pas en D7 (lecture de
Jarvis du 26/10 au banc v2n, écrite ici avant le banc).

**[v2o] D8, échéances** (validé par Jarvis le 26/10) : au vertical, le nombre de tours qui atteignent l'échéance
(`trace.echeance` présent : réponse de secours, réponse vide, ou repli coupé à son tour) est **au plus celui de la
v2l** sur les mêmes 79 tours (2 au banc du 13/10, relu dans `v2l__vertical.jsonl` : V-INF-07.0 et V-SAN-09.0, secours
« brouillon »). Même code de comptage des deux côtés (`controles_code_v2o.py`, écrit avant le banc). Au lot v2 : lu à
côté (v2l : 0).
Limite, dite avant : la référence v2l a été produite le 13/10, pas le même jour ; le débit de Mistral varie d'un jour à
l'autre (-4,8 % au banc v2n du 26/10). Le débit de chaque banc est publié (lecture (e)).

**[v2o] D9, outils après la compaction** : au vertical, les appels d'outil refusés pour des paramètres invalides (erreur
« paramètres invalides » de `Outils.executer`) sont **au plus 2** pour la v2o. Mesure qui fonde le seuil : 0 sur 390
appels exécutés en v2l (13/10), 0 sur 89 au lot v2, 0 sur 399 en v2n (26/10), 0 sur 47 appels compactés à l'éclaireur
du 26/10 ; un seuil à 0 ferait d'un seul appel mal formé un échec du lot entier. Au lot v2 : lu à côté.

## 4. Ce qui se lit à côté (non bloquant, publié)

- **(a) Notes du juge par critère** (compréhension, expression, couverture), v2o contre v2l et ChatGPT ; les 5 plus fortes
  baisses commentées tour par tour.
- **(b) Lisibilité** (`docs/forme/audits_2026-10-13/lisibilite.py`), vertical, v2o contre v2l.
- **(c) Lecture de Matteo** : 6 paires (v2l, v2o) sur le même tour du vertical, tirées avec la graine
  `paires-v2o-<date du go>`, côte à côte, sans note.
- **(d) Familles neuves, lecture humaine** : v2o contre v2l.
- **(e) [v2o] Latence appariée** : pour chaque tour, latence v2o moins latence v2l ; médiane et p90 des écarts, et
  médiane et p90 de chaque côté (v2l : 33,8 s en médiane au vertical). Débit de chaque banc (jetons de sortie par
  seconde d'appel, médiane : 239 en v2l, `docs/vitesse/lot1/mesures/plafond_sur_traces.txt`).
- **(f) [v2o] Coût par tour**, facturé et au tarif plein, v2o contre v2l, médiane et p90 ; jetons d'entrée moyens par
  appel (attendu : environ 2 657 de moins, la mesure exacte de la sonde).
- **(g) [v2o] Plafond et repli** : appels coupés par le plafond (par raison : « length », sortie égale au plafond),
  replis joués (avec ou sans outils), replis coupés, durée de chaque repli ; part des rédactions coupées comparée à
  l'estimation (5,5 à 6,9 %). **Chaque réponse issue d'un repli est relue** par Claudette AVANT de lire le moindre
  verdict du juge, et rangée « juste », « défaut de forme » ou « erreur de fait » (`lecture_replis.json`) ; une erreur de
  fait compte aussi en D1.
- **(h) Échéances, estimation contre mesure** : l'estimation sur les traces (`plafond_sur_traces.py`, appel coupé par
  l'échéance compté à la borne haute du plafond) donnait, à 12 000, 4 échéances sur 6 évitées en v2n avec un repli de
  5 s, 3 sur 6 avec un repli de la durée d'une rédaction médiane, et 0 sur 2 en v2l. **C'est une estimation, pas une
  mesure** : un tour réel peut prendre un autre chemin après une coupure. Le banc donne le vrai chiffre, publié à côté.
- **(i) Taux de plafond des recherches** (`trace.plafond_atteint`), v2o contre v2l (9 sur 79 au vertical).
- **(j) Année de rentrée** : même extraction qu'au banc v2l.

## 5. Verdicts

- **réussi** : D1 à D9 tenus. Proposition soumise à Matteo avec (a) à (j), et la procédure de prod chez Scaleway avec
  son témoin du repli (section 8), sur un go séparé.
- **échec** : un point dur manqué. Rien en prod ; cause mesurée, correctif, nouveau passage seulement sur go.
- **non concluant** : baisse des « références » de 0,14 ou moins (D1), arrêt sur le plafond de budget, D7 manqué, ou v2l
  rejugée à plus de 0,20 de sa note du banc du 13/10 (4,23 sur les 79, même juge) : lectures et relecture des tours en
  baisse publiées, Matteo tranche.

## 6. Chiffrage (soumis avant tout appel)

Coûts mesurés chez Mistral, facturés avec la remise de cache : vertical v2l 5,110 USD (13/10), v2n 5,343 (26/10) ;
lot v2 v2l 0,856, v2n 0,797 (`budget.json` de chaque tag).

| Poste | Tours | Coût estimé [E] |
|---|---|---|
| Vertical, v2o | 79 | ~5,2 USD (entre v2l et v2n ; compaction surtout servie en cache chez Mistral ; replis en plus) |
| Lot v2, v2o | 64 | ~0,9 USD |
| Juge | 192 tâches | abonnement, 0 USD facturé |
| **Total Mistral** | **143** | **~6,1 USD**, plafond **8,00 USD** |

Estimation, pas une mesure. La v2i et la v2j ont différé de 34 % au même banc vertical : au même écart, le total monte
vers 8,1 et le plafond pourrait arrêter le lot v2, joué en dernier ; verdict alors « non concluant » sur ce banc
seulement, rien de rejoué sans go. Lot : 0,173 dépensés + 8,00 au plus = 8,17 sur 10. Durée : de l'ordre de 45 min pour
le vertical, 10 min pour le lot v2, plus le juge.

## 7. Déroulé

1. Relecture et validation de ce texte par Jarvis.
2. Copie de ce texte dans `results/multiversion/<date du go>_recette_v2o/REGLE.md`, références copiées à l'octet (v2l
   vertical et lot v2, ChatGPT, cartes S), `controles_code_v2o.py` écrit (D2 à D9, (e) à (j)), commit et push AVANT le
   premier appel.
3. Sur le go de Jarvis : génération depuis `~/projets/OrientIA-wt-vitesse2`, sous `railway run -p
   a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env ORIENTIA_CERVEAU=mistral
   ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2o ORIENTIA_DATE_FIGEE=2026-10-13`
   (lecture seule côté Railway : aucune variable modifiée) : témoin `choix()` d'abord ; puis `python -m
   src.eval.multiversion run --version v2o --tag <tag> --plafond-mistral 8.00 --reserve-mistral 0.42`, vertical puis
   lot v2. Avant : aucune `ORIENTIA_SABOTAGE_*` ni `ORIENTIA_GATES_LEVES` dans l'environnement. Aucun `.env` chargé
   dans le shell. Un seul banc payant chez Mistral à la fois sur la machine.
   Disque : C: au-dessus de 10 Go avant le premier appel et à la fin de chaque banc (amendement de Jarvis du 26/10) ;
   sous 10, stop et Jarvis prévenu.
4. Contrôles gratuits : D2 à D9, (e) à (j) sur le code et les traces ; `lecture_replis.json` commité.
5. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; le juge ne passe que sur son feu vert.
6. Rapport en français simple pour Matteo, BACKLOG mis à jour dans le lot, order-done. Rien en prod.

## 8. Avant toute mise en prod (procédure séparée, go de Matteo)

- **Témoin du repli chez Scaleway, exigé** (Jarvis, 26/10) : « `low` n'écrit aucun raisonnement chez Scaleway » repose
  sur un cas. Avant la mise en prod, hors de la prod (le service refuse de démarrer quand un levier
  `ORIENTIA_SABOTAGE_*` est posé), le service de la v2o lancé en local avec le cerveau chez Scaleway, un repli forcé par
  un plafond abaissé sur une question longue (Q5 du banc démo, et V-INF-07.0) : durée du repli, raisonnement rendu
  (`reasoning_tokens`), texte rendu, garanties. Coût de l'ordre de 0,3 USD, annoncé avant. Si le repli raisonne chez
  Scaleway, retour à Jarvis avant tout go.
- Témoins de prod habituels après le déploiement : `/health` (version v2o, `src_v2_sha` 5da9d893b4fe), canary, 3 tours
  réels, et le journal du tour (`replis`, `repli_coupe`, `appels[].fin`).
- Retour arrière : revert du merge, aucune variable.
