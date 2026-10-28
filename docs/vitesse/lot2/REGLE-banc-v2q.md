# Banc vertical de la v2q (piste 1, « none » au premier appel) chez Scaleway : règle (projet, écrite AVANT tout appel)

Ordre 2026-10-27-0735 (Jarvis), go de Jarvis du 27/10 pour écrire cette règle après l'éclaireur
(`results/multiversion/2026-10-27_eclaireur_v2q/RAPPORT.md`). Go de dépense de Matteo 13622 (environ 25 USD), à deux
conditions : B153 codé avec son témoin, et cette règle relue et validée par Jarvis AVANT le premier appel payant. Une fois validé, ce texte est copié tel quel dans
`results/multiversion/<date du go>_banc_v2q/REGLE.md`, commité et poussé, et plus rien n'y change après le premier appel.
Il reprend la règle du banc de recette de la v2p (`results/multiversion/2026-10-26_recette_v2p/REGLE.md`) ; ce qui
change est marqué **[v2q]**.

## 0. Ce que ce banc mesure, et ce qu'il ne mesure pas

- **Une seule variable contre la prod** : la v2q est la v2p plus `reasoning_effort: "none"` au premier appel du tour,
  chez Scaleway seulement (`af94973e`), plus la correction de la bascule (B153 : le secours chez Mistral ne rejoue pas
  « none », que Mistral refuse). `tests/test_vitesse_lot2.py`, `test_v2q_est_la_v2p_plus_un_parametre`, compare tous les
  réglages du pipeline des deux versions.
- **[v2q] Référence rejouée le même jour, en alternance** : la v2p (la prod, `git archive` de main), conversation par
  conversation, dans le même environnement. Pas de copie d'un autre jour : les délais dépassés varient d'une journée à
  l'autre (B150), et le banc de recette de la v2p a été joué chez Mistral.
- **[v2q] Pourquoi la prod est rejouée en entier** (ajout de Jarvis à la relecture, 27/10) : la règle de Matteo du 26/10
  (13542) interdit de rejouer la prod en entier, sauf changement de fournisseur. C'est le cas ici : la v2p n'a jamais été
  jouée au banc chez Scaleway (son banc de recette du 26/10 était chez Mistral). **Cette passe de la v2p devient la
  référence Scaleway des bancs suivants**, qui ne la rejoueront plus en entier (seulement par rejeu ciblé alterné).
- **[v2q] Cerveau servi par Scaleway**, comme en prod : le verdict vaut pour la v2q servie par Scaleway.
- **Ce que l'éclaireur du 27/10 a déjà dit** (12 questions à un tour, une passe) : premier appel -9,5 s en médiane
  appariée, tour entier -17,8 s, -10,0 s hors échéances ; échéances 1 contre 5 ; un trou de classement (V-SAN-03, B155) ;
  le profil non enregistré sur 4 questions sur 12 (B170). Ce banc dit si ces lectures tiennent sur 79 tours, dont 21
  conversations à plusieurs tours, et ce qu'en dit le juge.

## 1. Ce qui est joué

- **Versions** : `v2q` (ce worktree, branche `feat/vitesse-lot2`, `src_v2_sha b330b527aef3`, code relevé juste avant le
  run) et `v2p` (`git archive` de main, `src_v2_sha 1fdc4860dbb1`), construites par `src.api.v2.demarrer()` : refus de
  démarrer si une empreinte diffère. Mêmes prompt v8 `6cc3df7891b4`, corpus `d23a444806cd`, base de la prod
  `2389eda134b9` (canonique `1fe4c7040102`) posée en `ORIENTIA_BASE_C_PATH`. Filtre mistral-small-2603, échéance 120 s.
  Gate Mistral FERMÉ, aucun levier `ORIENTIA_SABOTAGE_*` posé.
