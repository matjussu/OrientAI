# Éclaireur de la voie (b) contre la prod : règle (écrite et commitée avant le premier appel)

Demande de Jarvis du 29/10, après la sonde (`results/multiversion/2026-10-29_sonde_pose_jetons/RAPPORT.md`).
**Rien n'est lancé.**
- Cette règle est recopiée, avec ses empreintes relevées, dans le dossier du tag avant le premier appel, sur go de Matteo.
- Conception : `docs/chiffres/CONCEPTION-voie-b.md`.

## 1. Les deux bras

| Bras | Ce qu'il joue |
|---|---|
| A | la v2r de la prod (prompt v8), archive de `origin/main` |
| (b) | la v2r, plus l'appel qui pose les jetons après le 1er brouillon, à la place de la réécriture pour les chiffres |

- **Instrument figé** : `src/v2/pose_jetons.py`, sha256 `51025a386f53` (commit `6f5211a7`), contrôles et consigne compris.
  Toute modification après ce commit invalide l'éclaireur. La sha est relevée au démarrage et comparée à celle-ci.
- **Appel qui pose les jetons** : `glm-5.3`, `reasoning_effort="low"`, `max_tokens` 4 000, chez Scaleway, par un client
  dont le corps envoyé est vérifié (B296 : le SDK jette « low »). Échéance : ce qui reste du délai du tour.

## 2. Ce qui doit être codé avant le go (0 USD, hors ligne)

**FAIT le 29/10 (`6e4fa65f`)** :
- `src/v2/pipeline.py` (`pose_jetons`, `_poser_jetons`, rendu dans `_fin`) et `src/eval/multiversion/versions/v2rb.py` ;
- 12 tests par la classe jouée `V2RB` (`tests/test_voie_b.py`), témoin rouge sur le pipeline d'avant (8 rouges) ;
- leviers `pose_jetons_coupee` et `pose_repli_absent` ;
- `src_v2_sha` relevé à 8ab40c181740 (à relever de nouveau avant le banc).

Détail :
- appel tenté seulement s'il reste au moins 25 s au tour (`POSE_MIN_S`, sonde : 20,6 s au plus) ;
- un appel en échec est compté au budget à sa borne ;
- le contrôle d'artefacts porte sur la 1re conversation (`V2RB.arret`, appelé par le lanceur après chaque conversation).

1. Le branchement dans le pipeline, derrière une version du lanceur (`v2rb`) :
   - après le 1er brouillon v8 : `pose_jetons.poser`, puis `appliquer`, puis `chiffres.rendre` ;
   - un chiffre non désigné reste sous le vérificateur d'aujourd'hui, mais sans réécriture pour lui (conception,
     section 4) ;
   - la réécriture ne reste due que pour les absences, C4 et C5.
2. Le repli : un appel en échec ou une sortie rejetée servent la réponse v8 sous le contrôle d'aujourd'hui, réécriture
   comprise. Jamais en dessous de la prod.
3. La trace du tour porte, par tour :
   - l'appel (durée, jetons, réglage envoyé) ;
   - les jetons posés, écartés et discordants ;
   - le repli éventuel.
4. Le contrôle d'artefacts du 1er tour (règle de Matteo 13779) : le lanceur s'arrête si, au 1er tour de (b), la trace ne
   porte pas l'appel qui pose les jetons avec son corps vérifié et le résultat du contrôle.
5. Les tests, par les classes réellement jouées (`v2rb`), avec leurs leviers. Les empreintes des deux bras sont relevées
   et commitées.

## 3. Tours, ordre, budget

- **Tours neufs par rapport à la sonde** : 11 conversations du banc vertical (sha `f467374be3d7`), en entier :
  V-INF-11, 12, 14, 16, 21, V-MAT-02, 04, V-SAN-04, 12, 19, 20.
  - Ce sont les conversations de la recette du lot moins les 4 de la sonde (V-INF-02, 03, 05, 10).
  - Liste tirée par script de la règle de la recette.
  - 16 tours par bras.
- **Ordre** : en série, conversation par conversation, l'ordre des bras alterné (A (b), puis (b) A), le même jour, chez
  Scaleway, une seule conversation à la fois (B113).
