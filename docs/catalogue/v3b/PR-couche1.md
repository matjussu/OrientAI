# V3b couche 1 : écoles privées (diplômes visés et à grade) et concours communs, avec la PR B (#343)

Branche `feat/v3b-couche1-c3` (ordre 2026-11-16-1340), vers `main`. **Mise en prod autorisée par Matteo le 20/11** (phrase relayée, confirmée 15820, 15822, 15825) : fusion à la tête vérifiée `12794a86` dans la fenêtre de la section 5 de la procédure, jamais avant l'envoi de la base.

**C'est la SEULE fusion du back pour ce train** (décision de Jarvis du 18/11). Elle contient la PR B de Claudette 1
(#343), qui n'est pas fusionnée à part : une fusion, un déploiement, aucune fenêtre où le code de #343 servirait seul.
**Base et code ensemble** : à fusionner avec l'envoi de la base reconstruite sur le volume et `ORIENTIA_BASE_C_PATH`,
jamais avant, après le déploiement du front. Procédure : `docs/catalogue/v3b/PROCEDURE-prod-v3b.md`.

## Empreintes (C6, 19/11)

| | Valeur | Relevé |
|---|---|---|
| `src_v2_sha` | `d496e341b0b5` | git archive de 7ff1057d ; aucun fichier de `src/v2` n'a changé depuis |
| base, fichier | `6c6761484548` (sha256 complet dans `ATTENDU_V2W`) | `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite`, code 7ff1057d |
| base, canonique | `32ea3ed05ef4` | manifeste de la même base |
| corpus | `1c66a8112920` | fiche « Comment je fonctionne » à 35 000 formations (texte de Matteo, 15782) |
| prompt | `b76f2e49189e` | inchangé |

Avant (prod, v2w) : `src_v2_sha` 370fa0340033, base 0cf2d76283bc, corpus 7f55d16cf496.

## Ce que cette PR porte de #343 (relecture de la prod, PR B, Claudette 1)

La branche de #343 est fusionnée par `git merge` (18/11 rebase sur sa tête 46764645, puis 27cdc32d le 19/11 pour ses
sept constats du soir, jamais de rejeu). **#343 fait foi** pour la description, les mesures et les leviers ; elle sera
fermée comme portée par cette PR. À nommer d'abord, parce que la reconstruction en dépend :
- **8593b354, référence de dérive réécrite** sur sa base de contrôle (geste T-DERIVE, B137) : la reconstruction de cette
  PR est comparée contre elle (puis ca851fc3, ci-dessous) ;
- **63138780, règle B473** (seuil des témoins de prod : plus haute entrée du premier appel + 150) ;
- **7672a67b, statut de licence** de la cartographie Parcoursup 2026 ;
- **46764645, retouche de M19** (la raison de page non lue selon le type du champ ; « M19r » dans les comparaisons) ;
- **M16** touche aussi `src/eval/format_d.py` et `audit_base_c.py`, **hors de `src_v2_sha`** (voir B588) ;
- mécanismes de base et de moteur de la PR B (R2, M2, M4, M5, M6c, M8, M9, M12a, M13, M15a à M15c, M16, M17a à M17c,
  M19, M20 ; `sante.py`, `outils.py`) ;
- **sept constats** de la relecture d'affichage du 18/11 au soir (raison sans cause, taux national seul, homonymes, lien
  de Lille, « non disponible ; N places », « jeu » dans les libellés de source avec T-JARGON étendu et T-CAUSE, tirets
  longs) : tableau dans #343, section « Sept constats ».

## Ce que la PR apporte

- **C1, données gelées** (`data/reference/v3b_*`, `docs/catalogue/v3b/tables/geler.py`) : 342 lignes Onisep (338
  actions), type et date de fin RNCP, porte, durée, prix, places 2026 (252 lignes du document, 906 portes), emploi
  InserSup (198 + 144), domaines ; tables relues par des relecteurs indépendants.
- **C2, base** (`src/collect/ecoles_v3b.py`, `concours_v3b.py`, `controles_v3b.py`) : 225 fiches Parcoursup enrichies,
  154 fiches neuves `univ:e…`, 8 fiches de concours, 15 contrôles T-V3B avec leurs leviers.
- **C3, moteur** (`src/v2/ecoles.py`, `src/v2/rendu_v3b.py`, crochets dans `outils.py`) : fiche type dans `lire_fiche`,
  blocs D4 des recherches, prix et places dans `comparer`, fiches de concours par leur nom.
