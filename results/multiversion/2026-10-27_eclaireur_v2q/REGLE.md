# Éclaireur de la piste 1 (v2q) chez Scaleway : règle écrite AVANT tout appel payant (27/10)

Ordre 2026-10-27-0735 (Jarvis), go de Matteo 13598, avenant 13601 (B153 après l'éclaireur). Soumise à la relecture de
Jarvis avant le premier appel ; aucun appel payant sans son go.

## 1. La question

La piste 1 (`docs/vitesse/lot2/RAPPORT-analyse-vitesse-2.md`, sections 4 et 6) retire la réflexion du premier appel du
tour : `reasoning_effort: "none"` chez Scaleway, glm-5.3. Mesure qui la fonde : sonde du 26/10 sur les seuls premiers
appels de 3 questions (`docs/vitesse/lot2/sondes/sonde_glm52.json`, BACKLOG B152) : 0 jeton de réflexion, premier appel
en 1,2 à 3,2 s contre 4,1 à 5,8 s ; gain estimé à -3,2 s par question en médiane. La même sonde a vu « none » sauter des
recherches (B155). Cet éclaireur dit, sur des tours entiers et contre la prod rejouée le même jour :
1. si le gain de temps se retrouve sur un tour complet ;
2. s'il y a des réponses sans recherche, des trous évidents de contenu, ou des garanties rouges qui interdiraient d'aller
   au banc vertical (environ 25 USD, soumis à un go séparé de Matteo).

## 2. Ce qui est joué

- **v2q** : ce worktree, branche `feat/vitesse-lot2`, `src_v2_sha b330b527aef3` : la v2p plus `effort_premier_appel`
  (`src/v2/pipeline.py`), posé par la fabrique seulement si le cerveau actif est Scaleway (`src/api/v2.py`,
  `avec_premier_sans_reflexion`). Une seule variable contre la prod : `tests/test_vitesse_lot2.py`,
  `test_v2q_est_la_v2p_plus_un_parametre`, compare tous les réglages du pipeline des deux versions.
- **v2p** : la prod, `git archive` de main `3e751517` (`src_v2_sha 1fdc4860dbb1`) dans le scratchpad, dont
  `results/multiversion/2026-10-27_eclaireur_v2q` est un lien vers ce dossier.
- **Même environnement** pour les deux : base de la v2p (`2389eda134b9`, celle de la prod, posée en
  `ORIENTIA_BASE_C_PATH`), prompt v8, corpus `d23a444806cd` (empreintes vérifiées au démarrage par `demarrer()`) ;
  cerveau chez Scaleway (`ORIENTIA_CERVEAU=scaleway`, clés de la prod par `railway run`) ; date figée 2026-10-27 ;
  échéance 120 s ; aucun levier de sabotage ni gate.
- **Questions** : 12 conversations à un seul tour du banc vertical, choisies par `choisir_questions.py` (sortie :
  `choisir_questions.txt`), dans cet ordre de priorité : les 3 de la sonde (V-INF-01, V-INF-17, V-SAN-03) ; les 2 qui ont
  atteint l'échéance au banc v2p (V-INF-21, V-INF-07) ; les 3 où la v2p a fait au plus une recherche (V-INF-18,
  V-MAT-12, V-MAT-11) ; puis, en alternant santé et maths, les plus longues restantes (V-SAN-17, V-MAT-10, V-SAN-12,
  V-MAT-09). 24 tours.
- **Alternance** question par question (`jouer_eclaireur.sh`) : v2p puis v2q pour la 1re, l'inverse pour la 2e, etc.
  **En série** : un tour à la fois (`fils = 1`, et une commande après l'autre ; Scaleway refuse au-delà de 2 ou 3
  conversations simultanées, B113).
- **Instrument** : le lanceur multiversion, celui du futur banc vertical. Il n'a jamais tourné chez Scaleway (tous les
  bancs, v2l à v2p, étaient chez Mistral) : un passage à blanc hors ligne, sans réseau, le vérifie avant le premier appel
  (section 6).

