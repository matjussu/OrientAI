# Lot L4 de la couverture totale : formations spécifiques (rapport du 27/10/2026)

Ordre 2026-10-27-1555 (train P2). 0 USD, aucun banc. Branche `feat/couverture-l4-specifiques`, empilée sur
`feat/couverture-l3-licences-but`. Relecture L3 validée par Matteo (13655) recopiée dans ce lot. Conception :
`CONCEPTION-L4.md`. Règle 13 : chaque chiffre cite sa mesure.

## 0. En bref

- **Base L4** : 33 087 formations (L3 : 30 043) ; fichier a664df8297eb (corpus 8b4c63e7f491, passe 4) ; tous les contrôles bloquants verts ; les 41 073
  faits de la passe 1, les 40 812 de L3, les 37 160 de P1 et les 9 245 de la v2p inchangés (0 absent, 0 changé).
- **Recopie de 13655** (passe 0) : 67 fiches neuves par les mentions tranchées, CPGE littéraires et 258 doubles validés,
  121 doubles relus un par un (8 vraies doubles cachées, 113 licence plus autre chose), alias de suite LLCER, info-com et
  STAPS par parcours, métiers des 91 diplômes (82 retirés par R1).
- **Formations spécifiques** (passe 1) : 2 977 fiches entrées, dont 1 018 par un poste par type (DN MADE, DNA, écoles
  d'art, IEP, écoles d'ingénieurs) et 1 960 par leur spécialité rapprochée du RNCP de France compétences (intitulé égal,
  normé ; groupe NSF de la fiche RNCP). Tout est proposé à la relecture.
- **Ce qui reste dehors** : 459 fiches des types du lot sans fiche RNCP de même intitulé (titres pro 202, FCIL 102, CS 86,
  DEUST 55, DSP 14) et 394 « autres » (mise à niveau, CPES, DU, CMI, architecture...).
- **Trous dits** : aucune suite ni aucun métier pour les formations spécifiques ; aucune insertion exposée (sources
  ouvertes absentes, ou règle du diplôme unique d'école d'ingénieurs en relecture).
- **B181 réglé** : une ligne InserSup publiée en plusieurs lignes par secteur n'est plus jamais choisie au hasard.
- **« Droit et maths » (13655)** : aucune double licence Droit-Mathématiques dans Parcoursup 2025 (B229).

## 1. Ce que le lot change

