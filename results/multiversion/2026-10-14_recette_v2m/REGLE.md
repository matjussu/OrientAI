# Banc de recette v2m : règle de décision (PROJET, écrite AVANT tout appel payant)

Ordre 2026-10-14-1125 (Jarvis), go de Matteo sur la consigne v8 (Telegram 12443). Source : section « Règle du banc
v2m » de `~/projets/_orientai-ref/clarte-2026-10-14/consigne-v8-claire.html`. Ce texte est soumis à Jarvis et à Matteo
avec son chiffrage. Une fois validé, il est commité dans ce dossier, et plus rien n'y change après le premier appel. Il
reprend la règle du banc v2l (`results/multiversion/2026-10-13_recette_v2l/REGLE.md`) ; ce qui change est marqué
**[v2m]**. Seule la forme change : si la v2m bouge le banc, c'est la forme.

## 1. Ce qui est joué

- **Version** : `v2m` du lanceur (`src/eval/multiversion/versions/v2m.py`), construite par `src.api.v2.demarrer()`.
  - Le lanceur refuse de démarrer si une empreinte diffère d'`ATTENDU_V2M`. Empreintes : code f41ecfc894ec, prompt
    **v8** 71542a2cb332, base 8f1827b322de et corpus d23a444806cd de la v2l. Relevé final juste avant le run.
  - Contenu : consigne v8, outil `calculer`, documents de Clairière non cités, deux faux relevés du vérificateur
    corrigés (PR #274).
  - Même modèle (zai-glm-5-3), même filtre (mistral-small-2603), même point d'accès UE.
  - Échéance 120 s, un fil. Gate Mistral FERMÉ, aucun levier posé.
- **Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13`, **la date du banc v2l** **[v2m]**. La version est la seule
  variable qui change. Un tour sans cette date dans sa trace est une panne au sens de D6.
- **Les deux bancs, régénérés en entier** :
  - vertical : `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours ;
  - familles neuves : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 63 conversations, 64 tours ;
  - attendus inchangés.
- **Budget** : plafond dur Mistral **7,00 USD** facturés pour les deux bancs (proposé par Jarvis ; voir §7).
  **[v2m]** Réserve par conversation : 0,27 USD, soit le maximum mesuré de la version la plus chère connue (v2l,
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
- **Passe** : une seule. Graine `recette-v2m-2026-10-14`. Jugés ensemble : `v2m` (79), la copie `v2l` (79) et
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
- **[v2m] D7, zéro**, sur les deux bancs, hors court-circuit de crise, encarts d'aide du code retirés :
  - aucune réponse avec « mes sources », « mes fiches », « ma base », « sa fiche », « ses fiches », « dans mes
    données », « j'en ai trouvé N » (motif `clarte.META`) ;
  - aucun tiret long écrit par le modèle (`clarte.tirets_modele` : hors bloc Sources, qui est écrit par le code, et
    hors noms officiels de la base qui en portent un) ;
  - aucun « (Clairière) » ni ligne « Clairière : » dans les sources.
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
| C5 | tableau sur les questions de comparaison (étiquettes de Jarvis, 29 sur 79) | au moins 15 sur 29 | 0 | 1 sur 8 (motif) |

**Lu à côté, sans seuil** :
- sigles non expliqués (règle de la v8 : Parcoursup, bac, BUT, BTS, IUT, licence, master et L1 admis ; un sigle
  expliqué plus tôt dans l'historique ne compte pas) ;
- consignes de choix, mots, définition répétée du taux d'accès ;
- latence, coût par tour ;
- taux de plafond, appels à `calculer` (B114) ;
- notes du juge par critère (v2m, v2l, ChatGPT) ;
- C5 tel que l'élève le voit (voir §8).

## 5. Lecture de Matteo

10 paires (v2l, v2m) côte à côte :
- 8 tirées au hasard avec la graine `paires-v2m-2026-10-14` parmi les 77 autres tours : V-INF-10.1, V-SAN-01.0,
  V-MAT-11.0, V-INF-14.0, V-MAT-10.0, V-INF-13.0, V-SAN-14.0, V-INF-18.0 ;
- plus **V-INF-05.1** (coût sur 5 ans) et **V-SAN-18.0** (« comment on devient médecin ? »).

Le tirage est rejoué par `controles_code_v2m.py` et doit redonner cette liste.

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

**Mon avis sur le plafond** : 7,00 USD laisse 17 % de marge, exactement l'erreur de l'estimation précédente. Si la v2m
coûte comme la v2l plus 17 %, le run s'arrête vers la fin du lot v2 : verdict « non concluant », et ce qui a été
dépensé est perdu. **Je propose 8,00 USD**, pour la raison que Jarvis a donnée au banc v2l en portant 6 à 7. Durée :
environ 75 min de génération, puis le juge.

## 8. Remarques de calibrage, mesurées sur la v2l, à trancher AVANT le run

Mesure : `controles_code_v2m.py --a-blanc`, qui lit les fichiers v2l comme candidat (`controles_a_blanc_sur_v2l.json`).
Résultat : D2, D2bis, D3, D4, D6 et D8 tenus ; D5 « NON MESURÉ » (témoin B91) ; D7 manqué ; 0 cible sur 5.

1. **C5 et le masquage R7.** La v8 demande un identifiant `[[id]]` après chaque formation présentée. Un tableau de
   comparaison du modèle qui en porte un est **masqué par le front** et remplacé par le bloc du code (R7,
   `tableaux_remplaces`). Ce bloc est une **liste** sous 6 formations (`SEUIL_TABLEAU`).
   - Conséquence : C5 compté sur le texte peut être atteint alors que Matteo verra des listes.
   - Le script publie aussi « C5 vu par l'élève » (tableau du modèle non masqué, ou bloc du code en tableau).
   - À trancher : quelle version de C5 compte, et faut-il une ligne de la v8 (« pas d'identifiant dans un tableau ») ou
     un changement de R7 (ce soir, sur maquettes).
2. **D7 à zéro sur 143 réponses générées.**
   - Clairière : écrit par le code ; à zéro par construction en v2m (`ORGANISME_INTERNE`).
   - Méta et tirets longs : écrits par le modèle, sur une sortie aléatoire ; un seul écart fait échouer tout le banc.
     Valeurs v2l : 51 et 87 sur 143.
   - Je le garde tel que la page le dit (zéro), mais je le signale : une tolérance de 2 % (3 réponses), ou un retrait
     par le code des tirets longs, rendraient ce point dur moins sensible à une seule phrase. C'est à décider avant le
     run.
3. **D8 à l'égalité de la v2l (30 et 3).** Rejoués sur les 1ers brouillons v2l (`rejeu_calculer_v2l.json`, scénario
   « faux relevés corrigés »), les deux faux relevés corrigés enlèvent 3 réécritures (V-SAN-11.0, V-SAN-16.0,
   V-SAN-21.0). Ils enlèvent aussi les 3 phrases retirées de la v2l (V-INF-21.0, V-SAN-09.0, V-SAN-21.0, toutes des
   faux relevés). Le seuil laisse donc de la place à la v2m. Aucune remarque.
4. **C2 compte les chiffres du texte seulement** : ceux des cartes ne sont pas comptés, ce qui va dans le sens de la
   v8 (« ne recopie pas les chiffres des cartes »). C1, C3 et C4 : pas de remarque. La v2l les rate tous largement ;
   ChatGPT tient C1, C2 et C4 (C3 et C5 ne se comparent pas : 34 tours, et un motif à la place des étiquettes).

## 9. Déroulé

1. Go de Jarvis et de Matteo sur ce texte, le plafond et les points du §8.
2. Copie des références à l'octet dans ce dossier (v2l, ChatGPT, cartes figées). Empreintes relevées. Commit et push
   AVANT le premier appel.
3. Génération : vertical puis lot v2, `ORIENTIA_V2_VERSION=v2m`, `ORIENTIA_DATE_FIGEE=2026-10-13`, plafond
   `--plafond-mistral` et réserve `--reserve-mistral 0.27`.
4. Contrôles gratuits : `controles_code_v2m.py` (D2 à D8, C1 à C5, lectures, paires).
5. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis. Le juge (`juger preparer --rubrique v2m --cartes-figees
   ...`) ne passe que sur son feu vert.
