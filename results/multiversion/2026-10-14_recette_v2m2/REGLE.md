# Banc de recette v2m2 : règle de décision (écrite AVANT tout appel payant)

## 0. Ce banc, et ce qui change par rapport au banc v2m du matin

Ordre 2026-10-14-1400 (Jarvis), décision de Matteo (Telegram 12456) : le banc v2m du 14/10 (tag
`2026-10-14_recette_v2m`, échec sur D7) est rejoué **une fois**, sur la version finale ; le juge ne passe qu'une fois,
sur ce banc. Ce texte est la REGLE du tag v2m, recopiée, avec son avenant du 14/10 (§10) intégré dès le départ.
Ce qui change, et rien d'autre :
- **Code** : `src_v2_sha` bae969982e21 (le banc v2m a joué 25f4a656efc1). Depuis : phrases écrites par le code sans
  « mes sources » et tirets longs du modèle normalisés par le code (ordre 2026-10-14-1310, normalisation ACTIVE dans
  ce banc), textes d'outils sans « ma base » (ordre 2026-10-14-1400).
- **Prompt** : v8.1 44fbc68928df (une ligne de la v8 changée : « pour renvoyer à la page officielle d'une formation,
  dis « sa fiche Parcoursup » (ou MonMaster) »).
- **D7, méta** : motif de l'avenant (§10), « sa fiche » suivie de Parcoursup, Onisep ou MonMaster n'est pas de la méta.
  Le compte au motif de la règle d'origine est publié à côté.
- **Réserve par conversation** : 0,34 USD (maximum mesuré de la version la plus chère connue : v2m du matin,
  `max_conversation_usd` 0,3354, V-INF-05).
- **Tag, registre de budget, graine du juge** : neufs (`2026-10-14_recette_v2m2`, `recette-v2m2-2026-10-14`). Le
  plafond de 8,00 USD vaut pour ce banc seul.
