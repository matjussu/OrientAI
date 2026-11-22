# Mise en prod du lot A après prépa : témoins (22/11/2026)

Procédure : `docs/catalogue/apres-prepa/PROCEDURE-prod-lot-a.md`. Phrase de Matteo tapée dans le terminal de Claudette 1
vers 14h29.

## Gestes

- Section 1 relevée à 14h25-14h26, puis relue à 14h30 et à 14h36 : tout conforme (tête 0677691159dab772c5bb4efc1dd61f11a1eb6e78,
  rien sous `src` ni `tests` depuis 701aa07e, `src_v2_sha` 48e853905c25 sur `git archive`, PR MERGEABLE, dépôt PRIVATE,
  ancre 0688b624 SUCCESS, aucun tour en cours, C: 12 880 Mo).
- 14h36 (fenêtre :15-:35 attendue) : `gh pr ready 347`, puis fusion à la tête vérifiée : **c5ddba511b846b5e43d38176fea77d75af5a36ed**
  (13:36:28 UTC).
- Déploiement de la fusion 4e9451d1 : SKIPPED (attendu). `railway up` depuis `git archive` de la fusion (témoin avant
  envoi : 48e853905c25, `prepas_scei_2026.json` présent, `prepas_scei_2025.json` absent) : **bc1b1774-b5de-4649-a223-eef3ef5845f4**
  SUCCESS, 13:37:18 UTC.
- L'ancre 0688b624 est passée **REMOVED** dès ce SUCCESS : le « Redeploy » de la section 7.1 n'est plus la voie de retour ;
  voie restante : revert de la fusion puis `railway up` (nouveau geste de prod, hors de la phrase).

## Témoins

| Témoin | Résultat |
|---|---|
| 6.1 `/health` | v2w, 48e853905c25, b76f2e49189e, 6c6761484548 / 32ea3ed05ef4, 1c66a8112920, ok ; scaleway, secours mistral, anomalie et sabotage null ; mémoire on ; mistral_cle actif |
| 6.2 canary local (empreintes de `main`) | VERT |
| 6.3 pcsi_fiche | VERT, 0,15711 USD |
| 6.3 ecg | VERT, 0,07478 USD |
| 6.3 bl_hors_lot | **ROUGE** : chaîne interdite « 4 880 », 0,11422 USD ; arrêt au premier rouge |
| 6.4 lignes de journal | VERT pour les trois : v2w, secours aucun, 1er appel 9 317 / 9 298 / 9 296 (ENTREE_MAX 9 501) |
| 6.5 `/health` après | conforme |

Total : 0,346110 USD sur 0,40.

## Lecture du rouge B/L

Réponse : « concours BCE : 4 880 places dans 18 écoles à la session 2026 […] c'est le total du concours, pas un nombre
réservé à la voie littéraire », puis 8 écoles avec leurs places. Texte entier dans `tours.json`.

