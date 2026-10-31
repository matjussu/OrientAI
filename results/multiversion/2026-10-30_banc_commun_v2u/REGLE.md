# Banc commun de la v2u (chantier vitesse) : v2t contre v2u, règle écrite avant le jeu

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Décision de Jarvis 13854 : un seul banc payant pour tout le chantier,
après les éclaireurs de L2 (`../2026-10-30_eclaireur_l2/REGLE.md`) et de L3 (`../2026-10-30_eclaireur_l3/REGLE.md`).
Reprend la règle du banc de la v2q (`2026-10-27_banc_v2q/REGLE.md`, branche `feat/verificateur-chiffres`) pour le juge,
D1 et les contrôles par le code ; ce qui change est marqué **[v2u]**. Le budget sera présenté à Matteo en un chiffre
ferme après la recette Dauphine (Jarvis).

**Passage chez MISTRAL (31/10, Matteo 13923, décision de Jarvis option (a))** : les bancs passent chez Mistral (même
modèle GLM 5.3, 2 à 3 fois moins cher selon Matteo), avec un test court chez Scaleway avant chaque mise en prod (section
7). L2 est ÉTEINTE sur les deux bras de ce banc : Mistral refuse l'effort « none » (400, « 'none' is not supported for
this model; supported values: ['low', 'high', 'max'] », sonde du 26/10, `docs/vitesse/lot1/sondes/repli_mistral.json`) et
`src/api/v2.py:436` l'envoie quel que soit le fournisseur.

**Go de Matteo : à recopier ici (numéro et texte) avant le 1er appel. Aucun appel avant.**

## 0. Prérequis, tous gratuits, tous tenus avant le go

- **P1, le trou des tests ignorés** (demande de Jarvis du 30/10, `docs/vitesse/lot3/mesures/IGNORES-v2u.md`, section 2) :
  les tests qui passent par les outils dans les 8 fichiers mixtes (test_metiers, test_couverture_menage,
  test_couverture_lot4, test_couverture_b16_b17, test_eco_gestion_lot1, test_v2s_p2, test_fiches_non_trouvees,
  eval_multiversion/test_v2i_recette), joués sur le code de la v2u et une copie de la base du gel, pendant un tour de
  Jarvis, avec un `-k` qui exclut toute reconstruction et toute copie de base (sélection écrite et relue avant le tour),
  garde C: à 15 Go relue entre chaque fichier. **Tous verts**, ou chaque échec expliqué et identique sur la v2t.
- **P2** : les deux éclaireurs passés, rapports écrits.
- **P3** : la v2u refusionnée sur la dernière tête de la v2t (celle qui part en prod), empreintes relevées une fois sur
  `git archive`, suite hors ligne et tests ignorés jouables rejoués sur cette tête (comme le 30/10).
