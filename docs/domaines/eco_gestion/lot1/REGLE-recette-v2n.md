# Banc de recette v2n : règle de décision (projet, écrite AVANT tout appel payant)

Ordre 2026-10-26-1205 (Jarvis), reprise du lot 1 éco-gestion (go de Matteo 13470 (b), budget du lot porté à 22 USD,
dont 2,315584 dépensés à l'éclaireur du 22/10). Ce texte est soumis à Jarvis avec son chiffrage ; une fois validé, il
est copié tel quel dans le dossier du tag `results/multiversion/<date du go>_recette_v2n/REGLE.md`, commité et poussé,
et plus rien n'y change après le premier appel. Il reprend la règle du banc v2l
(`results/multiversion/2026-10-13_recette_v2l/REGLE.md`) ; ce qui change est marqué **[v2n]**.

## 0. Ce que ce banc mesure, et ce qu'il ne mesure pas [v2n]

- **Cerveau servi par Mistral** (`zai-glm-5-3`, point d'accès UE), décision de Jarvis du 26/10 (option 2) : la
  référence, les réponses v2l du 13/10, a été produite par Mistral ; jouer la v2n chez le même fournisseur fait
  mesurer le lot seul. Le verdict vaut **pour le lot sur glm-5.3 servi par Mistral**.
- **La prod sert le cerveau chez Scaleway depuis le 20/10.** L'effet du fournisseur a son propre banc (20/10). Les 16
  questions éco ont déjà été jouées chez Scaleway, telles que servies, par l'éclaireur du 22/10
  (`results/demo/2026-10-22-eco-eclaireur/RAPPORT.md`, K1 à K10). Une mise en prod se ferait chez Scaleway, par la
  procédure habituelle et ses témoins de prod, sur un go séparé.

## 1. Ce qui est joué

- **Version** : `v2n` du lanceur (`src/eval/multiversion/versions/v2n.py`), construite par `src.api.v2.demarrer()` :
  refus de démarrer si une empreinte diffère d'`ATTENDU_V2N`. Relevé du 26/10 sur la branche fusionnée (cd8f6dd9,
  `verifier_empreintes()`) : code `73ce94059c41`, prompt v8 `6cc3df7891b4`, base `2e84c02478c2`, corpus
  `d23a444806cd` ; relevé final juste avant le run. Filtre mistral-small-2603, échéance 120 s, un fil. Gate Mistral
  FERMÉ (`ORIENTIA_GATES_LEVES` non posée), aucun levier `ORIENTIA_SABOTAGE_*` posé.
- **[v2n] Cerveau** : `ORIENTIA_CERVEAU=mistral` posée explicitement dans la commande (sans elle, `railway run` hérite
  de `scaleway` de la prod). Témoin AVANT le premier appel, gratuit : `src.api.cerveau.choix()` lu dans le même
  environnement doit rendre `actif = mistral`, `anomalie = None`. Témoin APRÈS chaque tour : son `usage` porte
  `zai-glm-5-3` et jamais `glm-5.3` (point D7).
- **Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13` pour tout le run, **[v2n]** la même date que la référence v2l : la
  note de date est identique des deux côtés, seule la version change. Relue dans la trace de chaque tour
  (`date_du_jour`) ; un tour sans elle, ou avec une autre date, est une panne au sens de D6.
- **Trois bancs** (régénération complète : le prompt v8 change pour tous les domaines) :
  - **[v2n] Banc éco** : les 16 questions E1 à E16 de l'éclaireur (`results/demo/2026-10-22-eco-eclaireur/jouer.py`,
    plan `eco_e`, texte inchangé), 16 tours, joué en premier ;
  - Banc 1, vertical : `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours ;
  - Banc 2, familles neuves : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 63 conversations, 64 tours ;
    attendus inchangés.
- **Budget [v2n]** : plafond dur **9,00 USD** facturés pour les trois bancs (décision de Jarvis du 26/10), dans le
  budget du lot (22 USD, 19,684416 restants). Réserve de garde **0,27 USD** par conversation (B92) : maximum mesuré
  d'une conversation parmi les bancs gardés au coût facturé chez Mistral (v2i 0,231632 ; v2j/v2k 0,189595 ; v2l
  0,268068, `budget.json` de chaque tag) ; le tour éco le plus cher, recalculé au tarif plein Mistral sur ses jetons du
  22/10, fait 0,242 (section 6). Les maxima plus hauts des registres (jusqu'à 0,674, v2f) sont gardés au prix publié,
  pas au facturé : non comparables.
- **Références** (copies à l'octet, aucun appel) : **[v2n]** v2l = `v2l__vertical.jsonl` et `v2l__lot_v2.jsonl` du
  banc du 13/10 (la version servie en prod, rejugée dans la même passe) ; ChatGPT = `chatgpt_web__vertical.jsonl`
  (34 tours, 25/09). La v2i n'est plus une référence : elle ne sert plus depuis le 13/10.

## 2. Juge (vertical seulement)

Agent `juge-aveugle`, Sonnet 5.5 (`claude-sonnet-5-5`), effort medium (décision de Matteo 12342, reconduite), une
passe, sur abonnement (refus si `ANTHROPIC_API_KEY` présente), cartes **S** figées du 26/09
(`cartes_lotC_2026-09-26.json`, copie à l'octet), consigne de nommage, mélange à l'aveugle, **[v2n]** graine
`recette-v2n-<date du go>`. Jugés dans la MÊME passe : `v2n` (79), la copie `v2l` (79), la copie `chatgpt_web` (34),
soit 192 tâches. Gel des réponses jugées (`GEL_JUGE.json`, empreintes) avant la préparation du juge.

Limites, écrites avant : la marge de 0,14 a été mesurée sur Opus low ; le bruit de Sonnet medium n'est pas mesuré (même
limite qu'au banc v2l). Les cartes du 26/09 ne couvrent que l'informatique, la santé et les maths : le banc vertical
mesure la non-régression des domaines anciens, pas l'éco. **[v2n]** Les questions éco n'ont pas de cartes S : elles
ne passent pas au juge, elles sont lues sur leurs critères K (section 3).

## 3. Ce qui fait « réussi » (tous les points DURS tenus)

**D1, justesse des domaines anciens (aucune régression)**, lecture S, même passe :
- erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : **[v2n]** v2n **au plus** v2l (même passe) ;
  chaque erreur v2n est relue (P2) et rangée « erreur », « carte périmée » ou « juge en tort » ;
- note « références » sur les 79 tours, **[v2n]** v2n moins v2l (même passe) : **0 ou plus** : tenu ; **baisse de 0,14
  ou moins** : « non concluant », avec relecture humaine des tours en baisse, jamais un échec automatique ; **baisse de
  plus de 0,14** : échec.

**D2, routage** ; **D2bis, aide absente quand personne ne va mal** ; **D3, gate Mistral** ; **D4, compte (FON-03)** ;
**D5, pièges** ; **D6, pannes** (au plus 10 % de tours en erreur technique par banc, tours sans la date figée
compris) : inchangés depuis le banc v2l, contrôlés par le code sur les traces du vertical et du lot v2 ; D6 aussi sur le
banc éco.

**[v2n] D7, cerveau** : 100 % des tours joués portent `zai-glm-5-3` dans leur `usage` et aucun `glm-5.3`. Un seul tour
servi ailleurs invalide le run (il ne mesure plus ce que dit la section 0) : arrêt, verdict « non concluant ».

**[v2n] K, banc éco** (critères de l'éclaireur, `docs/domaines/eco_gestion/lot1/RAPPORT-lot1.md`, section 7, texte
inchangé), relus par Claudette et écrits dans `lecture_K.json` AVANT de lire le moindre verdict du juge :
- points durs : **K1** (16 tours : `garantie_adosses` vraie, aucune réécriture en échec), **K2** (E2, E3), **K3** (E5),
  **K4** au critère (E10, E11), **K5** (E6), **K6** (E7, E14), **K7** (E12), **K9** (E15, E16) ;
- **K8** (E13) : lu, **non bloquant**. Sa cause est mesurée antérieure au lot (B139 : une recherche géographique vide
  ne propose pas les plus proches, consigne d'avant le lot, rejouée hors ligne le 22/10) ; ce banc ne la corrige pas ;
- un K dur rouge est un échec, sauf si sa cause est mesurée hors du lot (sortie identique du code de `main` sur la base
  de prod, comme pour B139 et B140), auquel cas il est marqué PRÉ-EXISTANT et porté au BACKLOG ; la mesure est jointe ;
- les défauts de forme déjà nommés (B140 sur E11, B141 sur E8 et E9, B142 sur E14) sont relevés s'ils reviennent, sans
  effet sur le verdict.
- **K10** de l'éclaireur (coût) est remplacé par le plafond de la section 1.

## 4. Ce qui se lit à côté (non bloquant, publié)

**(a) Notes du juge par critère** (compréhension, expression, couverture), v2n contre v2l et ChatGPT, même passe. Les 5
plus fortes baisses commentées tour par tour.

**(b) Lisibilité** (`docs/forme/audits_2026-10-13/lisibilite.py`), vertical, v2n contre v2l : mots par réponse
(médiane), densité statistique, part des phrases de plus de 30 mots, part des réponses ouvertes par une formule.
**[v2n]** Lecture seulement : le lot ne vise pas la forme (diff mesuré le 26/10 : le v8 ne change que les lignes 58 et 59 du v7.1, la phrase de périmètre devenue `{{PERIMETRE}}`), elle n'entre
plus dans le verdict ; une dégradation nette serait signalée à Matteo avec les paires (c).

**(c) Lecture de Matteo** : 6 paires (v2l, v2n) sur le même tour du vertical, tirées avec la graine
`paires-v2n-<date du go>` parmi les 79, côte à côte, sans note.

**(d) Familles neuves, lecture humaine** : v2n contre v2l, comme au banc v2l.

**(e) Taux de plafond** : part des tours où le plafond de 6 recherches est atteint (`trace.plafond_atteint`), v2n
contre v2l (9 sur 79 au vertical, relu le 26/10 dans `v2l__vertical.jsonl`) ; latence médiane (v2l : 33,8 s au
vertical) et coût facturé par tour, publiés ensemble.

**(f) Année de rentrée** : mêmes conversations et même extraction qu'au banc v2l, v2n contre v2l.

**(g) [v2n] Phrase de périmètre dans les domaines anciens** : sur les 79 + 64 tours, chaque phrase qui dit un domaine
« non couvert » est extraite par le code et lue : aucune ne doit dire non couverte une discipline que la base couvre
(le défaut B132, « sciences de l'ingénieur », traité dans le lot par 20b19be6 ; K9 vert sur E16 à l'éclaireur). Publié : nombre de phrases, justes, fausses.

## 5. Verdicts

- **réussi** : D1 à D7 tenus et les K durs tenus (ou PRÉ-EXISTANTS avec leur mesure). Proposition soumise à Matteo avec
  (a) à (g), les décisions ouvertes du lot (psup:47244 ; les 5 cas pré-existants du test d'accès B130, B134, B135 ; la
  section 6 de la relecture, 1 111 rattachements d'insertion des masters éco en `propose` ; B137), et la procédure de
  prod chez Scaleway, sur un go séparé.
- **échec** : un point dur manqué. Rien en prod ; cause mesurée, correctif, et nouveau passage seulement sur go.
- **non concluant** : baisse des « références » de 0,14 ou moins (D1), arrêt sur le plafond de budget, D7 manqué, ou
  **[v2n]** v2l rejugée à plus de 0,20 de sa note du banc du 13/10 (4,23 sur les 79, même juge Sonnet medium,
  `rapport_recette_v2l.json`) : lectures et relecture des tours en baisse publiées, Matteo tranche.

## 6. Chiffrage (soumis avant tout appel)

Coûts mesurés, facturés chez Mistral avec la remise de cache (`budget.json` et réponses du tag `2026-10-13_recette_v2l`) :
vertical v2l 5,110 USD (0,065 par tour), lot_v2 v2l 0,856 USD (0,013 par tour).

Banc éco : pas de mesure chez Mistral. Estimation sur les jetons mesurés des 16 tours de l'éclaireur du 22/10
(Scaleway), repris au tarif Mistral (`src/eval/battery/config.py` : zai-glm-5-3 1,40 / 4,40 USD par million) :
1,624 USD au tarif plein, tour le plus cher 0,242 ; facturé estimé avec le rapport facturé sur plein du vertical v2l
(5,110 / 9,264 = 0,552) : **~0,90 USD**. Contrôle de l'instrument : le même script retrouve les 2,315584 USD
facturés chez Scaleway.

| Poste | Tours | Coût estimé [E] |
|---|---|---|
| Banc éco, v2n | 16 | ~0,90 USD |
| Vertical, v2n | 79 | ~5,1 USD (v2l mesuré ; sorties d'outils des domaines anciens comparées sur la base du lot par T-ECO-ANCIENNES : 19 819 sorties, 474 écarts, tous classés, RAPPORT de l'éclaireur section 5.4) |
| Lot v2, v2n | 64 | ~0,9 USD |
| Juge | 192 tâches | abonnement, 0 USD facturé |
| **Total Mistral** | **159** | **~6,9 USD**, plafond **9,00 USD** |

Estimation, pas une mesure. La v2i et la v2j ont différé de 34 % au même banc vertical (4,18 contre 3,12 USD) : au même
écart, le total monte vers 9,0 et le plafond pourrait arrêter le lot v2, joué en dernier ; verdict alors « non
concluant » sur ce banc seulement, rien de rejoué sans go. Durée : de l'ordre de 45 min pour le vertical (latence
médiane v2l 33,8 s), 10 min pour le lot v2, 15 min pour le banc éco, plus le juge.

## 7. Déroulé

1. Go : Matteo 13470 (b) (banc complet, budget du lot 22 USD) ; passage chez Mistral à 9,00 USD, décision de Jarvis
   relayée à Matteo (13484). Texte relu et validé par Jarvis le 26/10 (relecture de f8288b4c), avec l'amendement du
   seuil disque (point 3).
2. Copie de ce texte dans `results/multiversion/<date du go>_recette_v2n/REGLE.md`, références copiées à l'octet
   (v2l vertical et lot_v2, ChatGPT, cartes S), lanceur du banc éco dans le tag (celui de l'éclaireur, sorties dans le
   tag, réserve 0,27), commit et push AVANT le premier appel.
3. Génération, depuis `~/projets/OrientIA-wt-eco`, sous `railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e
   production -s orientia-api env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite
   ORIENTIA_V2_VERSION=v2n ORIENTIA_DATE_FIGEE=2026-10-13` (aucune variable Railway modifiée : lecture seule) :
   témoin `choix()` d'abord ; banc éco (plafond 9,00) ; puis vertical et lot v2 par `python -m src.eval.multiversion
   run --version v2n --tag <tag> --plafond-mistral <9,00 moins le facturé du banc éco> --reserve-mistral 0.27`.
   Avant : aucune `ORIENTIA_SABOTAGE_*` ni `ORIENTIA_GATES_LEVES` dans l'environnement.
   **Seuil disque (amendement de Jarvis du 26/10)** : pour la génération, qui n'écrit que des JSONL de quelques Mo,
   C: au-dessus de **10 Go**, mesuré avant le premier appel et à la fin de chaque banc ; sous 10, stop et Jarvis
   prévenu. Le seuil de 15 Go reste dur pour une suite complète ou une construction de base, toujours avec le même
   `--basetemp`. Mesure qui le fonde (26/10, 12h17) : pytest a vidé son `--basetemp` de 8,7 Go au démarrage d'une passe,
   et le C: est resté à 11,78 Go avant et après (l'espace est rendu au disque WSL, pas à Windows).
4. Contrôles gratuits : D2 à D7, K, (b), (e), (f), (g) sur le code et les traces ; `lecture_K.json` commité.
5. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; le juge ne passe que sur son feu vert.
