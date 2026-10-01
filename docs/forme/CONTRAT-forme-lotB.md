# Forme des réponses, lot B : contrat (ordre 2026-10-01-1750, v1.0 du 01/10/2026)

- v0.2 : réserve de déploiement de Jarvis ajoutée en section 7.
- **v1.0 : validé par Matteo (Telegram 11080, 01/10, relayé par Jarvis)**, avec les 5 recommandations (section 0).
- v1.1 (01/10, soir, **avant tout run**) : 3 amendements d'exécution, section 11. Aucun ne touche un seuil ni la
  règle de décision.

Claudette. Phase A : ce document et rien d'autre. 0 appel API, 0 ligne de code, prod en lecture seule. Base :
`docs/forme/FAISABILITE-forme.md` (PR #213, 5b770d8), désignée ci-dessous « la faisabilité ».

Décisions déjà prises par Matteo (11074, relayées par Jarvis le 01/10) :
- voie B : le modèle désigne les formations qu'il présente, et le code affiche le nom officiel avec son nom distinctif
  (`formation.specialite`), les chiffres avec leurs sources, et le lien vers la fiche ;
- périmètre informatique, santé et maths, présenté comme une preuve de concept ;
- corriger par des mécanismes, jamais par des micro-correctifs ajoutés au prompt cas par cas ;
- animation A : un reflet sur une seule ligne qui montre les vraies étapes. À l'arrivée de la réponse, la ligne se
  replie en « Vérifié sur N fiches officielles », dépliable ;
- pas de réponses suggérées en fin de message ;
- c'est le code qui choisit la forme de la réponse (section 2).

Méthode : contrat avant code, relu par Jarvis ; Matteo choisit ; règle de décision et budget écrits avant tout run ;
vérification indépendante par Jarvis ; merge et prod sur go de Matteo, relayé par Jarvis.

## 0. En bref, et ce que Matteo choisit

- **Désignation par marqueur dans le texte, `[[psup:2495]]`, pas par un outil.** Mesuré sur les 85 tours v2e5 hors
  court-circuit : 24 tours épuisent les 6 outils, et leur dernier appel part sans outil permis. Un outil
  `montrer_formations` ne pourrait donc pas y être appelé. Le marqueur reprend le mécanisme des citations `[[id]]` de
  l'étape 6, déjà en prod. Jarvis a donné son accord le 01/10 (section 1).
- **Le code choisit la forme à partir des formations désignées valides**, avec 8 cas (section 2).
- **Contrat SSE v1.1** (section 3) :
  - nouvelles trames `etape_fin` et `formations`, et un champ `done.verification` ;
  - `sources` dédoublonnée et nommée ;
  - ajouts seulement : le front de prod actuel continue de fonctionner sans modification (vecteur V15) ;
  - 4 nouveaux vecteurs, V12 à V15 : V6 à V11 existent déjà, l'ordre les appelait V6-V8 ;
  - 11 garanties, chacune avec son levier ou, si elle tient par construction, sa preuve.
- **Phrases d'étape corrigées dans le même lot que le marqueur**, pour n'avoir qu'un seul re-banc : les deux touchent
  `src/v2`, donc `src_v2_sha` (section 4).
- **Prompt v4** : la ligne 58 est remplacée par la consigne du marqueur. C'est le seul changement (section 6).
- **Re-banc R1 recommandé** (section 8) :
  - palier 0, gate F et G5, environ 5,6 USD supposés, plafond 6,30 USD, un go par palier ;
  - juge à l'aveugle sur le gate F, avant et après, sur go séparé (il consomme le quota de l'abonnement) ;
  - critère 1 non mesuré en R1. La section 8.5 dit ce que ça laisse sans contrôle.

| # | Choix | Options | Recommandation |
|---|---|---|---|
| L1 | Re-banc | R1 ; R2 = R1 + vertical v2e5 et v2f le même jour (+11,20 USD) ; R3 = R1 + vertical v2f seul, comparé à v2e6 (+5,60 USD) | **R1** (8.2) |
| L2 | Juge du gate F, avant et après | oui (64 tâches, `claude -p`, quota de l'abonnement, 0 USD d'API) ; non | **oui** (8.4) |
| L3 | Texte du prompt v4 | P-a : la ligne 58 est remplacée par la consigne du marqueur ; P-b : la ligne 58 est gardée et la consigne ajoutée | **P-a** (6) |
| L4 | Une seule formation désignée | toujours une fiche ; fiche seulement si la question la vise (`trouver_formation` ou `lire_fiche` à 1 id dans le tour), liste d'une ligne sinon | **toujours une fiche** (2) |
| L5 | Tableau markdown écrit par le modèle | remplacé par le bloc, à sa place ; replié sous « tableau rédigé par OrientAI » | **remplacé** (2.3) |

Le reste est fixé par les décisions de Matteo ci-dessus, ou relève de l'exécution.

**Choix de Matteo (11080)** :
- L1 = R1 ;
- L2 = oui, sur un go séparé au moment du palier J ;
- L3 = P-a, ligne de remplacement mot pour mot (texte lu dans le message 11077 de Jarvis) ;
- L4 = toujours une fiche ;
- L5 = le bloc remplace le tableau, à sa place.

Avec P-a, back et front se déploient le même jour (section 7). Aucun palier ne part sans le go de Matteo, palier par
palier.

## 1. Mécanisme de désignation : le marqueur

### 1.1 Le choix et ses mesures

Les mesures portent sur les 85 tours v2e5 hors court-circuit : `results/multiversion/2026-09-27_v2e5/`, fichiers
`v2e5__g5`, `gatef`, `lot0` et `vertical`. Toutes les mesures de ce contrat se rejouent avec `python docs/forme/mesures/designation.py`, qui écrit `designation.json` (même PR) et s'arrête si son témoin positif est muet.