Première lecture, le 22/11 vers 14h40 (corrigée par l'enquête ci-dessous) : chiffres exacts, dans la fiche
`[concours:bce]` de la base, rendus aussi par le moteur d'avant ; dans ce tour, « aucun outil ne les a rendus ». **Cette
dernière phrase était fausse** : elle reposait sur l'étiquette d'étape « aucune page officielle » et sur le compte
`trouve` 0, qui ne comptent que les sections du corpus (voir 1).

Décision de Matteo (Telegram 15919, 14h45, relayée par Jarvis) : la prod du lot A est gardée, pas de retour arrière.

## Enquête (22/11, hors ligne, outils seuls, aucun tour payant)

Base servie 6c6761484548 en lecture seule ; codes : `git archive` de c5ddba51 (servi) et de f343ce3e (`main` d'avant, qui
servait d496e341b0b5). Scripts dans le scratchpad de la session (`rejeu_tour_bl.py`, `valeurs_bl.py`, `taille_bl.py`).
Les quatre appels du tour sont rejoués avec leurs arguments exacts, lus dans `tours.json` (`done.fil.appels`) :
`suites {mention: B/L}`, `mettre_a_jour_profil {bac+1, etudiant}`, `suites {concours: BCE, mention: B/L}`,
`chercher_connaissance {question: « Combien de places offrent les écoles de commerce aux concours BCE pour les élèves de
prépa littéraire B/L ? », theme: T5}`.

### 1. D'où viennent « 4 880 » et les 8 écoles : établi, une sortie d'outil (piste 1)

- `chercher_connaissance` passe par `ecoles.apres_outil` (`src/v2/outils.py:1212`), qui joint la fiche
  `[fiche concours:bce]` dès que la question écrite par le modèle nomme « BCE » (`ecoles.concours_nommes`), quelles que
  soient les sections trouvées. Témoin : la même question sans le mot « BCE » ne joint pas la fiche.
- La fiche dit : « Écoles et programmes du document qui recrutent par lui : 18, pour 4 880 places offertes à la session
  2026 : SKEMA […] 565 ; GEM […] 545 ; Audencia […] 525 ; emlyon […] 525 ; EDHEC […] 490 ; ESSEC […] 445 ; ESCP […] 430 ;
  HEC Paris […] 415 ; et 10 autres. » La réponse de Claire en reprend les 8 écoles dans le même ordre, et « … et 10 autres
  écoles ».
- En prod, la recherche était en mode mixte (un appel `mistral-embed` dans le tour) et n'a trouvé **aucune section**
  (`trouve` = nombre de sections, `pipeline.trouve`). La sortie servie au modèle était donc le rendu « rien trouvé » plus la
  fiche. Contrôle de taille : l'entrée du 4e appel au cerveau dépasse celle du 3e de 511 jetons, dont environ 46 pour
  l'appel d'outil émis au 3e ; il reste environ 465 jetons, soit environ 1 500 caractères au ratio de 3,24 (Scaleway,
  26/10). « Rien trouvé » plus la fiche font environ 1 650 caractères (626 + 932, mesurés hors ligne avec une autre
  question). La sortie lexicale à 4 sections en ferait 4 712. Les tailles concordent avec « 0 section + fiche ».
- La source citée par Claire (« esr-cpge-46496 ») vient de `suites` (citation `[[p-f8aed16b]]`, 60 et 120 crédits), pas
  de `chercher_connaissance`.

Piste 2 écartée : ni la consigne servie (`prompt_conseiller_v11.txt`, b76f2e49189e) ni le code de `src/` (qui porte les
descriptions d'outils du catalogue) ne contiennent « 4 880 », « 4880 » ni ces places. Piste 3 (le modèle seul) : écartée
par la reprise mot pour mot de la fiche.

Non établi : le texte exact rendu en prod. La trace complète des outils (`trace["outils"][].texte`) n'est pas exportée
dans le flux reçu par le lanceur. La conclusion repose sur le code (jonction déterministe), sur les arguments relevés et
sur le contrôle de taille, pas sur une lecture de la sortie servie.

### 2. Pourquoi le vérificateur dit « non adossés »

La fiche jointe rend des `ids` (`concours:bce`) mais aucune `valeurs` (0 mesuré). Le vérificateur ne voit donc aucun
porteur pour 4 880 ni pour les places, et lève `chiffres_non_adosses` sur des chiffres pourtant servis par l'outil. En mode
`actif`, il les ferait retirer à tort. L'étiquette d'étape « aucune page officielle ne couvre la question » et le compte
`trouve` 0 ignorent eux aussi la fiche jointe.

### 3. Avant et après le lot, pour cette question (outils seuls)

| Appel | f343ce3e (avant) | c5ddba51 (servi) |
|---|---|---|
| `suites {mention: B/L}` | erreur : « mention de licence 'B/L' sans suite connue », liste de ~90 mentions de licence (2 408 car.) | « je n'ai pas encore le détail de la suite de cette voie » + cursus et poursuite à l'université, citée (916 car.) |
| `mettre_a_jour_profil` | identique | identique |
| `suites {concours: BCE, mention: B/L}` | erreur `filtre_invalide` : « « concours » ne s'emploie que pour une prépa » | même sortie que sans `concours` (916 car.) |
| `chercher_connaissance` (question du tour) | fiche `[concours:bce]` jointe, 4 880 et les 8 écoles | **identique, octet pour octet** |

Ce que le lot change pour une B/L : seulement `suites`. Le moteur d'avant ne reconnaissait pas « B/L » comme une prépa ; le
lot la reconnaît, sans détail. La sortie qui porte les chiffres n'a pas bougé. Non établi : si le moteur d'avant, après ses
deux erreurs, aurait lui aussi appelé `chercher_connaissance` avec « BCE ». La suite des appels dépend du modèle, et seul un
A/B de tours payant le dirait.

### 4. Hors périmètre, signalé

Chaque tour du témoin (les 3) a fait `POST https://clairiere.eu/api/v1/moteur/avis` → **404** (« avis … : refus 404 »,
`logs.jsonl`). Pas étudié ; peut-être antérieur au lot.

Suites : B654 (fiche jointe sans `valeurs`, étiquette d'étape, pertinence pour une B/L) et B655 (règle de discriminance des
témoins), `docs/couverture/BACKLOG.md`. Aucun correctif de code avant le retour de Jarvis.
