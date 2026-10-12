# Lot PASS/LAS : point d'étape du code, avant l'éclaireur (10/10/2026)

Avenant de l'ordre 2026-10-10-0815, go de Matteo 12041 (D1 à D9), D5 précisé par Jarvis (06:54Z). **Aucun appel payant,
rien en prod.** Branche `feat/lot-pass-las`. Critères commités avant le code : `CRITERE-pass-las.md` (e400ca23).

| Commit | Contenu |
|---|---|
| 955d21cf | base neuve par fiche : bloc « Accès santé », B31, C1, entrée en 2e année |
| 5274a5ab | chaîne `src/v2/sante.py`, trois portes, accès A3 à A6, données nationales à plat |
| 3974b181 | `lire_fiche` sans marqueur orphelin, LAS signalées quand un PASS manque, rejeu classé |
| b8c69cb9 | empreintes : `src_v2_sha` **a76e834fce8c** (git archive de 4e234cb2 ; 39eec1ef1647 sur 3974b181 avant la remarque de Jarvis sur le conditionnel du maillon « pour qui »), base **3b0cd297de49** (canonique **38c6f29d2d17**) |

## Critères, tels que mesurés

| Critère | Résultat | Trace |
|---|---|---|
| Témoin de construction | le code de `main` redonne le canonique de prod `f6caa8588d94` | CRITERE, section 0 |
| B-1 B31 | 11 changements de type, égaux à la liste mesurée avant le code ; contrôle T-B31-PREFIXE, levier `b31_prefixe_partout` : construction refusée | `tests/test_pass_las_base.py` |
| B-2 bloc santé | 720 fiches (271 PASS, 449 LAS), égales au compte indépendant ; T-SANTE-BLOC, levier `sante_bloc_h4_seul` : construction refusée | idem |
| B-3 C1 | 0 « faculté partenaire » (205 avant) | idem |
| B-4 entrée en 2e année | 7 universités septembre 2026, Aix-Marseille septembre 2024 (dit périmé), Toulouse « le document ne dit pas » | idem |
| B-5 neutralité | comparaison table par table avec la prod : **0 écart hors liste** | `mesures/comparer_bases_943d_38c6.json` |
| N-1 | 52 chiffres nationaux relus cellule par cellule dans le tableur ; un chiffre changé rougit ; portée dans la donnée | `tests/test_pass_las.py` |
| N-2 | règles recopiées par début et fin depuis les copies, sha256 de chaque brut vérifié | idem |
| K0 accès | A1 à A6 et C1 au vert, aucune case verte devenue rouge (57 cas) ; A7 garanti par la sortie d'outil (règles dans la chaîne) ; A8 (repli lexical) à relire en sémantique à l'éclaireur | `mesures/acces_k0_comparaison.json` |
| K-outil-1 à 8 | verts, chacun avec son levier vu rougir (7 leviers des outils, 2 de la construction) | `tests/test_pass_las.py` (48) et `test_pass_las_base.py` (10) |
| R-1 rejeu | 1 780 appels archivés, code ET base du lot : 173 changent, **0 inattendu** (118 `lire_fiche` PASS/LAS, 15 A3/A5, 6 A4, 34 B31) ; les 32 comptes BTS ne bougent que par les 2 fiches B31 (vérifié par remise en « autre », témoin dans le même run) | `mesures/rejeu_2dfc1f78_final.json`, `classement_rejeu_final.json`, `verifier_b31_bts_final.json` |
| R-2 suite | hors ligne, réseau coupé : **4 545 réussis, 0 échec** ; tests adaptés aux changements voulus (B31 : CIEL 458 -> 459, « autre » 140 -> 129, exception C6 vide, levier B31 du code devenu inerte) | commit 5274a5ab |

## Écarts de ma main (trouvés et corrigés avant ce point)

- **Instrument aveugle** : la première vérification des comptes BTS comparait des fiches affichées tronquées ; son témoin
  positif (liste autorisée vidée) ne voyait rien. Remplacée par une remise des 2 fiches en « autre », avec témoin dans le
  même run.
- **URL composée** : l'adresse de la note SIES et celle du code de la santé publique avaient été écrites sans relevé ;
  remplacées par l'URL du verrou et par celle du fichier réellement téléchargé, avant tout test.
- **Marqueur orphelin** : `lire_fiche` portait un `[[s-...]]` dont l'enregistrement n'était pas transmis au pipeline ;
  vu en relisant la sortie, corrigé, testé.