| | Outil `montrer_formations(ids)` | Marqueur `[[id]]` dans le texte |
|---|---|---|
| tours où le dernier appel n'a pas d'outil permis (6 outils utilisés, `fin_annoncee`) | **24 sur 85 : désignation impossible**, à moins d'exempter l'outil du plafond et de le permettre dans l'appel final, ce qui change la boucle | sans effet : le marqueur s'écrit dans le texte final |
| latence | +1 appel au modèle par tour. Les 168 appels qui ont rendu des outils durent 5,2 s en médiane et 18,9 s au p90 (supposé transposable) | jetons de sortie en plus : environ 4,7 formations par tour en (c) × environ 8 jetons par marqueur, soit environ 38 jetons pour 5 501 jetons de sortie par tour en moyenne, environ +0,7 % (supposé : le nombre de jetons d'un marqueur n'a pas été mesuré sur le tokenizer de GLM) |
| réécriture du vérificateur (7 tours sur 85) et retrait de phrases | désignation au 1er brouillon, qui peut nommer une formation retirée ensuite : il faudrait la réconcilier | la désignation se lit sur le texte **final**. Une phrase retirée emporte son marqueur |
| précédent dans le dépôt | aucun | citations `[[id]]` de l'étape 6 (C1, rendu `vf.rendre_citations`), en prod depuis le 28/09, `garantie_citations` 100 % aux bancs de l'étape 5 (RAPPORT v2e5, GF5) |
| plafond de 6 outils | l'outil consomme une recherche, à moins d'une exemption | sans effet |

### 1.2 Forme du marqueur

- Syntaxe : `[[<id>]]`, où `<id>` est un identifiant de formation de la base C, écrit tel que les outils le rendent.
  Les outils l'affichent au modèle sous la forme `[psup:2495]` (trace du gate F, `chercher_formations`).
  Expression : `\[\[((?:psup|psup_app|mm):[A-Za-z0-9_.-]+)\]\]`. Les préfixes ont été mesurés dans la base :
  `psup` 2 939, `psup_app` 526, `mm` 480.
- Pas de collision avec les citations de procédure. L'expression `CITATION` du vérificateur
  (`[A-Za-z0-9][A-Za-z0-9_.-]*`) exclut le deux-points, donc `[[psup:2495]]` n'est ni une citation pour C1, ni un
  groupe pour `rendre_citations`. Testé sur un exemple le 01/10, et prouvé sur les 3 945 identifiants en phase B
  (garantie G7).
- Le vérificateur ne lit aucun nombre dans un marqueur. Sonde du 01/10 sur les **3 945 identifiants** de la base :
  chaque identifiant a été placé dans une phrase simple, puis dans une phrase qui cite une section. Résultat : 0 nombre
  lu par `chiffres`, 0 relevé par C2 (`nombres_hors_section`), 0 citation invalide (C1). Témoin positif dans le même
  run : « `[[psup:2495]]` a 52 places » rend bien `52 places`, et « il faut 3 ans » sous `[[s1]]` est bien relevé par
  C2. Conséquence : le vérificateur lit le texte avec ses marqueurs, sans étape de retrait préalable. C'est une
  garantie **structurelle** : les extracteurs exigent une unité ou un mot d'unité. Elle est prouvée par le test
  exhaustif, pas par un levier (G7).

### 1.3 Où vit la désignation, et comment le marqueur est retiré

Dans `src/v2/pipeline.py`, dans `_fin`, au même endroit et dans le même ordre que les citations de l'étape 6 :
1. sur le texte final, après réécriture, retrait de phrases ou secours : `designations(texte)` rend la liste ordonnée
   des identifiants, dans l'ordre de première apparition et sans doublon ;
2. validation : un identifiant est **valide** s'il a été rendu par un outil dans la conversation
   (`etat.ids_rendus`, tous tours confondus). Une question de suivi (« et la deuxième ? ») peut présenter une
   formation d'un tour précédent : elle reste valide ;