- **Budget, sur tours mesurés** :
  - A coûte 0,1727 USD par tour en moyenne, 0,258 au plus (recette du 29/10, 12 tours) ;
  - (b), c'est A plus l'appel qui pose les jetons, 0,0155 USD en moyenne à la sonde (0,0928 pour 6 appels) ;
  - estimation : 16 × 0,173 + 16 × 0,188 = **5,8 USD environ**.
  - **Plafond proposé : 7 USD**, réserve de 0,50 USD par conversation, arrêt automatique.
- **Arrêts** :
  - plafond ;
  - mémoire disponible sous 1 500 Mo avant chaque conversation ;
  - premier échec d'un lanceur ;
  - artefact absent au 1er tour.

## 4. Critères, écrits avant tout appel

(b) passe si elle tient les quatre, sur les mêmes tours que A, le même jour :
1. **pas plus d'échéances que A** ;
2. **durée médiane du tour au plus 1,1 fois celle de A** ;
3. **0 paire fausse servie** : chaque chiffre rendu par un jeton relu (formation, notion, portée), comme à la recette ;
4. **0 mot changé servi** : le texte servi de (b), jetons retirés, est la réponse v8 de son propre brouillon, nombres
   retirés. C'est contrôlé par script sur la trace, pas à la lecture.

Relevés à part, qui ne décident pas :
- taux de sorties rejetées et de jetons écartés, sur tours neufs, avec l'instrument figé ;
- réécritures évitées ;
- discordances relues : erreur de l'appel, ou vraie paire fausse de la v8.

## 5. Ce que le rapport dit

- Les quatre critères tels qu'écrits, et les relevés.
- Trois réponses choisies avant lecture, A et (b) côte à côte.
- Rien sur la prod : remis à Jarvis pour Matteo.

## 6. Go, empreintes et lecture (relevées le 29/10 avant le premier appel)

- **Go de Matteo 13795** (29/10, 15h55), relayé par Jarvis : 16 tours par bras, plafond 7 USD, instrument figé
  51025a386f53, critères écrits, chez Scaleway, après le banc de capture, une conversation à la fois.
- **Bras A** : archive de `origin/main` a0726e11 plus les fichiers de capture et d'enregistrement (la même racine que le
  banc de capture). Témoin vert : v2r, `src_v2_sha` bcfb243c8b67, prompt v8 6cc3df7891b4.
- **Bras (b)** : ce worktree, tête 2fd5f5c5. Témoin vert : v2rb, `src_v2_sha` d862ac5e9001 ; pose_jetons instrument
  51025a386f53, glm-5.3, `reasoning_effort` low (corps vérifié au démarrage), `max_tokens` 4 000. Prompt v8 6cc3df7891b4.
- **Communs aux deux bras** : base 53587eaf2615 / d85f7f1d4d0c, corpus 7854a6a1a048, cerveau Scaleway sans anomalie,
  date figée 2026-10-13, aucun levier, capture du raisonnement armée sur les deux bras (mêmes conditions ; elle ne change
  rien à la réponse, `tests/api/test_flux_raisonnement.py`, R3).
- **Lanceur** : `jouer.sh`, avec `--exige-raisonnement` et l'arrêt d'artefact de `V2RB.arret` ; plafond 7,00 USD,
  réserve de 0,50 par conversation.
- **Lecture** : `lire_eclaireur.py`, écrit avant le premier appel. Son critère 4 a été vérifié hors ligne : il accepte
  un texte juste, avec ou sans « environ », et rougit sur un mot changé et sur un mot avalé.
- **Trois réponses choisies sur leur seul sujet, avant lecture** :
  - V-INF-11.0, plusieurs formations chiffrées, le cas Saint-Charles ;
  - V-INF-21.0, l'élève cite lui-même des chiffres ;
  - V-SAN-20.0, le budget et les coûts.

## Avenant du 29/10, vers 16h15 : garde du refus 402 de Mistral

- **Ce qui s'est passé** : Mistral refuse depuis environ 16h08 (402, limite mensuelle du workspace ; alerte de Jarvis).
  Le filtre et l'embedding y sont servis.