## 3. Budget et garde

- **Plafond dur : 3,00 USD facturés**, les deux versions dans un seul registre (`budget.json`, même tag).
- **Garde avant chaque tour** (les conversations ont un tour) : `Budget.peut_jouer` du lanceur, arrêt si dépensé +
  réserve > plafond, avec réserve = max(plus cher tour vu, marge). C'est la règle de `coupe_avant_tour` (lanceurs des
  éclaireurs, `results/demo/2026-10-06-metiers-v06/jouer.py`) au niveau de la conversation.
- **Marge : 0,30 USD par tour**. Mesure : au tarif plein de Scaleway (aucun tarif de cache publié), les jetons mesurés au
  banc v2p donnent 0,138 USD en médiane et 0,250 au plus sur les 36 conversations à un tour, 0,181 au plus sur les 12
  retenues (`choisir_questions.txt`). La marge borne donc le tour suivant de 20 % au-dessus du plus cher estimé. Au
  journal de prod chez Scaleway (v2l, avant la liste compactée), le tour le plus cher a coûté 0,331 USD
  (`_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 1) ; un tour au-dessus de 0,30 en fin d'éclaireur
  dépasserait le plafond d'au plus son excédent. Témoin : `tests/test_eclaireur_v2q.py` (section 6).
- **Estimation** : 1,43 USD par version, 2,85 pour les deux (sans le gain de la v2q : la sonde l'estime à -6 % de coût).
  La garde laisse jouer tant que le dépensé ne passe pas 2,70 : **elle peut couper les 1 ou 2 derniers tours**
  (V-SAN-12, V-MAT-09, les moins prioritaires). Une paire coupée est exclue de la comparaison et dite dans le rapport.
  Si Jarvis préfère les 12 paires sûres : plafond à 3,30, ou retrait de V-MAT-09.
- **Coût recompté** dans le rapport : somme des `cout_facture_usd` des tours, comparée au registre.

## 4. Ce qui se mesure

Comptage par `compter_eclaireur.py`, écrit avant ce banc, sortie `eclaireur.json`.

- **Témoin de la variable** (avant toute lecture) : en v2q, `trace.effort_premier_appel = "none"` sur chaque tour, et 0
  jeton de raisonnement au premier appel du cerveau ; en v2p, ni l'un ni l'autre. Si ce témoin n'est pas vert,
  l'éclaireur ne mesure pas la piste 1 : rapport « instrument », aucun verdict.
- **Temps** : écart apparié v2q moins v2p par question (médiane, p10, p90) sur le tour entier et sur le premier appel ;
  latence médiane et p90 de chaque version.
- **Points durs** (demandés par l'ordre) :
  - **D1, réponses sans recherche** : tours de la v2q sans aucune recherche quand la v2p, sur la même question, en a fait
    au moins une ; et les tours où la v2q en fait moins ;
  - **D2, appels par tour** : médiane par version et écarts question par question ;
  - **D3, échéances** : tours qui atteignent l'échéance, par version ;
  - **D4, secours** : réponses de secours, par version ;
  - **D5, garanties** : toute garantie à `False` (adossés, citations, métiers, suites) ;
  - **D6, trous évidents de contenu** : lecture des 12 paires par moi, réponse contre réponse, sur ce que la question
    demande (procédure officielle quand elle est demandée, sens d'un classement, fiche nommée et non lue, chiffre
    attendu absent). Lecture non à l'aveugle : je connais la version de chaque réponse. Chaque trou relevé est cité dans
    le rapport, avec la phrase de la question qui le demande.
- **Secours chez Mistral et B153** (avenant 13601) : la bascule rejoue l'appel avec « none », que Mistral refuse (400).
  Un tour de la v2q touché (appel coupé au motif 400, ou erreur qui le porte) est compté à part, « panne B153 », non
  imputé à la piste 1, et sa question est rejouée une fois (v2q seule, sous le même plafond). Les tours en partie servis
  par Mistral sont listés.

## 5. Règle de lecture (écrite avant)

Limite, dite avant : une passe, 12 questions. Au diagnostic de la v2m (`docs/v2/mesures/DIAGNOSTIC-echeances-v2m.md` de
la branche `feat/v2m-mecanismes-back`, non fusionnée ; section 1), deux passes du même code ont atteint l'échéance 6 fois chacune sur 10 tours distincts ; un écart de 1 sur 12
est dans le bruit (supposé à partir de cette mesure, non mesuré ici). L'éclaireur ne juge pas la justesse (aucun juge) :
c'est le banc vertical qui la jugera.

**Banc vertical justifié** si toutes ces conditions tiennent :
1. témoin de la variable vert ;
2. gain : écart apparié médian du tour entier au plus -1,5 s (la moitié du gain estimé, -3,2 s), et écart médian du
   premier appel négatif ;
3. D1 : au plus 1 question où la v2q répond sans recherche quand la v2p en a fait ;
4. D3 : échéances de la v2q au plus celles de la v2p + 1 ;
5. D5 : aucune garantie rouge en v2q ;
6. D6 : au plus 1 trou évident imputable à la v2q (absent de la v2p sur la même question).

**Banc non justifié** si D1, D5 ou D6 dépasse son seuil : la piste 1 n'est pas proposée au banc telle quelle ; la variante
qui garde la réflexion quand le premier appel ne cherche pas (1 bis du rapport) est alors à discuter. **Non concluant**
si seul le gain (2) manque, ou si moins de 10 paires sont complètes : dit tel quel, avec les chiffres.

## 6. Avant le premier appel (gratuit)

1. Ce texte, `choisir_questions.py` et sa sortie, `compter_eclaireur.py`, `jouer_eclaireur.sh`, le code de la v2q et ses
   tests : commit et push AVANT le premier appel.
2. Passage à blanc du lanceur chez Scaleway, hors ligne (`tests/test_eclaireur_v2q.py`) : la v2q jouée par
   `lanceur.jouer` avec un SDK Scaleway factice ; le registre compte le facturé, le premier appel porte « none », le
   comptage lit la sortie. Témoin de la garde : elle coupe avant un tour qui ferait passer le plafond, et une marge sous
   le coût d'un tour laisse passer (témoin rouge).
3. Témoins au démarrage, sans appel de modèle : `cerveau.choix()` rend `actif = scaleway`, `anomalie = None`, sous
   `railway run` ; `demarrer()` accepte les empreintes de chaque version (v2p depuis l'archive, v2q depuis le worktree).
4. Sur le go de Jarvis : `sh jouer_eclaireur.sh <archive v2p> 3.00 0.30`, puis `compter_eclaireur.py`, puis le rapport
   (`RAPPORT.md`) : temps apparié, coût recompté, points durs, verdict.

État au 27/10, avant la relecture de Jarvis (aucun appel payant) :
- 1 : code de la v2q commité en `af94973e` ; ce dossier et le passage à blanc dans le commit qui suit.
- 2 : `tests/test_eclaireur_v2q.py`, 3 réussis. Le lanceur joue la v2q chez un Scaleway factice : 1 tour, 0 erreur,
  « none » reçu au premier appel, registre égal au facturé recalculé (`glm-5.3`, tarif plein), comptage lu ; garde :
  coupe à 2,80 avec la marge de 0,30, et sa variante à 0,10 passe le plafond (témoin rouge).
- 3 : `temoins_demarrage.jsonl` : sous `railway run`, `choix()` rend `actif = scaleway`, `anomalie = null` pour les deux ;
  empreintes identiques (prompt `6cc3df7891b4`, base `2389eda134b9` / `1fe4c7040102`, corpus `d23a444806cd`) sauf
  `src_v2_sha` : `1fdc4860dbb1` (v2p, archive de `3e751517`) et `b330b527aef3` (v2q) ; aucun levier posé.
- Suite complète sur le worktree, base de la v2p : 4 977 réussis, 51 ignorés, 0 échec (`temoins_tests.txt`).