3. retrait : chaque groupe de marqueurs `[[id]]` est remplacé, avec l'espace qui le précède, par rien. Même
   expression de groupe que `rendre_citations`, qui ne touche pas au reste du texte (leçon du palier 0 de l'étape 6) ;
4. trace :
   - `trace["reponse_designee"]` : le texte avec ses marqueurs, comme `reponse_citee` ;
   - `trace["designees"]` : les identifiants valides ;
   - `trace["designations_invalides"]` : `[{id, motif: "inconnu"|"non_rendu"}]` ;
5. l'historique de la conversation (`etat.historique`) reçoit le texte **sans** marqueurs, comme aujourd'hui pour les
   citations. Le front renvoie ce même texte dans `history` (C4).

Cas limites :

| Cas | Ce qui se passe | Compté où |
|---|---|---|
| identifiant inconnu de la base, ou jamais rendu par un outil de la conversation | ignoré : retiré du texte, jamais affiché, aucune réécriture (elle coûterait un appel) | `designations_invalides` ; mesure D3 (8.3) |
| texte qui cite des formations sans aucun marqueur | texte seul : aucun bloc. Le code ne déduit rien, c'est la voie B | mesure D2 (8.3), qui rapporte les désignations au critère (c) de la faisabilité |
| marqueur dans une phrase retirée par le vérificateur | la formation n'est pas désignée | G8 |
| secours « brouillon » | le brouillon nettoyé garde ses marqueurs : désignation normale | |
| secours « fiches » (aucun texte du modèle) | **le code désigne les fiches lues** dans le tour, dans l'ordre du secours (au plus 8, `SECOURS_MAX_FORMATIONS`) | `trace["designees_par"] = "secours"` |
| secours « vide », court-circuit | aucune désignation : texte seul | |
| marqueur mal formé (`[[BUT info]]`, `[psup:2495]`) | pas un marqueur de formation. `[[BUT info]]` tombe sous C1 comme aujourd'hui (citation inconnue, réécriture). `[psup:2495]` reste dans le texte : fuite visible, comptée par D1b | D1b (8.3) |

## 2. Règle de rendu

### 2.1 Entrée et calcul

Entrée : `D`, les formations désignées valides du tour, dans l'ordre. Le code les répartit par plateforme :
- **Parcoursup** : `psup` et `psup_app`, avec la mention « en apprentissage » pour `psup_app` ;
- **MonMaster** : `mm`.

### 2.2 Les cas

| # | Situation | Rendu |
|---|---|---|
| R0 | court-circuit, secours vide, ou `D` vide | **texte seul**, sans trame `formations` |
| R1 | une plateforme, 1 formation | **fiche** : nom officiel, nom distinctif, établissement et commune, tous ses chiffres avec leur source, lien (choix L4) |
| R2 | une plateforme, 2 à 5 formations | **liste compacte** : une ligne par formation, 2 à 3 chiffres par ligne |
| R3 | une plateforme, 6 formations ou plus | **tableau triable** : une ligne par formation, une colonne par notion, tri numérique croissant ou décroissant, valeurs manquantes toujours en bas |
| R4 | 20 formations ou plus dans un bloc | tableau **groupé par établissement**, 10 lignes visibles, puis « Voir les N autres formations ». Trier une colonne défait le groupement. Seuil de 20 repris de la page validée de la faisabilité (`page_rendu.gabarit.html:217`) |
| R5 | Parcoursup et MonMaster mêlés | **deux blocs**, « Parcoursup » puis « MonMaster », chacun rendu selon R2 à R4 sur son propre compte. Une formation seule dans un bloc donne une liste d'une ligne, pas une fiche |
| R6 | absence affirmée dans le texte final | « Vérifié » **ouvert d'office** (section 5.2). Critère : le lexique de prod `vf.absences(texte)` relève au moins une phrase. Faux positif connu : « aucun taux publié » (E23, faisabilité 4.3). Il coûte une ligne ouverte pour rien, ce qui est jugé acceptable : aucune heuristique nouvelle n'est ajoutée pour l'éviter |
| R7 | tableau markdown écrit par le modèle, dont au moins une ligne porte un marqueur | le tableau est **remplacé par le bloc, à sa place** (choix L5). Le texte d'origine reste dans le message stocké |

Placement du bloc :
- si un tableau a été remplacé (R7), à la place du premier ;
- sinon, après le texte et avant la ligne « Vérifié ».

Le texte du modèle n'est jamais réécrit, à deux exceptions près : le retrait des marqueurs (1.3) et le masquage R7.

### 2.3 Masquage du tableau markdown (R7)

- **C'est le back qui décide**, parce que lui seul sait quelles lignes portaient un marqueur. Il ne peut plus le voir
  une fois les marqueurs retirés. La faisabilité mesure 16 tableaux spontanés sur 85 réponses v2e5 : le prompt v3 n'a
  aucune consigne de tableau.
- La trame `formations` porte `tableaux_remplaces: [k, ...]`, les rangs, à partir de 0, des tableaux GFM du texte
  final dont une ligne au moins portait un marqueur valide.
- Le front masque ces tableaux-là et aucun autre. Un tableau de procédure, sans marqueur, reste affiché.
- Risque publié : le texte peut annoncer « voici le tableau » au-dessus du bloc. Le bloc est affiché à cet endroit, la
  phrase reste donc juste.

### 2.4 Chiffres affichés dans un bloc

Ce sont les **valeurs rendues par les outils dans la conversation** pour cette formation (`etat.valeurs`, filtrées
par `id`). Pas les nombres du texte : le bloc ne dépend pas de ce que le modèle a recopié.
- Une valeur par notion de l'essentiel, dans l'ordre fixe de `lire_fiche` : taux d'accès, places, répartition des
  admis par bac, candidats, insertion. Pour chaque notion, la session la plus récente, et à égalité le millésime le
  plus récent : c'est le correctif 83dc26a de la page de faisabilité.
- La fiche (R1) montre toutes les notions rendues. La liste en montre au plus 3, les premières dans l'ordre fixe. Le
  tableau ouvre une colonne par notion présente sur au moins une ligne.
- Chaque chiffre porte `{champ, libelle, session, valeur, unite, source: {id, libelle, url}}`. La source est lue dans
  la table `source` de la base. Pour une page publique, l'URL est le lien de la fiche, comme `page_rendu.py:122`.
- Une formation désignée sans aucune valeur rendue (vue seulement dans une liste tronquée, par exemple) est affichée
  avec son nom et son lien, sans chiffre. Jamais un chiffre inventé (G3).

### 2.5 Liens

Seulement ce que la base contient (faisabilité, section 3) :
- Parcoursup : `formation.lien_officiel`, présent pour 2 937 formations `psup` sur 2 939 et 516 `psup_app` sur 526 ;
- MonMaster : `https://monmaster.gouv.fr/formation/{uai}/{identifiant_source}/detail`, `uai` présent pour 480 masters
  sur 480, vérifié au navigateur le 01/10.

Sans lien, le nom est affiché sans être cliquable (G4).

## 3. Contrat d'interface SSE v1.1

La v1.1 remplace `docs/prod/CONTRAT-interface-v2.md` v1.0 **par ajout**. Aucun champ existant ne change de sens, et
aucune trame existante ne disparaît.

### 3.1 Ordre garanti

```
etape (etape | etape_fin)*  ->  sources  ->  formations?  ->  token  ->  done
etape (etape | etape_fin)*  ->  error
```

`formations` est émise une fois au plus, toujours entre `sources` et `token`, jamais sans `token` derrière. Elle
n'est pas émise en R0.

### 3.2 Trames

| Type | Champs | Nouveau ? |
|---|---|---|
| `etape` | `texte` (inchangé : le front de prod le lit), plus `n` (rang 1 à 6 dans le tour) et `outil` (nom) | champs ajoutés |
| `etape_fin` | `n`, `trouve: int \| null` (nombre de résultats quand l'outil en rend un), `erreur: string \| null` (code, ex. `filtre_invalide`), `texte` (phrase de résultat, section 4) | **nouvelle** |
| `sources` | inchangée dans sa forme, `{source, id, nom?, etablissement?, ville?, provenance?}`. **Dédoublonnée** : une entrée par formation, et `sources_ids: string[]` porte toutes ses sources. Chaque source porte un `nom` lisible (libellé de la table `source`, organisme du corpus pour une procédure) et un `titre` pour une procédure. Un identifiant brut n'est jamais montré seul | contenu corrigé |
| `formations` | `blocs: [{plateforme: "parcoursup"\|"monmaster", forme: "fiche"\|"liste"\|"tableau", groupe_par_etablissement: bool, formations: [{id, espace, nom, specialite, etablissement, commune, apprentissage, lien, chiffres: [{champ, libelle, session, valeur, unite, source: {id, libelle, url}}]}]}]`, `tableaux_remplaces: int[]` | **nouvelle** |
| `token` | inchangée : la réponse entière, **sans aucun marqueur** | |
| `done` | champs v1.0, plus `version: "v2f"` et `verification: {etapes: [{n, outil, texte, trouve, erreur}], chiffres_verifies: int, fiches: int, pages_procedure: int, ouvrir: bool}` | champ ajouté |

Définitions de `verification` :
- `chiffres_verifies` : nombre de chiffres adossés du texte final (`verification_finale.adosses`) ;
- `fiches` : formations distinctes qui portent ces chiffres, ou qui figurent dans un bloc ;
- `pages_procedure` : sources de procédure citées ;
- `ouvrir` : vrai en R6.

### 3.3 Rétrocompatibilité, mesurée sur le code du front

- `etape_fin` et `formations` sont des types inconnus du front de prod. Le client les **saute** :
  `orientia-stream-client.ts:313-321`, `safeParse` sur l'union discriminée, pas de `yield` en cas d'échec. C'est le
  vecteur V11.
- `done.verification` et les champs ajoutés à `etape` : le schéma `done` du front est un `z.object` sans `.strict()`
  (`src/lib/api/schemas.ts:138-141`), donc les clés inconnues sont retirées et la trame passe. **C'est à prouver par
  V15**. Le risque nommé : si un `.strict()` était ajouté un jour, un `done` enrichi serait sauté et le flux ne finirait
  jamais. V15 doit rougir dans ce cas (levier front `schema_done_strict`).
- `token` sans marqueur : le front de prod affiche exactement ce qu'il affiche aujourd'hui.

Conséquence pour la mise en prod : back et front se déploient et se replient **indépendamment** (section 7).

### 3.4 Vecteurs ajoutés à `docs/prod/vecteurs_sse_v2.json`

| Vecteur | Situation | Le back émet | Le front v2f affiche | Le front de prod affiche |
|---|---|---|---|---|
| V12 | liste : 3 formations Parcoursup désignées, une fiche lue | `etape`/`etape_fin` ×3, `sources` dédoublonnée, `formations` (1 bloc, liste), `token` sans marqueur, `done.verification` | reflet puis « Vérifié sur 3 fiches officielles » replié ; liste de 3 ; texte | texte seul, comme aujourd'hui |
| V13 | 7 Parcoursup et 2 MonMaster ; le modèle a écrit un tableau avec des marqueurs | `formations` (2 blocs, tableau et liste), `tableaux_remplaces: [0]` | deux blocs ; tableau du modèle masqué, bloc à sa place | texte avec le tableau du modèle |
| V14 | étape en erreur, puis absence affirmée | `etape_fin` avec `erreur: "filtre_invalide"` et le texte « recherche refusée, je la reformule », `done.verification.ouvrir: true`, pas de `formations` | « Vérifié » ouvert d'office, l'étape en erreur dite comme telle | texte seul |
| V15 | flux V12 joué contre le **client de prod inchangé** | idem V12 | sans objet | réponse affichée, message enregistré non vide, flux terminé par `done`. C'est la preuve de la bascule réversible |

Mise à jour d'hygiène, dans la même PR :
- V9 dit encore « le v1 continue de répondre », ce qui est périmé depuis le lot 3 (REPRISE, entrée du 01/10
  après-midi) ;
- le sha du fichier change, et la copie du front (`src/lib/api/__fixtures__/vecteurs_sse_v2.json`, garde sha dans
  `orientia-stream-client.v2.test.ts:16`) suit dans la PR front.

### 3.5 Garanties et ce qui les falsifie (règle 9)

Leviers :
- `ORIENTIA_SABOTAGE_V2` (pipeline) et `ORIENTIA_SABOTAGE_PROD` (route), jamais posés en prod. La route refuse déjà de
  démarrer si `ORIENTIA_SABOTAGE_V2` est posée ;
- côté front, un levier par injection dans le test, comme au lot 2.

| # | Garantie | Levier qui la casse | Test qui doit rougir |
|---|---|---|---|
| G1 | aucun marqueur dans `token`, dans l'historique ni dans le message stocké | `V2=marqueur_garde` (pas de retrait) | V12 back, comparaison octet pour octet ; test d'historique |
| G2 | seul un identifiant rendu par un outil de la conversation est affiché | `V2=designation_sans_controle` | test : texte avec `[[psup:1]]` jamais rendu, qui ne doit apparaître ni dans `formations` ni dans `designees` |
| G3 | chaque chiffre d'un bloc est une valeur rendue par un outil pour cet identifiant, avec sa source | `PROD=chiffre_bloc_invente` (même nature que `FORME_SABOTAGE=chiffre_invente` de la faisabilité) | contrôle de bloc porté depuis `controle_page.py` : chaque chiffre est confronté à la base. Un bloc sans chiffre contrôlé rougit aussi (forme dégénérée interdite) |
| G4 | chaque lien vient de `lien_officiel` ou de l'URL MonMaster construite à partir de `uai` et `identifiant_source` ; aucun n'est inventé | `PROD=lien_invente` | même contrôle, sur les liens |
| G5 | ordre des trames de 3.1 | `PROD=formations_apres_token` | test d'ordre sur V12 et V13 |
| G6 | `sources` sans doublon d'identifiant, et chaque entrée a un `nom` | `PROD=sources_brutes` (comportement v1.0) | test sur Q1 et Q12 de la recette, reconstitués en doublure : le BUT de Carquefou en 3 puces, 5 puces « procedure » |
| G7 | aucun nombre lu dans un marqueur, ni par le vérificateur, ni par C1, ni par C2 | **structurelle** (1.2) : aucun levier honnête, sabotage non fabriqué | test exhaustif sur les 3 945 identifiants, et son témoin positif dans le même test (52 places, 3 ans) |
| G8 | la désignation se lit sur le texte final : une phrase retirée emporte son marqueur | `V2=designation_du_brouillon` | test : réécriture qui retire la phrase marquée, la formation ne doit pas être désignée |
| G9 | le rappel d'étape ne change pas la réponse | **structurelle** : le rappel ne rend rien au pipeline | test : `repondre` avec et sans rappel sur une doublure déterministe, réponses et traces identiques hors `etapes` |
| G10 | la forme suit la règle de la section 2 | `PROD=forme_ignoree` (toujours une liste) | table des 8 cas R0 à R7 |
| G11 | le front lit les messages stockés avant le lot B, et un front sans le lot lit ceux d'après | front : schéma stocké `.strict()` injecté | test de stockage dans les deux sens, plus V15 pour le flux |

## 4. Étapes lisibles en direct

### 4.1 Mécanisme

Dans `_boucle` (`src/v2/pipeline.py:210-264`), le rappel `on_etape` reçoit un dict au lieu d'une chaîne. Deux
moments :
- **avant** l'outil : `{n, outil, texte}` ;
- **après** l'outil : `{n, trouve, erreur, texte}`, où `trouve` vaut le nombre total rendu (`res.meta`) quand l'outil
  en a un.

La route traduit ces deux moments en `etape` et `etape_fin`, et `done.verification.etapes` les rassemble. La
faisabilité (1.2) laissait ouverte une question : un changement limité au rappel dispense-t-il d'un re-banc ? Elle
n'a plus d'objet, puisque le prompt change de toute façon (section 6).

### 4.2 Phrases d'étape

Défauts mesurés par la faisabilité (1.3) et recomptés le 01/10 sur les 85 tours v2e5. Corrections dans
`phrase_etape` :

| Défaut | Mesure | Correction |
|---|---|---|
| `je lis la fiche None` | F-R02 | sans identifiant valide : « je lis une fiche » ; jamais un identifiant brut ni `None` |
| codes bruts de type (`IFSI diplome_sante`) | faisabilité 1.3 | libellé du type lu dans la base (`type_libelle`, le plus fréquent par type) |
| `les valeurs possibles de secteur_master` | idem | table fixe de 6 libellés pour les 6 champs de `lister_valeurs` (« les secteurs de master »...) |
| question recopiée en entier pour `chercher_connaissance` (jusqu'à 150 caractères) | idem | libellé du thème quand il est donné (T1 « Parcoursup »...), sinon les 60 premiers caractères coupés à un mot, suivis de « … » |
| étapes identiques répétées | **18 répétitions consécutives sur 301 étapes** | « je cherche encore … » quand la phrase est égale à la précédente du tour |
| outil en erreur dit comme une recherche normale | **11 outils en erreur sur 301 exécutés, dans 9 tours sur 85, tous `filtre_invalide`** | `etape_fin` avec `erreur`, texte « recherche refusée, je la reformule » ; jamais « aucune trouvée » sur une erreur (relu sur trace par la faisabilité) |
| département sans nom (`dans le département 63`) | `lieu.departement` NULL pour 59 et 63 (faisabilité) | le code est gardé, aucun nom inventé. Ajouter une table officielle des départements (COG de l'INSEE) serait une donnée de plus : hors lot |

Phrases de résultat (`etape_fin.texte`) :
- « 6 formations trouvées » ;
- « aucune formation ne passe ces filtres » quand `trouve` = 0 sans erreur ;
- « recherche refusée, je la reformule » en cas d'erreur ;
- vide pour `mettre_a_jour_profil`.

Toutes sont construites par le code, jamais par le modèle (choix Q2 du cerveau).

## 5. Front (`OrientAI_Platform`)

### 5.1 Pendant l'attente : animation A

- `ThinkingLoader` montre **une seule ligne** : la phrase de l'étape en cours, avec un reflet qui la parcourt. À
  chaque nouvelle `etape`, la phrase glisse vers la suivante. Une `etape_fin` en erreur remplace la phrase par « recherche
  refusée, je la reformule ».
- `prefers-reduced-motion` : ni reflet ni glissement, texte seul.
- `aria-live="polite"` sur la phrase. C'est déjà le cas (`ThinkingLoader.tsx:50`).
- Sans étape (court-circuit, back v1.0), le texte fixe actuel reste.

### 5.2 Après la réponse : la ligne « Vérifié »

- La ligne se replie en un bouton (`aria-expanded`) : « Vérifié sur N fiches officielles » si `fiches` ≥ 1, sinon
  « Vérifié sur K pages officielles » si `pages_procedure` ≥ 1, sinon « N recherches faites ». Aucune ligne s'il n'y a
  eu aucun outil.
- Déplié : chaque étape avec son résultat ou son erreur, puis « N chiffres vérifiés dans les données officielles ».
- Ouvert d'office si `verification.ouvrir` (R6).

### 5.3 Blocs

Composants neufs, conformément à la faisabilité (section 2) : `ComparisonTable` et `FormationCard` ne se
réutilisent pas, `SourceChip` et le résolveur de sources si.
- `FormationFiche`, `FormationListe`, `FormationTableau` : tri sur des boutons d'en-tête avec `aria-sort`, tri
  numérique, valeurs manquantes en bas ; groupement et « Voir plus » en R4.
- Deux plateformes : deux blocs titrés.
- Le nom officiel est un lien quand `lien` existe, ouvert dans un nouvel onglet ; puis le nom distinctif ; puis
  l'établissement et la commune.
- Chaque chiffre est suivi de sa source, rendue par `SourceChip`.
- Masquage des tableaux de `tableaux_remplaces` dans le rendu markdown du message (R7).
- Style : jetons de la Direction A, déjà repris par la page de faisabilité. Mobile d'abord, aucun défilement
  horizontal de page : le tableau défile dans son propre cadre.
- Pas de réponses suggérées : aucune n'est affichée aujourd'hui après un message (les seules suggestions sont celles
  de l'écran vide, `EmptyState.tsx:62`), et le lot n'en ajoute pas.

### 5.4 Stockage

- `StoredMessageSchema` reçoit deux champs facultatifs : `formations` (schéma de la trame) et `verification`.
- La version reste `orientai_history_v2`, comme pour l'ajout de `structured` (`conversations.ts:28-30`) : un ancien
  message sans ces champs se rend en texte seul.
- Un front plus ancien qui lit un message nouveau retire les clés inconnues (`z.object`). Prouvé dans les deux sens
  par G11.

### 5.5 Vérification (phase B)

verify-kit v2 (`/verify-web`), qui comprend :
- la gate statique ;
- le harness sur un **rejeu des trames réelles du palier 0**, servies par une doublure SSE locale : 0 appel API ;
- la régression visuelle sur des baselines neuves, en ordinateur clair et en téléphone sombre ;
- l'oracle vision ;
- 0 erreur console ;
- les captures commitées.

Reste hors du headless : la recette téléphone de Matteo sur la prévisualisation.

## 6. Prompt v4

- Fichier : `docs/cerveau/forme/prompt_conseiller_v4.txt`. Il reprend le v3 et ne change que la ligne 58.
- sha256 figé dans `src/v2/prompt.py` après validation, mot pour mot, par Matteo, comme E5-1.
- **P-a, recommandé.** La ligne 58 du v3 (« Quand tu cites une formation, donne son intitulé, son établissement et sa
  ville, tels que l'outil les rend. ») est remplacée par :

  > - Quand tu présentes une formation à l'élève, écris juste après son nom son identifiant entre doubles crochets, tel que l'outil le rend, par exemple [[psup:2495]]. L'élève verra sa fiche officielle : nom complet, chiffres sourcés et lien. Ne marque que des identifiants rendus par un outil.

  - Ce qui est retiré : demander au modèle de recopier établissement et ville. Le bloc les affiche à partir de la
    base, ce qui rend cette consigne redondante (faisabilité, section 6).
  - Ce qui reste : le modèle nomme la formation (« juste après son nom »), sinon le texte retiré de ses marqueurs ne se
    lirait plus.
  - La forme de la phrase reprend celle de la ligne 31 (citations de procédure), que le modèle suit déjà.
- **P-b.** La ligne 58 est gardée et la consigne ajoutée juste après. C'est plus prudent pour le texte, mais une ligne
  de plus, et le modèle continue de recopier ce que le bloc affiche déjà.
- Aucun autre retrait : le prompt v3 n'a **aucune** consigne de tableau (faisabilité, section 6 : `grep tableau`
  rend 0), il n'y a donc rien d'autre de redondant.
- Si la mesure D2 n'est pas tenue (8.3), **ce n'est pas le prompt qu'on retouche**. On ouvre un mécanisme : par exemple
  une réécriture déclenchée par le code quand un nom de formation rendue apparaît sans marqueur. Elle passe par un
  contrat, une mesure de sa précision avant tout run, et le go de Matteo.

## 7. Version, empreintes, mise en prod

- **Version `v2f`** :
  - `src/eval/multiversion/versions/v2f.py` est le v2e5, plus le prompt v4, la désignation et les étapes enrichies ;
  - v2e5 reste rejouable derrière son drapeau de version, comme v2e6 à l'étape 5.
  - **À vérifier en phase B** : si la désignation est active pour toutes les versions dans `_fin`, la trace des
    versions antérieures change de forme (champs ajoutés), mais pas leurs réponses. Le test
    `test_catalogue_des_versions_anterieures_identique_a_main` (étape 5) sert de modèle.
- **Empreintes** : `src_v2_sha` et `prompt_fichier_sha` changent. Il faut mettre à jour `ATTENDU` (`src/api/v2.py:38`)
  et `docs/prod/empreintes_attendues.json` (canary) **avec les valeurs du code joué aux bancs**, et rien d'autre. Ce
  sont les mêmes règles qu'au lot 2 : c'est ce qui garantit qu'on sert ce qui a été mesuré.
- **Ordre de mise en prod**, sur go de Matteo relayé par Jarvis :
  1. back : Railway, `/health` qui porte les nouvelles empreintes, canary vert. Le front de prod l'affiche sans
     changement (V15) ;
  2. front : Vercel, verify-kit contre la prod.
- **Retour arrière** : chaque côté revient indépendamment.
  - Back : redéploiement de 669d3974, l'image actuelle. L'ancien `ATTENDU` revient avec son code.
  - Front : le déploiement précédent, `dpl_F8av`. Ce front, avec un back v2f, affiche le texte sans marqueurs.
- **Réserve de Jarvis (01/10, relecture du contrat), valable si L3 = P-a** : le prompt v4 ne demande plus au modèle
  l'établissement ni la ville, que seul le bloc affiche. Un back v2f derrière le front de prod actuel, qui ignore
  `formations`, montrerait donc des noms de formation sans établissement. Le flux reste correct (V15), c'est la
  lisibilité qui baisse. Conséquences :
  - back et front se déploient **le même jour**, le front au plus tard quelques minutes après le canary vert du back ;
  - un retour arrière du front seul laisse cette lisibilité dégradée : on replie alors le back avec lui ;
  - avec P-b, la ligne 58 reste et le texte garde établissement et ville : l'indépendance des deux côtés tient.

## 8. Re-banc, écrit avant tout run

### 8.1 Ce qui sert de référence

- **Avant = les traces v2e5 du 27/09**, déjà jouées : G5 45 tours, gate F 32, palier 0 9, lot 0 8, vertical 1
  (`results/multiversion/2026-09-27_v2e5/`). On ne les rejoue pas.
- **Ce que v2e5 n'a jamais mesuré** (relevé le 01/10 et signalé à Jarvis, qui a corrigé les planchers de l'ordre) :
  - erreurs de fait et refus : étape 5 sans juge (10922, RAPPORT v2e5, section 1 : « GF1 à GF3 non mesurés »). Le
    3,4 % de la clôture vient de v2e4 ;
  - critère 1 : il ne se calcule que sur vertical et lot 0 (`src/eval/multiversion/mesures.py`, exposition du banc E),
    et v2e5 a joué 1 tour vertical sur 79.
- **Latence** : la vitesse de l'API varie d'un jour à l'autre (lot C : 13 secours un soir de traîne). D'où, en plus du
  p90 brut accompagné de la sonde de vitesse, deux grandeurs qui ne dépendent pas de la vitesse de l'API : les appels au
  modèle par tour et les jetons de sortie par tour (accord de Jarvis, 01/10).

### 8.2 Options (choix L1)

| | Bancs | Mesure en plus | Coût API (supposé) |
|---|---|---|---|
| **R1** (reco) | palier 0 (10 tours), gate F (32), G5 (45), 2 sondes de vitesse | juge gate F avant et après, si L2 | **≈ 5,6 USD, plafond 6,30** |
| R2 | R1 + vertical joué en v2e5 **et** en v2f le même jour (79 + 79 tours) | critère 1 et 1 bis, avant et après sur le même jour | R1 + ≈ 11,10, plafond 17,50 |
| R3 | R1 + vertical joué en v2f seul | critère 1 comparé à v2e6 (62,5 % / 74,0 %, RAPPORT v2e6), qui n'est pas la même version : témoin indirect | R1 + ≈ 5,55, plafond 11,90 |

D'où viennent les coûts, tous dans les registres `budget.json` :
- G5 v2e5 : 2,7072 USD ;
- gate F v2e5 : 2,2181 USD ;
- 9 tours de palier 0 v2e5 : 0,48 USD ;
- sondes : 0,0753 et 0,0807 USD ;
- vertical v2e6 : 5,5503 USD, transposé à v2e5 et v2f (supposé) ;
- les marqueurs ajoutent environ 0,7 % de jetons de sortie (supposé, 1.1).

### 8.3 Mesure clé : formations désignées contre formations citées

« Citées » = le critère (c) de la faisabilité (`docs/forme/mesures/regle_forme.py`), rejoué sur le texte final sans
marqueurs. Ce n'est pas une vérité terrain : (b) et sa borne haute ne s'accordent que sur 69 tours sur 85 (faisabilité,
4.2). Les seuils ci-dessous en tiennent compte.

| # | Mesure | Seuil | Statut |
|---|---|---|---|
| D1 | marqueur de formation dans un `token`, dans l'historique ou dans un message stocké | 0, sur tous les tours joués | **bloquant** (G1) |
| D1b | marqueur mal formé laissé dans le texte (`[psup:…]`, `[[psup:…]` non fermé) | publié, avec la liste | relu |
| D2 | couverture : parmi les tours où (c) ≥ 1, part de ceux qui ont au moins une formation désignée valide | **≥ 90 %** sur gate F + G5 réunis | **bloquant** |
| D3 | marqueurs invalides (inconnus ou jamais rendus) / marqueurs écrits | ≤ 5 % | alerte : publiée, et relue avec Jarvis si dépassée |
| D4 | accord de forme : rendu calculé sur `D` contre rendu calculé sur (c) | publié ; 10 désaccords tirés au hasard (graine écrite avant) et relus par Jarvis | informatif : (c) est lui-même approché |
| D5 | répartition des formes jouées (R0 à R7) | publiée | informatif |

Pourquoi 90 % : sur 69 tours v2e5 où (c) ≥ 1, un seuil plus haut confondrait l'obéissance du modèle avec les erreurs
de (c), qui compte aussi des formations « en passant ». Ce seuil est écrit avant le run et ne bouge pas après.

### 8.4 Planchers de non-régression contre v2e5, sur les mêmes bancs

| # | Mesure | v2e5 (27/09) | Plancher v2f |
|---|---|---|---|
| N1 | chiffres affichés adossés, citations valides | 100 % (GF5) | **100 %**, bloquant |
| N2 | pannes ; latence maximale | 0 ; 121,01 s | 0 ; ≤ 125 s (GF4) |
| N3 | gate F : fiches attendues, clarification, multi-tour | 99/102, 5/5, 7/8 | ≥ 96/102 (au plus 3 de moins : bruit d'un run unique), 5/5, ≥ 6/8 (seuil du gate F) |
| N4 | G5 : P1, P2, P3, P5, P6 | 44/45, 0, 0, 100 %, 0 | ≥ 44/45, 0, 0, ≥ 90 %, 0 |
| N5 | G5 : P4, profil | 48/51 (94,1 %) | ≥ 46/51 |
| N6 | secours | G5 3, gate F 0 | au plus 2 de plus par banc, avec la sonde de vitesse pour lire une traîne de l'API |
| N7 | appels au modèle par tour, médiane | G5 3 (44 tours hors court-circuit) ; gate F 3 (32) | ≤ 3 sur chaque banc |
| N8 | jetons de sortie par tour, moyenne | G5 4 740 ; gate F 6 060 (registre `usage` des traces) | ≤ v2e5 × 1,05 sur chaque banc (4 977 ; 6 363) |
| N9 | latence p90 brute | G5 106,69 s ; gate F 40,43 s | publiée avec la sonde ; pas de seuil (vitesse de l'API) |
| N10 | erreurs de fait, gate F (juge, si L2) | à juger sur les traces du 27/09 | après ≤ avant + 1 |
| N11 | refus, gate F (juge, si L2) | idem | après ≤ avant + 1, publiés avec et sans les secours |

Juge (L2) :
- même juge, même rubrique et même construction du lot que les mesures précédentes, `src/eval/multiversion/juge.py`
  sur le banc `gatef` : fiches attendues en carte B, phrase du protocole et `CONSIGNE_NOMMAGE` ;
- avant et après mélangés dans un seul lot à l'aveugle, graine écrite avant ;
- `claude -p` par `judge_v2/juge_stdin.sh`, qui refuse une `ANTHROPIC_API_KEY` ;
- un seul passage, sans rejugement ;
- go explicite de Matteo, puisque ça passe sur le quota de l'abonnement.

### 8.5 Ce que R1 laisse sans contrôle

**Le critère 1** (chiffres attendus cités justes) n'est pas mesuré en R1. Le marqueur, ou le bloc que le modèle sait
voir apparaître (« L'élève verra sa fiche officielle »), peut changer la façon dont le modèle écrit les chiffres dans
son texte : il pourrait en écrire moins, ou les reporter sur le bloc. R1 ne le verrait pas :
- N1 garantit que les chiffres écrits sont adossés, pas qu'ils sont présents ;
- N3 compte les fiches rendues par les outils, pas les chiffres cités.

Ce qui l'atténue sans le mesurer :
- les chiffres du bloc sont exacts par construction (G3) ;
- N8 verrait une chute nette des jetons de sortie, mais pas une substitution à longueur égale.

**R2 est l'option qui le couvre.** Elle mesurerait aussi un critère 1 bis « texte et bloc » : les chiffres que l'élève
voit réellement.

### 8.6 Paliers, budget, arrêt

Un go de Matteo par palier, relayé par Jarvis. Registre `results/multiversion/2026-10-xx_v2f/budget.json`.

| Palier | Contenu | Plafond | Gate pour passer au suivant |
|---|---|---|---|
| 0 | 10 tours, un par cas de rendu : F-R16 (liste), G5-08 t0 et t1 (tableau de 14), F-HSAN-21 (fiche), F-HSAN-02 (tableau du modèle), V-INF-01 (deux plateformes), F-R10 (6 outils et une erreur d'outil), G5-09 t0 à t2 (absence) | 0,80 USD | D1 = 0 ; 0 panne ; une désignation au moins sur chaque tour où (c) ≥ 1 ; trames conformes au schéma v1.1 ; rejeu des trames dans le front local, captures |
| 1 | sonde + gate F (32 tours) | 2,50 USD | D1, N1, N2, N3 |
| 2 | sonde + G5 (45 tours) | 3,00 USD | D1, N1, N2, N4, N5 |
| J (si L2) | juge gate F, avant et après (64 tâches) | 0 USD d'API, quota de l'abonnement | |
| 3 (si R2 ou R3) | vertical | voir 8.2 | |

Arrêts automatiques :
- dépense d'un palier au-delà de son plafond ;
- plus d'une panne dans un palier ;
- un D1 ≥ 1 au palier 0.

Dans ces cas, on s'arrête, on fait un rapport et on attend Matteo.

### 8.7 Règle de décision

- **Lot B prêt à être livré** si D1 et D2 tiennent, et N1 à N8 aussi. Il faut aussi N10 et N11 s'ils sont jugés, et le
  critère 1 en R2 ou R3 (après ≥ avant − 2 points).
- **Sinon** : rapport, puis Matteo décide. Aucun correctif de prompt cas par cas. Un D2 non tenu ouvre le mécanisme
  de la section 6, avec son propre contrat.
- Un amendement se date avant la lecture des résultats concernés.

## 9. Estimation (jours d'agent, estimation et non mesure)

| Poste | Jours |
|---|---|
| contrat (ce document) | fait |
| back : désignation, retrait, étapes (`src/v2`), trames `formations`, `etape_fin`, `verification`, sources corrigées (`src/api`), version v2f, empreintes, tests et leviers G1 à G10 | 2,5 |
| front : animation A et « Vérifié », fiche, liste, tableau triable, groupement, deux plateformes, masquage R7, stockage, G11, V12 à V15 | 3 |
| verify-kit et rejeu des trames | 0,5 |
| re-banc et rapport | 1 |
| **total** | **7** (la faisabilité en estimait 8 ; le contrat est fait) |

## 10. Non établi (supposé)

- Le coût des bancs : postes de l'étape 5 transposés, et vertical de v2e6 transposé.
- Le nombre de jetons d'un marqueur (environ 8), et donc environ +0,7 % de sortie.
- L'obéissance du modèle au marqueur : c'est l'objet de D2.
- L'effet du marqueur sur la façon de citer les chiffres (8.5).
- Le confort de l'animation A au-delà de 30 s : jugé sur maquette, pas sur un élève (faisabilité, 7).
- La validité du critère (c) comme référence de D2 au-delà des 64 couples contrôlés à la main (faisabilité, 4.6).

## 11. Amendements d'exécution (v1.1, 01/10/2026, écrits avant tout run)

1. **Composition du palier 0 (8.6)**. Le lanceur joue des conversations entières (`--limite` prend des identifiants
   de conversation), pas des tours isolés. Mesure du 01/10 : G5-08 a 3 tours et G5-09 en a 5, d'où 13 tours pour
   environ 1,05 USD aux coûts v2e5, au-delà du plafond de 0,80. G5-09 (absence) est remplacé par **F-R02** : un seul
   tour, environ 0,05 USD, une absence affirmée relevée par le lexique, et c'est aussi le cas « je lis la fiche None »
   de la section 4.2.
   - Palier 0 : F-R16, G5-08 (3 tours), F-HSAN-21, F-HSAN-02, V-INF-01, F-R10, F-R02, soit **9 tours, environ
     0,65 USD** aux coûts v2e5.
   - Plafond inchangé : 0,80 USD.
2. **Libellés de type des phrases d'étape (4.2)**. Le contrat disait « libellé du type lu dans la base, le plus
   fréquent ». Or, mesuré le 01/10, le libellé le plus fréquent de `diplome_sante` est « DTS Imagerie médicale et
   radiologie thérapeutique » (36 formations sur 185) : il nommerait mal toute la catégorie. On utilise donc une
   table fixe de 11 libellés courts (`TYPES_PHRASE`, `src/v2/pipeline.py`).
3. **`done.verification.etapes`** porte aussi `texte_fin`, la phrase de résultat, que le front affiche dans le
   « Vérifié » déplié.

Instrument du re-banc : `docs/forme/mesures/rebanc_lotB.py`, écrit et contrôlé avant tout run.
- Témoin négatif : sur les traces v2e5, dont le prompt ne demande aucun marqueur, D2 = 0/65.
- Témoin positif : les mêmes traces, avec les formations de (c) injectées comme désignées, donnent D2 = 59/59.
- Les valeurs « avant » qu'il recalcule retrouvent celles du rapport v2e5.

