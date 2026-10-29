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
