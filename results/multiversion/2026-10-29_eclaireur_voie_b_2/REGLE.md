# Éclaireur 2 de la voie (b) contre la prod : règle proposée (29/10, Claudette 2)

Demande de Jarvis du 29/10, après l'éclaireur 1 (`results/multiversion/2026-10-29_eclaireur_voie_b/RAPPORT.md` : C1
tombé, 4 échéances contre 3, aucune due à l'appel ; C2 à C4 tenus) et les correctifs du rendu (`33423edd`).
**Rien n'est lancé.** La règle est recopiée, avec ses empreintes relevées, dans le dossier du tag avant le premier appel,
sur go de Matteo.

## 1. Ce qui change depuis l'éclaireur 1

- **Instrument figé** : `src/v2/pose_jetons.py`, sha256 `43150eec0758` (commit `33423edd`).
  - B297 : un nombre discordant part avec son modificateur.
  - B298 : un nombre concordant derrière « plus de » garde le texte v8.
- **Pipeline** : seule la phrase relevée par les règles de paire est retirée (V-MAT-02.1). `src_v2_sha` 474a1ca7999c au
  29/10, à relever de nouveau.
- **Rejeu hors ligne** des tours de l'éclaireur 1 sur ce rendu (`docs/chiffres/mesures/rejeu_voie_b/`) :
  - B297 1 -> 0, élision 1 -> 0 ;
  - phrases retirées 2 -> 1 ;
  - 0 mot changé servi ;
  - les mêmes 89 valeurs écrites.
- **Ce qui ne change pas, par décision mesurée** : le nom de la formation reste écrit à chaque proposition (B298, la
  répétition). En (b), 13,2 % des paires concordantes ont un échange silencieux possible avec une autre formation de même
  valeur (`resultat_nom_par_bloc.json`). « Un nom par bloc » y serait aussi risqué qu'en v9 (B292, 11 %).

## 2. Le critère d'échéance, décidé ici, et pourquoi