| Endroit | Changement | Commit |
|---|---|---|
| relectures L3 | `mention_decidee.csv` et `src/collect/mentions_decidees.py` (mentions tranchées), `principal_supplementaire.csv` (licence Sciences et technologies), `alias_mention_licence.csv` (alias de suite côté licence, lu par le fil), `doubles_licences.csv` (258 lignes), statuts des CPGE littéraires et des métiers ; scripts `classer_doubles_13655.py`, `recopier_relecture_13655.py` | 0bb398cc, 8506e3e8 |
| insertion | B181 : ligne InserSup à plusieurs lignes par secteur non disponible, avec sa raison (`insertion.py`, levier `lignes_par_secteur_ignorees`) ; école d'ingénieurs reliée au seul diplôme d'ingénieur de son établissement par une règle à part, proposée (`diplome_unique_ecole_ingenieur`, contrôle T-INGENIEUR-UNIQUE) | c7ce5cbd, 6a6c7750 |
| types | T15 à T25 : efts, deust, dn_made, dna, ecole_art, bpjeps, dejeps, fcil, iep, dsp ; posés sur les seules fiches du lot (`TYPES_L4`) | 0c2d8bbc, 787c57dd |
| inclusion | mode « specifique » (lignes B04 à B06 : écoles d'ingénieurs, EFTS, « Autre formation ») ; `specifiques_nsf.csv` écrite par `table_specifiques.py` ; `src/collect/specifiques.py` (type et spécialité, une seule définition) | 0c2d8bbc |
| rangement | règle `domaine_specifique` (`graphe_domaines.py`), statut de la ligne de la table | 0c2d8bbc |
| contrôles | lot L4 au registre (`l4_perimetre.csv` par `ecrire_listes_l4.py`, témoin `l4_mauvais_domaine`) ; liste L4 jointe au lot éco | 0c2d8bbc |
| métiers | table du lot 4 régénérée sur la base L4 : 4 lignes proposées (BUT Carrières sociales) | 8ee40bf8 |
| chaînes | `chaines/*_chaine.json` (droit, travail social, écoles d'art, IEP), 18 règles citées par extraction de leurs bruts | 8b3854b2 |

## 2. Témoins

| Mesure | Résultat |
|---|---|
| Corpus rejoué (A, B, B2) | témoin du code d'avant (copie jetable de 0bb398cc) : A et B à l'octet de L3 (5a0b20469a0d, 0b445351a7fe) ; B du lot : B181 change 31 fiches (BUT Carrières sociales, champ insertion seul), les lignes d'inclusion ajoutent 1 646 fiches d'apprentissage, 0 retirée ; la règle du diplôme unique renomme le rattachement de 140 fiches |
| Passe 0, faits (attendu écrit avant, `attendus_derive_l4.json`) | contre L3 40 812 -> 40 856, 0 absent, 0 changé ; P1 et v2p idem ; référence +44 |
| Passe 1 | contre la passe 0 40 856 -> 41 073, 0 absent, 0 changé ; L3, P1, v2p idem ; référence +217 ; aucune fiche d'avant ne change de type ni de domaine |
| Passe 4 (affichage des CPGE littéraires validé en 13655 : groupes NSF 130, 120, 126) | 0 fait neuf, absent ni changé ; `diff_bases.py` : les 3 liens d'affichage et la ligne `entrees` de `meta`, rien d'autre |
| Passe 3 (tables alignées : doubles neufs, statut des CPGE littéraires) | contre la passe 2 41 077 -> 41 077, 0 neuf, 0 absent, 0 changé ; seule la ligne `entrees` de `meta` diffère (`diff_bases.py`) |
| Passe 2 | contre la passe 1 41 073 -> 41 077, 0 absent, 0 changé ; contre L3, P1 et la v2p idem ; référence +4 ; base finale acceptée (3,4 Go de pic, 6 min) |
| Témoin rouge `ORIENTIA_SABOTAGE_C=l4_mauvais_domaine` | un EFTS rangé en éco-gestion : construction refusée, T-L4-PERIMETRE (psup:23429), et les contrôles éco (`mesures/temoin_rouge_l4.txt`) |
| Rapprochements RNCP | 20 tirés au hasard (graine 20261027) et toutes les options relus à l'œil : tous justes |

## 3. Domaine des formations spécifiques

`relecture/2_specialites_rncp.csv`, `relecture/1_types_par_bloc.csv`. Les CS se répartissent en ingénieur 348, tourisme
et hôtellerie 188, vie 167, sport 105 ; les titres pro en éco-gestion 153, transport et logistique 119, informatique 39 ;
les DEUST en santé 89 ; l'EFTS en sciences humaines (450, groupe 332) ; le BPJEPS en sport (147).

## 4. Spécialité des écoles d'ingénieurs

`mesures/specialites_ingenieur.json` : 550 fiches ; un diplôme d'ingénieur Onisep à l'UAI 285 (sa spécialité), plusieurs
94 (2 à 9, tous listés), aucun 120, bachelors 51. Rien n'est lu dans l'intitulé.

## 5. Complétude

`mesures/completude_l4.json` : S = 0 et M = 0 pour les 2 977 fiches (aucune n'est reliée à un diplôme qui porte suite ou
métiers, B225) ; I construit 140 (écoles d'ingénieurs, règle en relecture), exposé 0. Raisons d'insertion mesurées par
type : apprentissage absent des jeux utilisés (titres pro 406, CS 548, EFTS 207, DEUST 89...), aucune source par formation
(EFTS scolaire 243, DN MADE 320, DNA 57, IEP 46, écoles d'art 36...) ; écoles d'ingénieurs : établissement non identifié
121, plusieurs diplômes 52 et plus, bachelor.

## 6. Test d'accès

`mesures/ACCES-l4.md` (spécification `spec_acces_l4.json`, clé `types_neufs`, joué sous `unshare -rn` sur la passe 0 puis
la passe 1) : 83 cas, 36 verts, 12 rouges, 35 « pré-existants ». Lecture : les « pré-existants » sont pour la plupart des
cas sans fiche avant le lot (le moteur les compte rouges des deux côtés) ; ce sont des rouges du lot.
- Verts : recherche par nom complet et fiche de chaque type ; IEP par `trouver_formation`.
- Rouges et causes : filtres par domaine (rangements proposés, levés par la relecture, B222) ; domaines tourisme,
  transport, sécurité refusés par le schéma de `src/v2` (B221) ; sigles (B227) ; « Sciences Po » noyé parmi les
  « Portail Sciences... » et le titre pro de logistique parmi 119 (B227) ; filtre `cs` sans CS neuf (B225) ; métiers
  « pas encore relié » (B225) ; « droit et maths » (B229).

## 7. Livrables

| Livrable | Où |
|---|---|
| Types neufs, test d'accès par type, rangement par la mécanique L0 | sections 1, 3 et 6 |
| Spécialité des écoles d'ingénieurs, source officielle mesurée | section 4 |
| Chaînes de procédure (sources officielles citées) | `chaines/`, B220 |
| Complétude et trous par type | section 5 |
| Base construite, contrôles verts, témoin rouge, dérive par le geste nommé, faits antérieurs inchangés | sections 0 et 2, `attendus_derive_l4.json` |
| Relecture groupée et questions de recette | `RELECTURE-l4.md`, `QUESTIONS-recette-p1-l4.md` |
| Recopie de la relecture L3 (13655) | section 1 |
| BACKLOG | B220 à B229 |

## 8. Écarts de ma main

- **Un contrôle masqué par mon filtre** : à la première construction de la passe 1, T-COHERENCE rougissait (écoles
  d'ingénieurs reliées au diplôme de leur école sans égalité d'intitulés) et je ne l'ai pas vu : la ligne « CONTRÔLE
  BLOQUANT » était collée à la fin d'une ligne « alarme : ... » sans retour à la ligne, et je lisais le journal par
  `grep -v "^alarme"`. Vu à la construction suivante, réglé par une règle à part (section 1). Depuis, les refus sont lus
  par `grep -o "CONTRÔLE BLOQUANT ..."`, sans exclusion. La passe 0 n'est pas touchée (code de sortie 0).
- **Affichage des CPGE littéraires oublié à la recopie de 13655** : j'avais validé leur règle de rangement, pas l'affichage de
  leurs groupes NSF (sous-domaines 12 et 13 encore proposés) ; vu par `test_domaines` (136 CPGE sans bloc), réglé en passe 4
  par trois lignes de groupe.
- **Retypage des fiches d'avant** : la première passe 1 retypait 13 fiches déjà en base (FCIL de secrétariat médical...)
  et leur faisait perdre leur rangement validé (T-PRINCIPAL). Les types neufs sont désormais réservés aux fiches du lot ;
  les 13 sont dans la relecture (section 6).
- **Disque** : C: est descendu à 11 Go à 18h40 (suite de Claudette 2 et mes copies de témoin) ; constructions suspendues
  jusqu'au signal de Jarvis (18 Go), mes copies jetables retirées (1,5 Go).
- **Tests qui lisent la base** (ignorés en CI) : `test_lot_insertion::test_d1_masters_sans_ligne_portent_leur_cause_mesuree`
  attend les comptes des masters de la v2p (142) et rougit sur la base L3 (1 590), avant ce lot ; `test_couverture_lot4::test_c5_*`
  et tout test qui ouvre la base L4 par `src/v2` rougissent sur les types neufs (B221).

## 9. Tests

Joués un par un en local sur la base L4 du worktree (a664df8297eb), basetemp dans le scratchpad, vidé après chacun ; suite
complète par la CI de la PR (la plupart des tests qui lisent la base y sont ignorés, base absente).
- Verts : `test_inclusion_l0`, `test_controles_domaine`, `test_acces_couverture`, `test_prompt_inclusion`,
  `test_derive_couverture`, `test_decisions_13521`, `test_etape_b1`, `test_build_voie_pre_bac_corpus`, `test_narrative_query`,
  `test_pass_las_base`, `test_etape_c` (57), `test_domaines` (30), `test_socle_debouches` (29), `test_chaines_l4` (neuf, 3).
- Attendus mis à jour, chacun avec sa mesure (commits 8ee40bf8, f4e8f0fa, cd575a84, et suivants) : écarts avec `src/v2` lus
  dans `TYPES_L4`, falsification sur un type qui n'existe nulle part ; lot L4 au registre ; filières d'inclusion ; table du
  lot 4 (72 lignes 13655, 4 parcours proposés) ; second principal lu dans `principal_supplementaire.csv` ; garantie de
  métier des CS bornée aux 82 d'avant, et aucun CS du lot relié sans relecture ; secondes mentions valides (215, par
  relecteur) ; doubles (380) ; fiches sans bloc = lignes proposées de L3 et L4 ; liens cachés (+140 écoles d'ingénieurs) ;
  mentions relues (+91) et métiers lisibles (+315, les 1 398 d'avant présents).
- Rouges restants, aucun du code du lot :
  - **B221**, base L4 illisible par `src/v2` (types neufs) : 23 erreurs et 3 échecs de `test_metiers`, `test_couverture_b16_b17`
    (4 recherches de CS), `test_couverture_lot4::test_c5_*`, `test_eco_gestion_lot1` (7 erreurs, déjà sur la base L3 pour B180) ;
  - d'avant ce lot : `test_couverture_lots12::test_double_llcer_hors_annexe_reste_en_alarme` (B219),
    `test_lot_insertion::test_d1_masters_sans_ligne_portent_leur_cause_mesuree` (comptes de la v2p, rouge sur la base L3).