- **P4** : prévision du coût recalculée sur les jetons mesurés aux éclaireurs (entrée, sortie), **au prix de Mistral**
  (31/10) ; la part d'entrée servie en cache chez Mistral n'est pas mesurée sur les éclaireurs (Scaleway n'en rend pas) :
  deux chiffres, sans cache (borne haute) et avec la part de cache relevée sur le dernier banc joué chez Mistral (à citer).
- **P5** : `controles_code_v2u.py` et `attribuer.py` (section 4) écrits, chacun avec ses témoins (chaque contrôle rougit
  sur son cas fabriqué) et passés sur les traces des éclaireurs. **Écrits le 30/10** ; témoins verts, et passés sur les
  vraies traces du banc de la v2q (79 paires, v2q contre v2p) : `controles_code_v2u.py` y rend exactement les verdicts
  de `controles_code_v2q.py` (D2 à D12), aussi sous les noms v2u et v2t ; `attribuer.py` y lit 79 paires, aucun
  mécanisme de la v2u (attendu), un bruit du jour de 22,2 s par tour. Reste à les passer sur les traces des éclaireurs.

- **P6 (ajouté le 30/10 après l'arrêt de l'éclaireur L3, prérequis dur)** : le levier du plafond par appel
  (`versions/v2j.py`, `appliquer_echeance_longue`) dans les deux racines, et la garde `garde_echeance.py` après chaque
  conversation : sans eux, D8 et V1 à V4 mesureraient le débit du jour (11 tours sur 38 coupés à 120 s à l'éclaireur L3).
  **Éprouvé au 1er tour chez Mistral** (31/10) : la trace porte `banc_plafond_appel_ms` (relevé par `versions/v2j.py`
  après chaque tour), que `garde_banc_mistral.py` exige à 600 000 dès la 1re conversation.
- **P8 (31/10, point de méthode accordé par Jarvis)** : à échéance longue, un tour qui s'emballe ne coupe plus, il finit
  en « length » puis en réponse vide (V-INF-04.1 sur les DEUX bras de l'éclaireur L3, 31/10). Ce cas est une **panne
  comptée** (D2/D8), pas un arrêt au premier : aménagement du contrôle commun à écrire (une réponse vide dont les
  derniers appels au cerveau finissent en « length » n'est pas un artefact manquant ; toute autre erreur l'est
  toujours), avec témoins (un tour vide sans « length » arrête toujours ; un artefact manquant arrête toujours).
  **Seuil fixé avant le jeu**, sur le taux des éclaireurs (L2 : 0 sur 15 tours par bras ; L3 : 1 sur 13 par bras, sur des
  conversations choisies parmi les plus lourdes ; ensemble 1 sur 28 par bras, soit environ 3 attendues sur 79) : **arrêt
  si un bras dépasse 8 pannes de ce type (10 %), ou si B en compte plus de A + 3** à un point quelconque du jeu.
- **P7 (31/10)** : levier `ORIENTIA_BANC_SANS_L2` et `garde_banc_mistral.py` (aucun effort envoyé, chaque appel au cerveau
  servi par `zai-glm-5-3`, plafond par appel relevé), avec leurs témoins, dans les deux racines.

## 1. Ce qui est joué

- **[v2u] Une seule variable : le code de la vitesse.** **Mis à jour le 31/10 après P3** : A = la v2t servie en prod
  depuis le 30/10 (main 2a48941f, `src_v2_sha` f9853139b994 ; racine refaite au go par `preparer_racine_a.sh` sur cette
  REF) ; B = la v2u (`feat/vitesse-lot3`, fusion de main 6ab36390, `src_v2_sha` **04de516450c5** relevé sur `git archive`,
  53235ba9) : B305, L2 (éteinte sur ce banc), M1 à M5, L3b. Même base de la v2t finale (**2e86c1b31161**, canonique
  47892be34907 ; copie `~/projets/.orientia-bases-ref/v2t_finale_2e86c1b31161.sqlite`, empreinte relue avant et après),
  même prompt v10 8c50fd5d2442, même corpus feb4fb4806ed. Construites par `src.api.v2.demarrer()` : refus si une empreinte diffère.
  Gate Mistral fermé, aucun levier `ORIENTIA_SABOTAGE_*` posé.
- **Cerveau** : **Mistral** (`ORIENTIA_CERVEAU=mistral`, `zai-glm-5-3` au point d'accès UE, clés de la prod par
  `railway run`), témoin `cerveau.choix()` (actif « mistral ») avant le 1er appel de chaque bras.
- **[v2u] L2 éteinte sur les deux bras** par le levier de banc `ORIENTIA_BANC_SANS_L2=1` (`versions/v2j.py`, hors de
  `src/v2` : empreinte inchangée ; sans effet sur la v2t, qui n'envoie aucun effort). Témoin hors ligne : sans le levier,
  la réécriture des seuls chiffres envoie « none », que Mistral refuse en 400 (réponse de la sonde du 26/10 reproduite) ;
  avec le levier, aucun effort n'est envoyé. Garde au jeu (`garde_banc_mistral.py`) : aucun `reecriture_effort` dans les
  traces. Date figée au 2026-10-13, la même que les éclaireurs.
- **[v2u] Échéance longue 600 s** (`ORIENTIA_BANC_ECHEANCE_S`) sur les deux bras : aucun tour coupé, donc ni tour
  « indéterminé » ni secours d'échéance qui cacherait une réponse ; l'échéance de 120 s du produit s'applique ensuite en
  temps normalisé (`src/eval/multiversion/temps_normalise.py`).
- **Banc** : vertical seul, `battery_verticale.json`, 57 conversations, **79 tours par bras**, 158 en tout. Conversation
  par conversation, bras alternés (A B, puis B A), en série, le même jour (Scaleway refuse au-delà de 2 ou 3 conversations
  simultanées, B113).

**Ce que ce banc NE mesure PAS** (à dire tel quel dans le rapport) :
- **L2** (réécriture des seuls chiffres sans réflexion) : éteinte chez Mistral, qui refuse « none ». L2 est mesurée par
  l'éclaireur L2 du 30/10 chez Scaleway (C1 à C5 tenus, `../2026-10-30_eclaireur_l2/RAPPORT.md`) et par le test court
  chez Scaleway avant la prod (section 7, D13 et C4). Le gain de L2 n'entre donc pas dans V1 à V4 de ce banc.
- **Le débit et les pannes de Scaleway**, cerveau de la prod : le débit de Mistral n'est pas celui de Scaleway. V1 à V3
  sont en temps normalisé (indépendants du débit) ; le temps réel servi en prod relève du test court.
- **La bascule Scaleway -> Mistral** de la prod (`src/api/cerveau.py`) : aucun appel ne part chez Scaleway sur ce banc.

## 2. Juge

Comme au banc de la v2q : agent `juge-aveugle`, Sonnet 5.5, effort medium, une passe, sur abonnement (`claude -p` par
`judge_v2/juge_stdin.sh` de ce dossier, qui refuse une `ANTHROPIC_API_KEY`), cartes S figées du 26/09, graine
`banc-commun-v2u-<date du go>`, les 158 tâches dans la même passe, gel des réponses jugées (`GEL_JUGE.json`) avant la
préparation. 0 USD.

## 3. Ce qui fait « réussi » (tous les points durs tenus)

**Justesse (dure)** : D1a, D1b, D1c exactement comme au banc de la v2q (section 3 de sa règle), v2u à la place de la v2q
et v2t à la place de la v2p, y compris le rejeu ciblé à une erreur de fait près (deux passes par version, dans le
plafond) et l'échec franc à deux erreurs ou plus.

**Santé (dure), contrôles par le code** (`controles_code_v2u.py`, fonctions du banc de la v2q importées telles quelles,
précisé le 30/10 en écrivant le script, avant tout jeu) : D2, D2bis, D3, D5, D6, D7 (**servi par Mistral** seul,
`zai-glm-5-3` sur chaque appel au cerveau, aucun refus 400 ; changé le 31/10), D8 (à échéance longue, une échéance réelle est une panne), D9 (paramètres d'outil invalides), D11 (2e tour sans
profil : B au plus A + 1 ; L3b enregistre le profil par le code). D4 non applicable au vertical. **Relevés sans
décider** : D10 (gain en temps réel, remplacé par V1 à V3 en temps normalisé) et D12 (régression propre à la v2q).

**Réécriture (dure), ajoutée le 30/10 après l'éclaireur L2, accordée par Jarvis à 13h51, avant tout jeu du banc** :
- **D13** : pour chaque réécriture des deux bras, les phrases absentes du brouillon d'avant réécriture sont extraites par
  script, puis lues ; compte d'affirmations de fait ou d'interprétations nouvelles absentes du brouillon et des sources :
  B au plus A. Seuil relatif, pas zéro : A en produit aussi (éclaireur L2 : phrases changées par réécriture pour chiffres
  seuls, médiane 1,5 en B contre 3,5 en A, ajouts d'interprétation dans les deux bras, `../2026-10-30_eclaireur_l2/RAPPORT.md`).
  Extraction affinée avant le banc sur les traces de l'éclaireur L2 (un diff phrase à phrase compte aussi les
  reformulations) ; script et témoins committés avant le go du banc.
- **Relevés sans décider** (éclaireur L2, remarques de Jarvis) : CVEC citée ou non sur les questions de prix, par bras ;
  sources écrites par le modèle sans lien ou en double, par bras (B340).

**Vitesse (dure)** [v2u], en temps normalisé, échéance de 120 s appliquée après coup :
- **V1** : médiane du tour de B au moins 5 s sous celle de A (projeté -11 s par la phase 0, `PHASE0-et-PLAN.md`).
- **V2** : p90 de B au plus celui de A.
- **V3** : échéances simulées à 120 s de B au plus celles de A.

**Coût (dur)** [v2u] :
- **V4** : coût médian par tour **au prix de Mistral** (`zai-glm-5-3` : 1,4 USD entrée, 4,4 sortie, 0,14 entrée en cache
  par million, `src/eval/battery/config.py`, lus sur docs.mistral.ai le 25/09 et le 06/10), B au plus A ; changé le
  31/10.

Si la justesse tient et qu'un seul critère de vitesse ou de coût manque, le verdict est « non concluant » et Matteo
tranche ; si la justesse ne tient pas, échec, quoi que disent les temps.

**M1 gardé** (décision de Jarvis du 31/10 après l'éclaireur L3, `../2026-10-30_eclaireur_l3/RAPPORT.md`) : K2 de
l'éclaireur (réflexion du 1er appel sur les tours de santé) n'a pas tenu sur 4 tours (+32 %), mais le bilan au tour
entier y est neutre à légèrement favorable (-7 % de réflexion, -21 % de coût, porté par un seul tour) et dans le bruit des
tours sans mécanisme. **Relevé ici tour par tour** sur tous les tours de santé où M1 agit : réflexion du 1er appel, du
tour entier, appels à `chercher_connaissance`, temps normalisé, coût, contre A ; attribution contre les tours sans
mécanisme (section 4). Levier d'extinction : `sante_d_office_absente`.

## 4. Attribution tour par tour [v2u] (relevé qui ne change pas le verdict)

La v2u porte huit mécanismes ; le banc ne doit pas seulement dire si l'ensemble tient, mais **à quoi tient chaque
écart**, pour pouvoir éteindre un mécanisme par son levier sans rejouer tout le banc à l'aveugle. `attribuer.py`, sur
les 79 paires (même conversation, même tour, A et B) :

1. **Mécanismes actifs du tour de B**, lus dans sa trace (`mecanismes` de `../2026-10-30_eclaireur_l3/lire_eclaireur.py`) :
   M1 (`sante_d_office`), M2 (une note « compris comme » ou « Rayon choisi par l'outil »), M3 (`bloc_resolu`), M4
   (`a_la_demande`), L3b (`profil_par_le_code`), L2 (`reecriture_effort` à « none »), B305 (`reecriture_sautee`). M5 (la
   liste d'outils réduite) agit sur tous les tours de B et n'a pas de marque par tour.
2. **Écarts du tour, B moins A** : temps normalisé, coût, jetons de raisonnement des appels à outils, appels d'outils
   ratés, erreurs de fait du juge, note « références ».
3. **Bruit du jour** : sur les tours de B où aucun mécanisme marqué n'est actif (seul M5 agit), médiane des écarts
   absolus de temps normalisé. Un effet n'est attribué à un mécanisme que s'il dépasse ce bruit.
4. **Par mécanisme** : nombre de tours où il est actif, médiane des écarts de temps, somme des écarts de coût, erreurs de
   fait de B contre A sur ces tours. Les tours où il est **seul** actif (avec M5) donnent l'attribution directe ; les
   tours à plusieurs mécanismes sont publiés à part, « partagés », jamais répartis par une règle inventée.
5. **Chaque erreur de fait de B que A ne fait pas** est listée avec les mécanismes actifs de son tour et relue à la
   main : la relecture dit si le mécanisme en est la cause (une section santé d'office mal lue, un homonyme mal
   tranché, une valeur de bloc...) ou non. En cas d'échec de D1, cette liste désigne le mécanisme à éteindre par son
   levier ; **aucun nouveau banc sans go**.

## 5. Budget et arrêts (refait le 31/10 au prix de Mistral, P4)

| Jeu | Tours | Coût | Plafond |
|---|---|---|---|
| Éclaireur L2 (Scaleway, 30/10) | 2 × 15 | 4,58 USD, joué | 8 USD |
| Éclaireur L3 (Scaleway, 30/10 et 31/10) | 2 × 13 lus | 7,45 USD, joué | 9 USD |
| **Banc commun (Mistral)** | 2 × 79 | **12 USD estimés** | **15 USD** |

- **Estimation, mesurée sur les traces** : coût facturé d'un tour à échéance longue au prix de Mistral (`zai-glm-5-3` :
  1,4 USD par million en entrée, 0,14 en cache, 4,4 en sortie, `src/eval/battery/config.py`), appliqué aux jetons des
  tours des éclaireurs (joués à échéance longue chez Scaleway, même modèle), avec la part d'entrée en cache mesurée sur la
  recette de la v2t chez Mistral du 30/10 (68,8 %, `../2026-10-30_recette_v2t/v2t__vertical.jsonl`) : moyenne par tour de
  0,061 à 0,087 USD selon le jeu (L2 v2u 0,061 ; L2 v2t 0,071 ; L3 v2u 0,083 ; L3 v2t 0,087) ; retenu 0,075, soit
  158 x 0,075 = 11,9 USD. Les conversations des éclaireurs sont parmi les plus lourdes du vertical : estimation haute.
- **Recoupement** : la recette de la v2t chez Mistral (79 tours, échéance de 120 s) a été facturée 4,79 USD (0,061 par
  tour) ; 13 tours y étaient coupés à 120 s, qui iront au bout ici.
- **Borne haute sans cache** : environ 1,6 fois plus (7,77 USD au prix publié contre 4,79 facturés à la recette), soit
  19 USD : le plafond de 15 arrête avant.
- **Plafond 15 USD**, rejeu ciblé de D1 compris (deux passes par version à une erreur de fait près, comme au banc de la
  v2q). La garde de budget compte le facturé (`cout_facture_usd`, corrigé pour les réponses vides le 31/10, dbc94ed1).
- Arrêts du banc : plafond de 15 USD ; C: sous 12 Go (règle du 29/10, rappelée par Jarvis le 31/10) ; mémoire sous
  1 500 Mo ; garde du 402, garde d'artefact (celle de l'éclaireur L3), `garde_echeance.py`, `garde_banc_mistral.py`
  après chaque conversation ; seuil de pannes de P8 ; premier échec d'un lanceur hors pannes de P8.
  1re conversation : V-SAN-10 (M1 dès le 1er tour, garde non vide d'emblée).

## 6. Au go, avant le 1er appel

1. Recopier le go de Matteo, les SHA de A et de B, la date figée.
2. Vérifier P1 à P5 (liens vers leurs traces dans ce fichier).
3. Demander le tour à Jarvis.
4. Témoins de démarrage des deux bras dans `temoins_demarrage.jsonl`.
5. Jeu, gel des réponses, juge, `controles_code_v2u.py`, `attribuer.py`, rapport.

Note sur le bruit (mesure du 30/10 sur le banc de la v2q, 79 paires, `attribution_2026-10-27_banc_v2q.json`) : l'écart
absolu médian de temps normalisé d'un tour à l'autre y vaut 22,2 s ; c'est une borne haute du bruit, pas le bruit :
la v2q diffère de la v2p par un paramètre qui agit sur chaque tour (« none » au 1er appel) (tours coupés, donc estimés : 26 pour la
v2p, 23 pour la v2q ; à échéance longue, aucun tour n'est estimé, le bruit devrait baisser, non établi). Un mécanisme ne sera
donc dit « au-delà du bruit » que sur un effet franc ; la plupart des effets par mécanisme resteront « dans le bruit »
sur 79 tours, et l'attribution servira surtout à localiser les erreurs de fait propres à B.

## 7. Test court chez Scaleway avant la prod (31/10, Matteo 13923, décision de Jarvis)

Après un banc commun réussi chez Mistral, et avant toute mise en prod de la v2u (cerveau de la prod : Scaleway) :
- v2u seule, chez Scaleway, base et racine du banc, échéance longue et plafond par appel relevés, toutes les gardes ;
- **au moins une réécriture « none » réelle** : la 1re conversation est une conversation qui a réécrit pour les seuls
  chiffres aux deux passages de l'éclaireur L2 (V-INF-13 le 29/10 sur la v2s et le 30/10 sur les deux bras) ; la garde
  L2 (`../2026-10-30_eclaireur_l2/lire_eclaireur.py garde`) exige alors « none » ; si aucune réécriture des seuls
  chiffres n'a lieu sur tout le test, il ne passe pas (il ne prouverait rien) ;
- en plus des points habituels (servi par Scaleway, aucune bascule, /health et empreintes) : **C4** (0 `</think>`
  servi, 0 erreur due à `reasoning_effort`) et **D13** (phrases nouvelles des réécritures, lues) ;
- taille et plafond à fixer avec le go (ordre de grandeur : 3 à 5 conversations, sous 1 USD au coût de l'éclaireur L2).