- **C4, panneau** (`src/api/fiches.py`) : `selon_ecole`, plateforme « ecole » ; front : OrientAI_Platform #191
  (`feat/v3b-ecoles`, brouillon), qui part AVANT ce back.
- **C5** : harnais du test d'accès (`univ:`, `concours:`).

## La journée du 19/11 : fusion, relectures, quatre reconstructions

**Fusion** de la relecture d'affichage de Claudette 1 (27cdc32d, cinq conflits, aucun rejeu).

**Relectures indépendantes de l'affichage, sur dossiers fermés que je n'ai pas lus** :
- dossier 2 (76 sorties : les 38 du 18/11 rejouées, 28 cas forcés, 10 neuves, `generer_2.py`) : aucune régression de
  fond ; deux bloquants (Sésame rendu en « concours propre », places d'une autre porte de la fiche) et cinq corrections ;
- dossier 3 (35 sorties bornées aux cinq points, `generer_3.py`) : aucun bloquant, quatre retouches (A1 à A4) ;
- dossiers 4 et 5 : les retouches, lues par Jarvis.
Les générateurs ont trouvé eux-mêmes trois défauts en échouant sur une marque : R2 absent des listes et de `comparer`
(3ee2b952), le niveau d'entrée lu sur la première case d'une fiche à plusieurs lignes du document (d0c3bc84), et une
case à banque écartée à raison par la porte.

**Les quatre reconstructions** (`docs/catalogue/v3b/construction/construire.sh`, accord de Matteo 15767, une étape à
la fois, garde mémoire 300 Mo sur reelle et blanc, garde disque 10 752 Mo) :

| # | Code | Résultat | Ce qui a suivi |
|---|---|---|---|
| 1 | 79abeb94 | **refusée** par T-JARGON (2 libellés « jeu fr-… » posés par les modules du graphe) et T-DERIVE (58 faits renommés par le millésime santé) | 842d34a1 (toutes les sources par `libelle_source`) ; ca851fc3 (référence de dérive réécrite, geste B137 validé par Jarvis sur un diff de 58 lignes, valeurs identiques) |
| 2 | df21fd67 | promue `bf5d8e0da77a` / `b3502dd143a9` ; canonique arrêtée par **mon témoin** | c45de2c4 (les faits renommés s'apparient : `fait_id` porte le millésime) |
| 3 | d97ffe92 | promue `4e7f5b8c6378` / `d0430277a98e` (raison d'insertion vraie de la formation, ponctuation du total partiel) | contre-relecture bornée |
| 4 | 7ff1057d | promue **`6c6761484548` / `32ea3ed05ef4`** (prix d'un cursus d'un an publié tel quel) | base finale |

À chaque construction : corpus « avant » refait par le code de la base de contrôle (b6edb4a0), qui doit redonner ses
empreintes (témoin d'instrument) ; écarts du corpus et de la base rangés sous des mécanismes nommés par
`docs/catalogue/v3b/construction/ecarts.py` (P1, P4, P6, M19r, R4), tout autre écart arrête. Base finale : M19r 29 876,
P1 4 398, P4 58, P6 11, R4 1 793, **tous les écarts expliqués** ; référence de dérive réécrite par la base identique à
l'octet ; compte de la fiche 35 000.

**Preuve P4 par transitivité** (construction 2) : `ecarts.py` n'avait pas de clé pour la table `fait`, dont le
`fait_id` porte le millésime ; P4 y renomme 58 faits santé, vus « seulement avant / seulement après ». La répétition à
sec du matin ne pouvait pas le voir, P4 étant absent de la base candidate du 18/11. L'étape avait supprimé la base à
blanc ; la même étape venait de prouver blanc = réelle hors couche 1, avec les mêmes exclusions : le témoin corrigé a été
rejoué contre la réelle (accord de Jarvis). Constructions 3 et 4 : contre le blanc, comme prévu.

**Canonique avant temoins** (constructions 3 et 4, accord de Jarvis) : canonique, en lecture seule, libère la base à
blanc (439 Mo) avant la copie jetable des témoins. Relevé : C: 11 506 Mo après controles, point bas prévu des témoins vers
11 060 dans l'ordre d'avant ; trois suppressions hors du dossier de travail refusées par le harnais. Les deux étapes
entières ; la base ne quitte le dossier de travail que si les deux sont vertes. Construction 4 : l'étape blanc a été
jouée avec la garde de 10 752 Mo comme seul arrêt (point bas 10 940).

**B585, rendu sous l'empreinte** (04040c59) : le rendu des fiches d'école vivait dans `src/eval/couverture/` et
échappait à `src_v2_sha` (d0c3bc84 avait changé l'affichage sans changer l'empreinte). `rendu_v3b.py` et
`sorties_v3b.py` sont dans `src/v2` ; témoin : un caractère changé dans le rendu change l'empreinte ; les 35 sorties du
dossier 3 régénérées sont identiques à l'octet. Les autres modules hors de `src/v2` qui décident de l'affichage
(`format_d`, `base_c.outils`, `URGENT_RESPONSE`…) existent en prod depuis toujours : B588, après le train.

## Test d'accès, banc « après »

- **Test d'accès « après »** sur la base finale : **46 sur 54**, identique case pour case à la base réelle du 18/11
  (`docs/catalogue/v3b/acces/apres_base_finale/`).
- **Banc « après »** (`results/multiversion/2026-11-19_v3b_apres/`, go de Matteo, D9) : 10 conversations, **0,506 USD
  facturés** (avant 0,553). Verdicts dans `LECTURE.md` (les miens, partagés par Jarvis) : Q02 et Q05 passent d'ÉCHEC à
  conformes, Q03 et Q10 conformes, aucune affirmation fausse venue de nos sorties, aucune régression. Ce qui reste est du
  modèle : B589 (la couche 1 n'est pas mobilisée par une question générale), B590 (« reconnu par l'État » repris de la
  question, tirets longs du modèle).
- **Q03, premier essai** : le premier appel au cerveau n'a jamais répondu (ReadTimeout à 213,5 s, aucun outil),
  secours d'échéance servi ; gardé dans `v2w__v3b_couche1.jsonl`. Rejeu une fois (accord de Jarvis) dans
  `results/multiversion/2026-11-19_v3b_apres_rejeu_Q03/`, la réécriture du `.jsonl` ayant été refusée par le harnais.
- **ENTREE_MAX** : 9 441 (`entree_max.json`, 10 mesures). +43 jetons au premier appel sur chaque question : description
  de `suites` allongée par 4d5d45c9 (M11, PR B), hors couche 1.

## Tests

- **Suite locale complète sur la tête 12794a86** (tient lieu de CI, Actions GitHub bloquées par la facturation) :
  `docs/catalogue/v3b/construction/suite_locale.sh`, le 20/11 de 19:55 à 21:20, base finale `6c6761484548`, catalogue
  2026 de la construction du 19/11 : 334 unités, une par processus, garde mémoire 1 Go et garde disque
  (`test_eco_gestion_lot1.py` test par test sous 300 Mo, accord de Matteo 15825 ; `test_v2_lotC.py` seul à la fin, 28 min) :
  **6 628 verts, 0 échec**, 69 ignorés, aucune coupure. Point bas : mémoire 1 817 Mo, C: 11 160 Mo.
- Recalages du 20/11 (0f04e48c, 12794a86), tests seulement, `src_v2_sha` inchangé `d496e341b0b5` : comptes exacts de la
  couche 1 (+154 fiches d'école, fiche à 35 000, 146 lignes rangées, 10 au domaine non calculé, +4 à Toulouse), forme
  P4 du millésime, et assertion explicite sur B591 (le bloc des écoles rend HEC « comptabilité et gestion financière »
  pour « DCG » : faux voisin, au backlog, le test rougira à la correction).
- Chaque garantie du jour a son levier : `titres_banque_propre`, `places_toutes_portes`, `lignes_confondues`,
  `borne_privees_muettes`, `devenir_arrondi_par_part`, `devenir_non_declare`, `prix_un_an_moyenne`, `virgules_mangees`,
  `jeu_dans_source`, `cause_affirmee`.

## Backlog du train

`docs/catalogue/v3b/BACKLOG-train-v3b.md` (par gravité). Entre autres : B570 à B590.

## Plan de test (avant la fusion)

- Front déployé d'abord : OrientAI_Platform #191 fusionnée le 20/11 à 21:22 (`960cdac5`), Vercel
  `dpl_8yq95SwCSMgzAQ1ecHmX2BTcdov5` READY ; témoins sur clairiere.eu (fiches Parcoursup, Parcoursup de Dauphine et site
  de Dauphine, ordinateur et téléphone, 0 erreur). Puis la procédure : base sur le volume, variable,
  `railway up`, `/health` égal à `docs/prod/empreintes_attendues.json`, témoins de prod (`temoins_prod_v3b.py`,
  `--entree-max`), retour arrière d'un bloc (section 7 de la procédure).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01L42hMMvm9dz5wXwcEVMjb1