- **Citations qui ne prouvaient pas la phrase** : « 30 crédits santé » sans l'article 3 de l'arrêté ; « L3 » et « ou en
  L2 » non portés par les extraits ; kiné cité par L4321-3 (qui ne dit pas l'exercice) au lieu de L4321-2. Corrigés.
- **Baisse de couverture annoncée après la construction** : « autre » 13 -> 10 (reclassement B31, 0 lien métier
  perdu) ; la règle demande l'annonce avant ; écrite quand la garde l'a signalée, dite ici.
- **Critère 0, seconde phrase** (« à règles neutralisées, même canonique ») : non tenue telle quelle, faute de levier qui
  neutralise toutes les règles du lot ; remplacée par B-5 (0 écart hors liste), plus précise.

## Correctifs de l'éclaireur (12/10/2026)

Éclaireur du 10/10 : 13 tours, 0,907182 USD (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT.md`, D-1 à D-3).
Feu vert de Jarvis pour les correctifs, hors ligne, chacun avec son test et son levier ; arbitrages du 12/10 (ligne
kiné seulement si la question nomme la kiné ; années écartées de la déclaration, B1 ; test de garde par la vraie
`_passe`). Chaque commit a passé sa suite ciblée sur son propre `git archive`.

| Commit | Contenu | Suite ciblée |
|---|---|---|
| 0b6d4634 | réponses brutes de l'éclaireur | |
| bcc3c036 | D-1, chaque chiffre affiché par la chaîne déclaré (années exceptées, B47) ; leviers `sante_valeurs_partielles`, `sante_annees_declarees` | 100 verts |
| 7f6b93b1 | D-2, kiné après une 1re année STS ou STAPS, les deux moitiés (art. 1, I-1° et II) ; leviers `sante_kine_sans_exception`, `sante_kine_sans_condition` | 103 verts |
| d2ed9952 | D-3, règles d'accès jointes par `chercher_connaissance` (outil ; corpus inchangé, fd3d2ac321f1), ligne kiné si la question la nomme ; leviers `sante_regles_connaissance_absentes`, `sante_kine_jointe_partout` | 108 verts |
| 1eec2feb | garde du lanceur : marge 0,164514 (plus cher des 46 tours mesurés) ; levier `ORIENTIA_SABOTAGE_LANCEUR=marge_figee` | 64 verts |
| 43b4b7ea | empreintes : `src_v2_sha` **d3d02d57d1fa** (git archive de 1eec2feb) | complète : 4 561 verts, 0 échec |
| 26c1addd | rejeu : 58 appels, 21 changent, 0 inattendu ; 7 phrases retirées, 7 passeraient | |
| 356ef571 | README des sources : 6 transcriptions de Légifrance nommées à côté de leur sha | |
| 3511506d | BACKLOG B47 (année lue comme effectif : 3 brouillons sur 13 réécrits au code final, 0 sur 3 698 réponses archivées) et B48 | |
| e91c1213 | prévision du rebanc (`prevision_rebanc.json`) | |

## Rebanc et correctifs du rebanc (12/10/2026)

Rebanc unique (go de Matteo 12065) : 75 tours, 2,637578 USD, `RAPPORT-rebanc.md` du dossier de l'éclaireur. Correctifs
sur go de Matteo 12069, chacun testé sur son propre `git archive` :

| Commit | Contenu | Suite |
|---|---|---|
| dee9ce1e, 67093969 | réponses brutes et rapport du rebanc | |
| 4b44ff80 | B47 : l'extracteur ne lit plus une année de cohorte ni la base « pour 100 » comme un effectif ; mécanique de B1 retirée ; levier `effectif_cohorte_lu` | ciblée 220 verts |
| b670f26d | S6 : les places en 2e année disent l'autre voie et les passerelles ; levier `sante_places_voie_seule` | ciblée 120 verts |
| 1c6af795 | F-HSAN-02 : définition citée de L612-3, IV dans lire_fiche (non sélective, taux d'accès sous 100 %) ; levier `non_selective_sans_definition` | complète, seuls les 5 tests d'empreinte rouges |
| a54ed096 | empreintes : `src_v2_sha` **1f5a81990e68** (témoin d3d02d57d1fa sur 8f2b3dd8) | complète 4 576 verts |
| d8e66a31, 7bd31718 | preuves : vérificateur 5/3/3 -> 0/0/0 sur 75 tours ; 251 appels, 28 changent, 0 AUTRE ; archives hors lot 0 phrase changée | |
| fca7bdfd | BACKLOG : B47 corrigé, B49 à B55 | |

## Ce qui attend

- **Go de l'éclaireur** (plafond 0,70 USD, 14 tours) : `results/demo/2026-10-10-pass-las-eclaireur/jouer.py`, plan
  `pass_las_e`. La base du lot doit être celle du worktree (`ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite`,
  fichier 3b0cd297de49).
- (Fait le 10/10 : éclaireur, 0,907182 USD sous 1,20 ; correctifs le 12/10, section ci-dessus.)
- (Fait le 12/10 : rebanc, 2,637578 USD sous 4,20 ; correctifs du rebanc, section ci-dessus.)
- Puis la procédure de prod : **base neuve** (dossier neuf sur le volume,
  variable `ORIENTIA_BASE_C_PATH`), à écrire avant le go de prod.
- Limites connues : D4 a seulement (9 universités chiffrées, lien pour les autres) ; « pass culture » et formes proches
  exclues à la main de la lecture « PASS ».