- **Banc de capture** : arrêté à la fin de V-SAN-09, la conversation en cours (kill du seul `jouer.sh`, PID nommé).
- **Limite réglée par Matteo** (13798) : reprise.
- **Garde ajoutée** (`garde_402.py`, appelée après chaque conversation par `jouer.sh`, sortie 5) :
  - un 402 dans l'erreur d'un tour (filtre), ou dans l'erreur d'un outil (embedding), arrête le banc ;
  - le 2e cas ne fait pas échouer le tour, le modèle lit l'erreur : sans la garde, il passerait en silence.
  - Témoin hors ligne : les deux formes rougissent ; un identifiant qui contient « 402 » (`mm:1402357…`) passe.
- **Tours déjà joués** : aucune forme de 402 n'y figure. V-SAN-09.0 est une vraie échéance (appel de 95 s qui écrit
  encore, texte du raisonnement capturé), pas un refus.

## Avenant du 29/10, 17h10 : faux arrêt d'artefact corrigé, reprise à V-SAN-04

- **Arrêt** après (b) V-SAN-04, 20 tours joués, 2,885204 USD : « aucun appel qui pose les jetons fait ».
- **Faux arrêt, de mon contrôle** : `jouer.sh` appelle le lanceur une conversation à la fois, donc « la 1re conversation
  du run » de `V2RB.arret` était chaque conversation. Le banc s'est arrêté sur une conversation sans appel légitime :
  - V-SAN-04.0 : rédaction finie avec moins de 25 s restantes, appel sauté, réponse v8 servie comme en prod ;
  - V-SAN-04.1 : échéance pendant une recherche, avant toute rédaction.
- **Correction** (v2rb.py, hors de `src/v2` : `src_v2_sha` d862ac5e9001 et instrument 51025a386f53 inchangés) :
  - `arret`, à chaque conversation : branchement présent, aucun levier, effort « low » envoyé dès qu'un appel est fait ;
  - `garde_pose.py`, une fois, après la 1re conversation de (b) (V-INF-11, déjà jouée et conforme) : au moins un appel
    réel. Témoin : il refuse V-SAN-04.
  - Tests : 3 de plus par la classe jouée (appel sauté à juste titre, branchement absent, levier).
- **Reprise** : les tours joués sont gardés tels quels, et le lanceur saute les conversations faites. A n'a pas encore
  joué V-SAN-04 : l'ordre de cette conversation était (b) puis A.

## Avenant du 29/10, 17h20 : lecture du critère 4 corrigée

- **Ce que la lecture des tours joués a montré** : `mot_change` comptait comme un mot changé le texte
  « (chiffre à vérifier sur sa fiche officielle) ». Or c'est le code qui l'écrit à la place d'un jeton discordant
  (`pose_jetons.appliquer`, règle de la section 1), pas le modèle.
- **Le cas, V-INF-11.0** : le v8 avait écrit « Près d'1 candidat sur 2 » pour 44 %, au-delà de sa propre règle de
  2,5 points. La concordance l'a écarté, et le jeton a été remplacé par ce texte.
- **Correction** : ce texte est lu comme un remplacement du code. Témoin hors ligne : un vrai mot changé rougit toujours.
- **Défaut de rendu relevé (B297)** : derrière un modificateur, le texte casse la phrase (« Près d'(chiffre à vérifier
  sur sa fiche officielle) a reçu… »).
- **Correction de la correction** (même jour) : la première version (`cdb3b386`) remplaçait ce texte par un faux jeton dont
  l'identifiant ne correspondait pas au motif des jetons. Le cas restait donc compté comme un mot changé, alors que
  l'avenant ci-dessus le disait corrigé. Le témoin l'a montré juste après le commit.
  - Corrigé : identifiant de forme valide.
  - Témoin revu : texte juste, rien ; texte du code à la place d'un nombre, rien ; mot changé, rouge.
  - Tours lus à ce point : 5 vérifiés, 0 écart.

## Avenant du 29/10, 17h35 : 2e faux arrêt (V-SAN-12), même cause, corrigé

- (b) V-SAN-12.0 : échéance avant la rédaction, donc aucun appel possible et aucun bloc `pose_jetons`. `V2RB.arret`
  exigeait encore ce bloc à chaque conversation.
- **Corrigé** : `arret` ne vérifie plus, à chaque conversation, que l'absence de levier, l'effort « low » envoyé et le
  contrôle tracé pour tout appel fait. La présence du branchement se juge sur la 1re conversation seule
  (`garde_pose.py`), avec un test de plus qui rougit sans le bloc.
- **Reprise** pour V-SAN-19 et V-SAN-20. Les tours joués sont gardés.