**Ce qui ne va pas avec le critère strict** (« pas plus d'échéances que A », éclaireur 1) : à bras **identiques**, il
tombe par hasard 41 % du temps à 16 tours, et 43 % à 27 tours. Taux d'échéance mesuré de la prod : 3 sur 16 à
l'éclaireur 1, 4 sur 19 au banc de capture, soit environ 20 %. Calcul exact sur deux lois binomiales indépendantes,
reproductible en 5 lignes, consigné au rapport. Ce critère ne sépare pas le mécanisme du hasard.

**Où le mécanisme agit** :
- jusqu'à la fin de la 1re rédaction, le code des deux bras est le même : recherches, rédaction v8, même prompt ;
- (b) ne change le chemin qu'**après** : il retire la réécriture pour les chiffres, et il ajoute l'appel qui pose les
  jetons.
- Une échéance survenue avant la 1re rédaction est donc de la variance du modèle, quel que soit le bras. Éclaireur 1 :
  2 des 4 échéances de (b), 1 des 3 de A.

**Critères décisifs** :
- **C1a** : sur les tours où la 1re rédaction a fini dans les deux bras, les échéances survenues **après** elle (pendant
  une réécriture ou l'appel qui pose les jetons) ne sont pas plus nombreuses en (b) qu'en A.
  - Appliqué à l'éclaireur 1, pour exemple, et non pour réviser son verdict : 13 tours rédigés dans les deux bras,
    1 échéance après la rédaction en A, 1 en (b) (V-SAN-20.1 des deux côtés), tenu. Vérifié par script le 29/10.
- **C1b** : **0 échéance pendant l'appel qui pose les jetons lui-même.** C'est la seule échéance que (b) peut causer
  seul. L'appel est sauté s'il reste moins de 25 s, mais ce plafond reste à prouver.
- **C1c, garde-fou** : le total des échéances de (b) ne dépasse pas celui de A de plus de 2. À bras identiques, ce
  garde-fou tombe par hasard dans environ 30 % des cas (calcul ci-dessus) : c'est une alarme sur une dérive large, pas
  une mesure fine.

Le total brut des échéances des deux bras est rapporté tel quel, sans décider.

## 3. Ce qui est joué

- **A** : la v2r de la prod (archive de `origin/main`, plus les fichiers de capture et d'enregistrement), prompt v8.
- **(b)** : `v2rb`, instrument `43150eec0758`, glm-5.3 « low » par un client dont le corps est vérifié (B296).
- **Tours** : 21 conversations entières du vertical, **neuves pour (b)** (ni à la sonde ni à l'éclaireur 1), tirées par
  graine (29102026), 7 par domaine :
  - informatique : V-INF-06, 08, 09, 13, 17, 19, 20 ;
  - santé : V-SAN-02, 03, 05, 07, 14, 15, 18 ;
  - maths : V-MAT-06, 08, 09, 10, 11, 13, 14.
  - **27 tours par bras.** Six de ces conversations ont été jouées par la prod seule au banc de capture : elles restent
    neuves pour (b).
- **Ordre** : en série, une conversation à la fois, bras alternés, le même jour, chez Scaleway (B113).
- **Budget, sur tours mesurés** : 0,173 USD par tour au plus haut mesuré (A à la recette ; A à l'éclaireur 1 : 0,144,
  (b) : 0,135), soit 27 × 2 × 0,173 = **9,3 USD environ**.
  - **Plafond proposé : 11 USD**, réserve de 0,50 USD par conversation.
- **Arrêts** :
  - plafond ;
  - mémoire sous 1 500 Mo ;
  - garde du 402 après chaque conversation ;
  - artefact : `V2RB.arret` à chaque conversation, `garde_pose.py` sur la 1re ;
  - premier échec d'un lanceur.

## 4. Les autres critères (décisifs, écrits avant)

- **C2** : durée médiane du tour de (b) au plus 1,1 fois celle de A.
- **C3** : 0 paire fausse servie. Chaque valeur écrite depuis un jeton est relue avec sa ligne (`a_relire.md`).
- **C4** : 0 mot changé servi, par script sur la trace. Lecture du critère 4 étendue au texte de remplacement du code et
  au modificateur retiré avec un nombre discordant (`rejouer.py`, `mot_change`), avec un témoin qui ajoute un mot.
- **C5, forme** : 0 occurrence servie de « d'(chiffre », « de (chiffre » (B297) et d'élision devant une valeur du code
  (B298), par script sur la réponse servie.
- **C6, contenu** : aucune phrase juste retirée après la pose. Chaque phrase retirée est relue ; une phrase juste retirée
  fait tomber le critère.

Relevés sans décider :
- réécritures et coût des deux bras ;
- rejets de l'appel (texte changé) et jetons écartés ;
- discordances relues : erreur de l'appel, ou vraie faute de la v8 ;
- appels sautés et leur motif.

## 5. À faire avant le go (0 USD)

- `lire_eclaireur.py` du nouveau tag, avec C1a, C1b, C1c, C4 étendu et C5, chacun avec un témoin qui rougit sur un cas
  fabriqué. `jouer.sh` avec les gardes du 402 et de la 1re conversation.
- Empreintes des deux bras relevées et commitées ; témoins de démarrage verts.
- Trois réponses choisies sur leur sujet avant lecture, écrites dans la règle du tag.

## 6. Avenant du 29/10 au soir, avant le premier appel (go de Matteo 13810, option 1 validée par Jarvis)

**Pourquoi un avenant.** La règle ci-dessus a été écrite quand la prod servait la v2r. La v2s (P2) est en prod depuis le
29/10 à 17h39 (merge 32abb9bb, déploiement 2021cee0). Le go demande A = la prod du jour. Opposer la v2s à la v2rb
(construite sur la v2r) aurait mêlé P2 et le mécanisme : 37 fichiers de `src/` changés de a0726e11 à 7abafae2, dont
`outils.py` (+306 lignes), `metiers.py` et la base. Jarvis a donc validé l'option 1 : les deux bras sur la v2s.

**Ce qui change** (le reste de la règle tient tel quel) :
- **A** : la v2s de la prod. Racine : archive de `origin/main` 7abafae2, plus les 6 fichiers de capture et
  d'enregistrement de la tête de branche (`src/api/flux_scaleway.py`, `src/api/cerveau.py`, `lanceur.py`, `__main__.py`,
  `versions/v2i.py`, `versions/v2j.py`), rien sous `src/v2`. Comparé fichier à fichier : hors de `src/v2`, la racine
  ne diffère du worktree que par les versions de banc.
- **(b)** : `v2sb` (`src/eval/multiversion/versions/v2sb.py`), la voie (b) de `v2rb` posée sur la v2s, après le merge
  normal d'origin/main dans `feat/verificateur-chiffres` (724419cb), sans réécriture d'historique. Instrument inchangé
  `43150eec0758`, client, réglages et `arret` inchangés.
- **Base** : la base P2 de la prod sur les deux bras, fichier a54f69f9a042, canonique 2384ae0c4182, copiée en lecture
  seule depuis le worktree de Claudette 1 dans `~/projets/.orientia-bases-ref/p2_v2s/`, avec son manifeste.
  `ORIENTIA_V2_VERSION=v2s` sur les deux bras.
- **Ordre** : la 1re conversation est V-SAN-02 (« c'est quoi le taux d'accès du PASS à Lille ? »), choisie sur son
  sujet : `garde_pose.py` exige un appel réel sur la 1re conversation de (b), et une 1re conversation sans chiffre
  adossé ferait un faux arrêt (l'appel serait sauté à juste titre, cas vu à l'éclaireur 1). Les 20 autres suivent dans
  l'ordre de la section 3. Mêmes 21 conversations, 27 tours.
- **Lanceur** : le contrôle d'artefacts commun (règle de Matteo 13779, `artefacts.manques_lanceur`) tourne avec
  `--exige-raisonnement`. Le lanceur est appelé conversation par conversation : ce contrôle s'applique donc à chaque
  conversation. Rejoué sur les deux bras de l'éclaireur 1 : 0 manque. Il arrête aussi le banc sur un tour en erreur.

**Mesures avant le premier appel** (0 USD) :
- **Empreintes, témoins de démarrage verts** (`temoins_demarrage.jsonl`, code de retour 0 pour chacun) :

  | bras | version | `src_v2_sha` | base (fichier / canonique) | corpus | prompt |
  |---|---|---|---|---|---|
  | A | v2s | 6bc4f7b1fc4a (celle de la prod, `docs/prod/empreintes_attendues.json`) | a54f69f9a042 / 2384ae0c4182 | a553acf4db99 | 6cc3df7891b4 |
  | (b) | v2sb | 94d1a6f421f9 | a54f69f9a042 / 2384ae0c4182 | a553acf4db99 | 6cc3df7891b4 |

  Pour les deux : cerveau Scaleway sans anomalie, date figée 2026-10-13, aucun levier, capture du raisonnement armée
  par le transport de la racine. (b) : instrument 43150eec0758, glm-5.3, `reasoning_effort` low vérifié dans le corps
  (`temoin_corps`).
- **Rejeu hors ligne** des tours de (b) de l'éclaireur 1 sur le code mergé (`docs/chiffres/mesures/rejeu_voie_b/`) :
  sorties identiques à l'octet à celles du commit 33423edd. Aucun mot changé, témoin du mot ajouté vu partout.
- **Lanceur** : 3 tests de coexistence du contrôle d'artefacts et de l'exigence de raisonnement
  (`tests/eval_multiversion/test_lanceur.py`). Chacun rougit quand on éteint le contrôle qu'il garde (levier
  `monkeypatch` dans un plugin pytest du scratchpad, rien dans le code).
- **Lecture** (`lire_eclaireur.py --temoins`) : 13 témoins verts. C1a rend sur l'éclaireur 1 les chiffres écrits en
  section 2 (13 tours rédigés dans les deux bras, 1 échéance après la rédaction de chaque côté) et les totaux 3 contre 4.
  C1a, C1b (deux formes), C1c, C4 (mot ajouté, mot retiré) et C5 (B297 sous deux formes, B298) tombent sur un cas
  fabriqué. C5 laisse passer « plus d'1 sur 2 ».
- **Gardes** : `garde_402.py` et `garde_pose.py` passent sur l'éclaireur 1 et rougissent sur un cas fabriqué.
- **Rouge connu, hors de ce banc** : `test_empreintes_de_la_v2r_egales_a_attendu` (`tests/eval_multiversion/
  test_v2i_recette.py`). Il rougit aussi sur une archive de `origin/main` dès que la base L3 est présente (src_v2_sha
  6bc4f7b1fc4a au lieu de bcfb243c8b67). Ce test exige que le code de main serve encore la v2r : il est périmé depuis
  P2, il ne vient pas du merge. BACKLOG B300.

**Lecture de C1a, précisée** : « la 1re rédaction a fini » se lit `trace.brouillons` non vide. Le brouillon n'est
ajouté qu'à la fin de la 1re rédaction (`src/v2/pipeline.py`, `_cerveau`), et le secours d'une échéance n'en ajoute pas.
**C1b** compte deux formes : l'échéance tombée l'appel lancé sans issue tracée, et l'appel replié sur un dépassement de
temps (son délai est borné par l'échéance, `_poser_jetons`).

**Trois réponses choisies sur leur sujet, avant toute lecture** : V-SAN-02.0 (taux d'accès du PASS à Lille),
V-INF-08.0 (master de cryptologie de Bordeaux avec 12 de moyenne), V-MAT-09.0 (master d'actuariat de Lyon 1 et salaire
de sortie). Une par domaine, chacune appelle des chiffres.

**Budget** : inchangé. Plafond 11 USD facturés, réserve 0,50 USD par conversation, registre `budget.json` de ce dossier.
