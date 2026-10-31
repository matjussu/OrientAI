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

- **[v2u] Une seule variable : le code de la vitesse.** A = la v2t (racine de `preparer_racine_a.sh`, la même que les
  éclaireurs, SHA à recopier au go ; `src_v2_sha` ac7688dd9627 au gel) ; B = la v2u (`feat/vitesse-lot3`, SHA à recopier
  au go ; bec08e16eade au 30/10) : B305, L2, M1 à M5, L3b. Même base du gel de la v2t (2c614d46a01f), même prompt v10
  8c50fd5d2442, même corpus feb4fb4806ed. Construites par `src.api.v2.demarrer()` : refus si une empreinte diffère.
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

## 5. Budget et arrêts

| Jeu | Tours | Estimation | Plafond |
|---|---|---|---|
| Éclaireur L2 | 2 × 15 (tours qui réécrivent, 0,20 USD) | 6,0 USD | 8 USD |
| Éclaireur L3 | 2 × 21 | 6,9 USD | 9 USD |
| Banc commun | 2 × 79 | 26,1 USD | 30 USD |
| **Total** | 230 tours | **39,0 USD** | **47 USD** |

- Coût d'un tour : 0,165 USD en moyenne sur les 165 tours de la phase 0 (v2p à v2s, prompt v8, échéance longue estimée ;
  `CONCEPTION-L2.md`, section 7). **Non établi pour la v2t et la v2u** (prompt v10, base du gel) : recalculé au P4 sur
  les éclaireurs. Le juge est sur abonnement (0 USD).
- **Plus haut que les 35 USD annoncés le 30/10** : l'éclaireur L3 tiré compte 21 tours par bras, non 12. Variante
  écrite d'avance si le chiffre doit baisser, à choisir avant le go et non après : éclaireur L3 à 1 conversation par
  type (6 conversations, tirage à refaire par le même script avec `PAR_TYPE = 1`), coût à relever sur le nouveau tirage ;
  K2 y perdrait des tours de santé.
- Arrêts du banc (script de jeu des éclaireurs, repris) : plafond (à refixer au prix de Mistral, P4) ; C: sous 12 Go
  (règle du 29/10, rappelée par Jarvis le 31/10) ; mémoire sous 1 500 Mo ; garde du 402 après chaque conversation ;
  garde d'artefact après chaque conversation (celle de l'éclaireur L3) ; `garde_echeance.py` ; `garde_banc_mistral.py` ;
  premier échec d'un lanceur. 1re conversation : V-SAN-10 (M1 dès le 1er tour, garde non vide d'emblée).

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