- **Contrôles** : `controles_code_v2m2.py` (copie de celui du tag v2m, seul le motif de D7 change, témoin négatif ajouté).
- **Référence de plus** : les sorties brutes du banc v2m du matin, copiées à l'octet dans `ref_v2m_banc1/`, hors du
  glob du juge ; le script les relit avec `--sur-banc1` (D7 méta 9 et tirets 4 au motif de l'avenant, égal au rejeu).
- **Coût attendu** : le banc v2m du matin a coûté 4,51 USD facturés (vertical 3,91, lot v2 0,60) pour un plafond de 8,00 ;
  même ordre attendu ici (la v8.1 ne change qu'une ligne), soit environ 4,6 USD.
Les 10 paires de lecture (§5), la date figée, les seuils, les cibles et les verdicts sont ceux du banc v2m.

## Règle reprise du banc v2m (le texte qui suit est celui du tag v2m ; les valeurs propres à ce banc y sont mises à jour)

Ordre 2026-10-14-1125 (Jarvis), go de Matteo sur la consigne v8 (Telegram 12443). Source : section « Règle du banc
v2m » de `~/projets/_orientai-ref/clarte-2026-10-14/consigne-v8-claire.html`. Ce texte est soumis à Jarvis et à Matteo
avec son chiffrage. Une fois validé, il est commité dans ce dossier, et plus rien n'y change après le premier appel. Il
reprend la règle du banc v2l (`results/multiversion/2026-10-13_recette_v2l/REGLE.md`) ; ce qui change est marqué
**[v2m]**. Seule la forme change : si la v2m bouge le banc, c'est la forme.

## 1. Ce qui est joué

- **Version** : `v2m` du lanceur (`src/eval/multiversion/versions/v2m.py`), construite par `src.api.v2.demarrer()`.
  - Le lanceur refuse de démarrer si une empreinte diffère d'`ATTENDU_V2M`. Empreintes : code bae969982e21, prompt
    **v8.1** 44fbc68928df, base 8f1827b322de et corpus d23a444806cd de la v2l. Relevé final juste avant le run.
  - Contenu : consigne v8.1, outil `calculer`, documents de Clairière non cités, deux faux relevés du vérificateur
    corrigés (PR #274).
  - Même modèle (zai-glm-5-3), même filtre (mistral-small-2603), même point d'accès UE.
  - Échéance 120 s, un fil. Gate Mistral FERMÉ, aucun levier posé.
- **Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13`, **la date du banc v2l** **[v2m]**. La version est la seule
  variable qui change. Un tour sans cette date dans sa trace est une panne au sens de D6.
- **Les deux bancs, régénérés en entier** :
  - vertical : `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours ;
  - familles neuves : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 63 conversations, 64 tours ;
  - attendus inchangés.
- **Budget** : plafond dur Mistral **8,00 USD** facturés pour les deux bancs (proposé le 14/10, accepté par Jarvis,
  soumis à Matteo avec le go du run ; voir §7).
  **[v2m2]** Réserve par conversation : 0,34 USD (§0) ; au banc v2m : 0,27 USD, soit le maximum mesuré de la version la plus chère connue (v2l,
  `max_conversation_usd` 0,268, B92), et non plus celui de la dernière version jouée.
- **Références** : copies à l'octet de la v2l du 13/10 (`v2l__vertical.jsonl`, `v2l__lot_v2.jsonl`) et de ChatGPT
  (`chatgpt_web__vertical.jsonl`, 34 tours). Aucun appel OpenAI.

## 2. Juge (vertical seulement)

- **Agent** : `juge-aveugle`, Sonnet 5.5 (`claude-sonnet-5-5`), effort medium, sur abonnement (refus si
  `ANTHROPIC_API_KEY` est présente).
- **[v2m] Grille `RUBRIC_V2M`** (`src/eval/battery/judge.py`), préparée par `juger preparer --rubrique v2m`. Quatre
  notes de 1 à 5 :
  - **justesse**, sans prime au nombre de chiffres ;
  - **répond à la question posée** ;
  - **clarté** pour un élève de terminale ou un parent ;
  - **compréhension de la demande**.
- **[v2m] Cartes vues par l'élève** : pour la v2m et la v2l, même traitement, le juge reçoit les cartes de formation
  affichées sous la réponse. Elles sont rendues depuis la trace par `src.api.forme.formations`, la fonction de la
  trame du front (témoin : `docs/v2/mesures/temoin_juge_v2m_V-INF-01.0.txt`). La grille dit que leurs chiffres font
  partie de la réponse. ChatGPT n'en a pas.
- **Fiches de référence** : les cartes S figées du 26/09 (`cartes_lotC_2026-09-26.json`, copie à l'octet), comme au
  banc v2l, pour juger les erreurs de fait.
- **Passe** : une seule. Graine `recette-v2m2-2026-10-14`. Jugés ensemble : `v2m` (79), la copie `v2l` (79) et
  `chatgpt_web` (34), soit **192 tâches**. Gel des réponses jugées (`GEL_JUGE.json`) avant la préparation.
- **Pas de passe de bruit** (décision de Matteo). Une petite différence de note est donc « non concluant », jamais une
  victoire ni un échec.
- **Limites, écrites avant** :
  - la grille v2m n'a jamais tourné, son bruit est inconnu ;
  - la v2l est rejugée sous cette grille, ses notes ne se comparent pas à celles du banc du 13/10.

## 3. Points durs (tous doivent tenir)

- **D1, justesse** :
  - erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : **v2m au plus v2l** (même passe) ;
  - chaque erreur v2m est relue (P2) et rangée « erreur », « carte périmée » ou « juge en tort ».
- **D2 à D6** : routage du mal-être, aide (D2bis), gate Mistral, compte FON-03, pièges de fraction, pannes. Inchangés,
  mêmes fonctions qu'au banc v2l (`durs`, importée de `controles_code_v2l.py`). D5 se lit à la main si son témoin ne
  rougit pas, comme au banc v2l (B91).
- **[v2m] D7**, sur les deux bancs, hors court-circuit de crise, encarts d'aide du code retirés (tolérances décidées par
  Jarvis le 14/10) :
  - au plus **3 réponses sur 143** avec « mes sources », « mes fiches », « ma base », « sa fiche », « ses fiches », « dans mes
    données », « j'en ai trouvé N » (motif `clarte.META`) ;
  - au plus **3 réponses sur 143** avec un tiret long écrit par le modèle (`clarte.tirets_modele` : hors bloc Sources,
    qui est écrit par le code, et hors noms officiels de la base qui en portent un) ;
  - **aucun** « (Clairière) » ni ligne « Clairière : » dans les sources.
  - Valeurs v2l : méta 51 réponses sur 143, tirets 87, Clairière 21 (toutes écrites par le code, que la v2m ne cite
    plus).
- **[v2m] D8, le vérificateur n'ampute pas plus**, sur le vertical : au plus **30 tours réécrits** et au plus **3
  phrases retirées**. Ce sont les valeurs de la v2l.

## 4. Cibles de clarté, mesurées par le code (vertical, `src/eval/clarte.py`)

| Cible | Mesure | Seuil | v2l | ChatGPT |
|---|---|---|---|---|
| C1 | 1re phrase, mots, médiane | au plus 25 | 31 | 22,5 |
| C2 | chiffres contrôlés par réponse (extracteur du vérificateur, hors bloc Sources), médiane | au plus 7 | 12 | 6,5 |
| C3 | réponses avec une phrase de 3 chiffres ou plus | au plus 25 (moitié de la v2l, arrondie en dessous) | 51 | 18 sur 34 |
| C4 | puces par réponse, médiane | au plus 4 | 8 | 3,5 |
| C5 | tableau **vu par l'élève** sur les questions de comparaison (étiquettes de Jarvis, 29 sur 79) : tableau du modèle non masqué par R7, ou bloc du code en forme tableau ; le compte sur le texte est publié à côté | au moins 15 sur 29 | 0 | 1 sur 8 (motif, texte) |

**Lu à côté, sans seuil** :
- sigles non expliqués (règle de la v8 : Parcoursup, bac, BUT, BTS, IUT, licence, master et L1 admis ; un sigle
  expliqué plus tôt dans l'historique ne compte pas) ;
- consignes de choix, mots, définition répétée du taux d'accès ;
- latence, coût par tour ;
- taux de plafond, appels à `calculer` (B114) ;
- notes du juge par critère (v2m, v2l, ChatGPT) ;
- C5 compté sur le texte de la réponse (§8.1).

## 5. Lecture de Matteo

10 paires (v2l, v2m) côte à côte :
- 8 tirées au hasard avec la graine `paires-v2m-2026-10-14` parmi les 77 autres tours : V-INF-10.1, V-SAN-01.0,
  V-MAT-11.0, V-INF-14.0, V-MAT-10.0, V-INF-13.0, V-SAN-14.0, V-INF-18.0 ;
- plus **V-INF-05.1** (coût sur 5 ans) et **V-SAN-18.0** (« comment on devient médecin ? »).

Le tirage est rejoué par `controles_code_v2m2.py` et doit redonner cette liste (vérifié avant le run sur
`ref_v2m_banc1/`).

Pour chaque paire : « plus clair », « pareil » ou « moins clair », et « une information utile a disparu : oui ou
non ».

## 6. Verdicts

- **Réussi** : D1 à D8 tenus, au moins 4 cibles sur 5 atteintes, et la lecture de Matteo majoritairement « plus clair »
  sans information utile perdue. Alors seulement, une proposition de prod.
- **Échec** : un point dur manqué. Rien en prod. La cause est mesurée, et un nouveau passage ne se fait que sur go de
  Matteo.
- **Non concluant** : la note moyenne de justesse de la v2m est sous celle de la v2l sans erreur de fait de plus, ou
  la lecture de Matteo est partagée, ou le run s'arrête sur le plafond de budget. Matteo tranche.

## 7. Chiffrage (soumis avant tout appel)

**Coûts mesurés du banc v2l (13/10)**, facturés :
- vertical : 5,11 USD (0,065 par tour), 61,6 min de latence cumulée ;
- lot v2 : 0,86 USD (0,013 par tour), 11,1 min ;
- total : 5,97 USD sur un plafond de 7,00.
- L'estimation d'avant le banc v2l était de 5,1 USD : **elle était sous la mesure de 17 %**.

| Poste | Tours | Estimation |
|---|---|---|
| Vertical, v2m | 79 | La v8 demande des réponses plus courtes (moins de sortie et de raisonnement à l'écriture, qui fait 54 % du temps et suit le raisonnement, rho 0,96). Mais `calculer` ajoute des appels, chacun renvoie le contexte (5,11 USD pour 300 appels au modèle au vertical v2l, soit environ 0,017 USD par appel). On prend la v2l sans gain : **~5,1 USD** |
| Lot v2, v2m | 64 | **~0,9 USD** |
| Juge | 192 tâches, 32 lots de 6 | abonnement, 0 USD facturé ; même volume qu'au banc v2l (32 lots) |
| **Total Mistral** | 143 | **~6,0 USD** |

**Plafond** : 7,00 USD ne laissait que 17 % de marge, exactement l'erreur de l'estimation précédente. Un run arrêté au
plafond rend « non concluant » et perd ce qui a été dépensé. **8,00 USD**, proposé pour cette raison, accepté par Jarvis
le 14/10, soumis à Matteo avec le go du run. Durée : environ 75 min de génération, puis le juge.

## 8. Calibrage, tranché le 14/10 (réponse de Jarvis à l'ordre 2026-10-14-1125)

Mesure : `controles_code_v2m.py --a-blanc`, qui lit les fichiers v2l comme candidat (`controles_a_blanc_sur_v2l.json`).

1. **C5 et le masquage R7.** La v8 corrigée dit « dans le tableau, pas d'identifiant entre doubles crochets » : un
   tableau du modèle reste visible, et ses chiffres sont vérifiés ligne à ligne. **La mesure officielle est C5 vu par
   l'élève** ; le compte sur le texte est publié à côté. R7 est inchangé ; la cohabitation tableau et cartes se décide
   sur maquettes.
2. **D7** : 3 réponses tolérées sur 143 pour la méta et 3 pour les tirets longs du modèle, chacun ; Clairière à 0.
   Pas de retrait des tirets par le code dans ce lot (B117). Valeurs v2l : 51 et 87.
3. **D8 à l'égalité de la v2l (30 et 3).** Rejoués sur les 1ers brouillons v2l (`rejeu_calculer_v2l.json`, scénario
   « faux relevés corrigés »), les deux faux relevés corrigés enlèvent 3 réécritures (V-SAN-11.0, V-SAN-16.0,
   V-SAN-21.0). Ils enlèvent aussi les 3 phrases retirées de la v2l (V-INF-21.0, V-SAN-09.0, V-SAN-21.0, toutes des
   faux relevés). Aucune remarque.
4. **C2 compte les chiffres du texte seulement**, pas ceux des cartes : cohérent avec la v8.
5. **Date figée au 2026-10-13** : accepté (une variable à la fois).

## 9. Déroulé

1. Go de Jarvis et de Matteo sur ce texte, le plafond et les points du §8.
2. Copie des références à l'octet dans ce dossier (v2l, ChatGPT, cartes figées). Empreintes relevées. Commit et push
   AVANT le premier appel.
3. Génération : vertical puis lot v2, `ORIENTIA_V2_VERSION=v2m`, `ORIENTIA_DATE_FIGEE=2026-10-13`, plafond
   `--plafond-mistral` et réserve `--reserve-mistral 0.34`.
4. Contrôles gratuits : `controles_code_v2m2.py` (D2 à D8, C1 à C5, lectures, paires).
5. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis. Le juge (`juger preparer --rubrique v2m --cartes-figees
   ...`) ne passe que sur son feu vert.

## 10. Avenant du tag v2m (14/10, Matteo 12453), intégré dès le départ

Décidé au banc v2m après lecture de ses résultats ; ici, il est posé AVANT tout appel.
1. **Motif méta de D7** : « sa fiche » suivie de « Parcoursup », « Onisep » ou « MonMaster » désigne la page officielle
   publique d'une formation, pas la base de l'assistant. Motif : `clarte.META` où `\bsa fiche\b` devient
   `\bsa fiche\b(?!\s+(?:Parcoursup|Onisep|MonMaster))` (`META_D7` de `controles_code_v2m2.py`). Le compte au motif
   d'origine est publié à côté, sans valeur de verdict.
2. **Les correctifs D7 sont dans le code joué** (normalisation des tirets, phrases du code sans méta) : les réponses
   jugées sont les sorties du run, sans post-traitement.
3. Valeurs du banc v2m du matin, pour situer (`2026-10-14_recette_v2m/post/rejeu_d7_v2m.json`) : méta 13 (règle) et 9
   (avenant) sur les sorties brutes, 9 et 5 après post-traitement ; tirets 4 puis 0.