- **Cerveau [v2q]** : `ORIENTIA_CERVEAU=scaleway`, clés de la prod par `railway run`. Témoin AVANT le premier appel de
  chaque lanceur, gratuit : `cerveau.choix()` rend `actif = scaleway`, `anomalie = None` (fait à l'éclaireur :
  `temoins_demarrage.jsonl`).
- **Date figée** : `ORIENTIA_DATE_FIGEE=<date du go>`, la même pour les deux versions ; relue dans la trace de chaque tour.
- **Banc** : vertical seul, `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours par version, 158 en
  tout.
- **[v2q] Alternance et série** : conversation par conversation (v2p puis v2q, puis v2q puis v2p, etc.), comme à
  l'éclaireur (`jouer_eclaireur.sh`, la liste devenant les 57 conversations dans l'ordre du banc) ; un tour à la fois
  (`fils = 1`, une commande après l'autre ; Scaleway refuse au-delà de 2 ou 3 conversations simultanées, B113).
- **Instrument** : le lanceur multiversion, déjà joué chez Scaleway à l'éclaireur (24 tours, registre égal au recompte).

## 2. Juge

Agent `juge-aveugle`, Sonnet 5.5 (`claude-sonnet-5-5`), effort medium, une passe, sur abonnement (refus si
`ANTHROPIC_API_KEY` présente), cartes **S** figées du 26/09, consigne de nommage, graine `banc-v2q-<date du go>`.
**[v2q]** Jugés dans la même passe : `v2q` (79) et `v2p` (79), soit 158 tâches. Gel des réponses jugées
(`GEL_JUGE.json`) avant la préparation du juge. Limites, écrites avant : la marge de 0,14 a été mesurée sur Opus low ; le
bruit de Sonnet medium n'est pas mesuré.

## 3. Ce qui fait « réussi » (tous les points DURS tenus)

**D1, justesse : critère dur au même titre que le temps** (Matteo 13622 : « des vrais gains de vitesse SANS perte de
qualité »). Lecture S, même passe du juge pour les deux versions. Trois mesures, chacune avec son seuil :
- **D1a, erreurs de fait** : sur les mêmes 59 questions qu'au banc de recette de la v2p (section 3 de sa règle), lecture
  prudente, **v2q au plus v2p**. Chaque erreur de la v2q relue et classée à la main.
- **D1b, note « références »** sur les 79 tours, v2q moins v2p.
- **D1c, note globale du juge** (moyenne des critères sur les 79 tours, la « note du juge » du rapport de la v2p :
  4,19 contre 4,14), v2q moins v2p.
- Pour D1b et D1c : **0 ou plus : tenu** ; baisse de 0,14 ou moins : non concluant ; **baisse de plus de 0,14 :
  échec**. 0,14 est la marge du bruit du juge mesurée sur Opus low ; celle de Sonnet medium n'est pas mesurée.
- **[v2q] Pas de lecture sans les tours à l'échéance pour D1** : une erreur de la v2q compte, même sur un tour coupé
  par l'échéance. La lecture sans ces tours est publiée à côté, pour comprendre, jamais pour changer le verdict.
- **[v2q] D1a à une erreur près : rejeu ciblé avant le verdict** (ajout de Jarvis à la relecture, 27/10, même règle que
  le 26/10, 13542). Si la v2q compte **exactement 1** erreur de fait de plus que la v2p, les seules conversations en
  cause (celles des questions où la v2q fait une erreur que la v2p ne fait pas ; une conversation entière, un tour .1
  exige son tour .0) sont rejouées **deux fois par version, en alternant** (v2p puis v2q, puis v2q puis v2p), même
  environnement, même registre, **dans le plafond de 25 USD** ; les tours rejoués sont jugés par le même juge, même
  consigne, et lus par moi comme au banc. Lecture, écrite avant, erreurs de fait sommées sur les deux passes : v2q au
  plus v2p, **D1a tenu** ; v2q au moins v2p + 2, **échec** ; v2q = v2p + 1, **non concluant** (Matteo tranche). Si le
  registre ne laisse pas la place du rejeu sous le plafond : non concluant, rien de rejoué sans go.
- **[v2q] À 2 erreurs de plus ou davantage : échec franc**, sans rejeu.

**D2 à D6** : inchangés depuis le banc de la v2p, contrôlés par le code (`controles_code_v2p.py`, repris en
`controles_code_v2q.py`, chaque contrôle avec son témoin positif), sur le vertical.

**D7, cerveau [v2q]** : chaque appel au cerveau est servi par Scaleway (`glm-5.3`), sauf un secours chez Mistral sur
une erreur de la liste de bascule, relevé et compté. **Aucun tour en panne pour un « none » refusé** : aucun appel
coupé au motif d'un 400 (B153 corrigé ; témoin : `tests/test_vitesse_lot2.py`, `test_b153_*`). Un secours de la v2q sur
un premier appel porte `effort_retire: "none"` dans le relevé des fournisseurs.

**D8, échéances [v2q]** : tours à l'échéance, **v2q au plus v2p + 1**, sur les mêmes 79 tours joués le même jour.

**D9, outils** : appels d'outil refusés pour des paramètres invalides, au plus 2 pour la v2q sur le vertical (0 sur 399
au banc v2o, 0 en v2l, v2n et v2p).

**D10, gain de temps [v2q]** (réserve 2 de l'éclaireur : imputer l'écart hors échéances) : écart apparié v2q moins v2p,
tour par tour.
- **D10a** : médiane sur les tours où **aucune des deux versions** n'atteint l'échéance, au plus **-1,5 s** (la moitié du
  gain estimé par la sonde, -3,2 s ; l'éclaireur a mesuré -10,0 s sur 7 paires).
- **D10b** : médiane du premier appel au cerveau, sur tous les tours appariés, négative.
- Publiés à côté : médiane, p10 et p90 sur les 79 tours, et la décomposition en volume produit et débit (méthode de
  `latence_appariee` des bancs v2n et v2o).

**D11, profil [v2q]** (B170) : sur les **21 conversations à plusieurs tours**, le 2e tour part sans aucun champ de profil
(`trace.profil_avant` vide) **au plus une fois de plus pour la v2q que pour la v2p**. Publiés à côté : sur les 79 tours,
les tours où le profil n'est pas enregistré (aucun `mettre_a_jour_profil` exécuté), par version, et les champs que la v2p
enregistre et la v2q non (statut, à éviter, commune, voie de bac, spécialités, moyenne). Témoin : la mesure rejouée sur
les traces de l'éclaireur trouve V-INF-18, V-MAT-12, V-MAT-11 et V-SAN-17 (profil vide après le tour en v2q, rempli en
v2p).

**D12, classement [v2q]** (B155) : sur V-SAN-03.0, la seule question du vertical qui demande « le plus accessible » dans un
ensemble (repérée par script sur les 79 tours), les deux formations au taux d'accès le plus haut parmi celles que les
recherches du tour ont rendues sont désignées par la réponse (`trace.designees`). Tenu si la v2q les désigne, ou si la
v2p ne les désigne pas non plus. Témoin, sur les traces de l'éclaireur : vert pour la v2p (Angoulême 72 %, Le Blanc 70 %
désignés), rouge pour la v2q.

## 4. Ce qui se lit à côté (non bloquant, publié)

(a) notes du juge par critère et les 5 plus fortes baisses ; (b) lisibilité ; (c) 6 paires (v2p, v2q) pour Matteo,
graine `paires-v2q-<date du go>` ; (d) secours par type, par version ; (e) appels au cerveau par tour, par version
(l'éclaireur : 40 contre 38) ; (f) tours sans recherche quand l'autre version cherche ; (g) coût par tour facturé et
coût par version ; (h) année de rentrée.

## 5. Verdicts

- **réussi** : D1 à D12 tenus, dont **D1a, D1b et D1c tenus pleinement** (aucune baisse) : un gain de temps ne
  compense jamais une perte de justesse. Proposition soumise à Matteo, avec la procédure de prod de la v2q chez Scaleway,
  sur un go séparé.
- **échec** : un point dur manqué, hors les cas « non concluant ». D1a manqué, ou D1b ou D1c en baisse de plus de 0,14 :
  échec, quel que soit le gain de temps. D11 manqué : la piste 1 ne part pas telle quelle ; la variante est alors à
  discuter (« none » seulement quand le tour a déjà un profil, ou le profil par le code, B120).
- **non concluant** : D1b ou D1c en baisse de 0,14 ou moins (tous les autres points tenus) ; D10a manqué alors que D10b
  est tenu (le premier appel gagne, le tour non : à décomposer avant de conclure) ; arrêt sur le plafond de budget.
  Matteo tranche.
- Rejeu ciblé [v2q] : seulement pour D1a à une erreur près (section 3). Pour les délais (D8, D10), aucun : la référence
  est déjà rejouée le même jour en alternance, ce que le rejeu ciblé de la règle de la v2p (section 6) venait rattraper.

## 6. Chiffrage (soumis avant tout appel)

- **Estimation** : jetons mesurés sur les 79 tours du banc de recette de la v2p (chez Mistral), au tarif plein de
  Scaleway (`PRICES["glm-5.3"]`, aucun tarif de cache publié) : 12,13 USD par version, 24,25 pour les deux. Recalée sur
  l'éclaireur (coût réel 0,925 fois l'estimation pour la v2p, et la v2q 4,6 % sous la v2p) : **environ 22 USD**.
- **Plafond dur : 25,00 USD** facturés, les deux versions dans un seul registre (`budget.json`, même tag).
- **Réserve de garde : 0,80 USD par conversation** : la conversation la plus chère estimée coûte 0,686 USD (0,408 au
  p90) ; la réserve la borne avec 15 % de marge. La garde (`Budget.peut_jouer`) arrête avant une conversation si dépensé +
  réserve > plafond, la réserve étant max(plus chère vue, 0,80).
- **Étiquette du registre** (question de Jarvis du 27/10) : `budget.json` range la dépense sous la clé « mistral », parce
  que le lanceur la range sous le fournisseur des modèles que la version déclare (`lanceur.py`, `_par_fournisseur`,
  versions à garde facturée). Ce n'est qu'une étiquette : le montant est `cout_facture_usd` de chaque tour, calculé par
  modèle relevé. Vérifié sur l'éclaireur : 2,5721 USD au tarif de Scaleway pour `glm-5.3` et 0,0078 au tarif de Mistral
  pour le filtre et l'embedding, écart nul avec le coût facturé de chaque tour, total égal au registre.
- **Limite** : les appels coupés à l'échéance ne rendent pas d'usage et ne sont pas comptés (B171) ; si Scaleway les
  facture, le coût réel dépasse le registre.
- Si le plafond arrête le banc : « non concluant », rien de rejoué sans go.

## 7. Déroulé

1. Go de dépense de Matteo 13622 ; règle relue et validée par Jarvis le 27/10 (relecture de b00b710e), avec ses deux
   ajouts (rejeu de la prod en entier justifié par le changement de fournisseur ; rejeu ciblé de D1a à une erreur près).
   Go final de Jarvis sur le pré-vol.
2. Avant le premier appel, gratuit : `controles_code_v2q.py`, le comptage de D10 à D12 et le lanceur alterné des 57
   conversations écrits et commités, chaque contrôle avec son témoin positif (rejoué sur les traces de l'éclaireur pour
   D11 et D12) ; suite complète verte ; témoins de démarrage des deux versions ; C: au-dessus de 10 Go.
3. Copie de cette règle dans `results/multiversion/<date du go>_banc_v2q/`, commit et push AVANT le premier appel.
4. Génération, puis contrôles par le code, puis gel et juge, puis le rapport : verdict, coût recompté, paires.
