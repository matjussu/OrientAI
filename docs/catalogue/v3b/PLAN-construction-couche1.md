# V3b couche 1 : plan de construction (18/11/2026, rien n'est codé)

Ordre 2026-11-16-1340, demande de Jarvis du 18/11. Claudette 2. S'appuie sur `CONCEPTION-couche-1.md` (décisions D1 à
D9) et sur les tables relues (`RELECTURE-tables-couche1.md`). Les numéros de ligne cités sont ceux d'`origin/main`
6f0c6b1a ; ils bougeront avec #341.

## 0. Préalables (aucun commit avant)

| Préalable | État le 18/11 | Pourquoi il bloque |
|---|---|---|
| Fusion de #341 (Claudette 1, moteur) | ouverte, tête e38961b5 | elle touche `src/v2/outils.py` (+584 -54), `comparer`, `suites`, la ligne alternance, `format_d.py` : les mêmes fonctions que les commits C3 à C5 |
| PR B de Claudette 1 (base : `communes.py`, `alternance.py`, `session_catalogue.py`) | pas commencée | même construction de base (`base_etape_c.py`) ; C2 se branche après elle, ou les deux se rebasent : à arbitrer par Jarvis |
| Rapport du relecteur indépendant sur les tables | lancé par Jarvis | une ligne divergente passe en « non départagé » : les tables gelées en C1 sont celles d'après sa comparaison |
| B523 : InserSup à la portée de l'école certificatrice (60 lignes) | posée à Matteo | décide si C1 gèle ces lignes et si C3 les affiche |

Branche `feat/v3b-couche1` depuis `origin/main` après #341 (jamais la `main` locale, périmée). Commits étroits, un par
étape, chacun vert sur la suite complète passée fichier par fichier (méthode de Claudette 1 du 18/11, garde mémoire),
sous le verrou `/tmp/clairiere-lourd.lock`.

## 1. Ordre des commits

**C1, données gelées (aucun code moteur, aucune base).** Un script `docs/catalogue/v3b/tables/geler.py` écrit dans
`data/reference/` ce que la construction lira, pour qu'elle ne dépende plus des bruts hors dépôt :
- `v3b_actions.json` : les 342 lignes (338 actions) retenues, avec ce que dit chaque source, déjà lu : type RNCP et date de
  fin, intitulés Onisep et RNCP, sigle, porte d'entrée (`L1`, `L2`, `L3`, `M1`, `M2` depuis niveau de sortie moins
  durée), durée, prix (total, fourchette, année du tarif, texte source), certificateurs ;
- `v3b_insersup.json` : pour chaque ligne retenue de `v3b_rattachements.csv`, les trois parts à 12 mois (emploi salarié en
  France, poursuite, autre situation), l'effectif, la promotion, le salaire médian et sa promotion, depuis l'export du
  18/11 ;
- les trois tables relues restent la seule source du rattachement, du tiers et des places.
Le manifeste des bruts (sha256 de l'export Onisep, du RNCP, d'InserSup, du PDF) est écrit dans le même fichier. Tests :
forme, et un test de falsification par invariant (un « par an » partiel jamais pris pour annuel, une date de fin toujours
présente, trois parts qui font 100).

**C2, base (dépend de la PR B ou de son arbitrage).** Module `src/collect/ecoles_v3b.py`, sur le modèle de
`sites_universite.py` (lot Dauphine), branché dans `base_etape_c.py` comme lui (construction l. 1435, sources l. 1453,
entrées du manifeste l. 1479, contrôles l. 1550) :
- **enrichissement** des fiches Parcoursup rattachées (`rattache_nomme`, `rattache_probable`) : champs neufs, jamais une
  fiche à deux diplômes ; « valeur seule » pour les couples non départagés dont tous les diplômes ont le même type
  (aucun aujourd'hui, la règle reste) ;
- **fiches neuves** en espace `univ`, nature `ecole`, une par porte d'entrée (D8) : les 144 entrées en cours d'études,
  les 10 lignes `aucune_fiche` ; identifiant `univ:e` + 10 caractères de sha1(`AF|RNCP|porte`) ; jamais pour une ligne
  `hors_base`, `meme_action` ou `non_departage` ;
- **noms de recherche** (alias, comme `SiteUniversite._alias`) : intitulé Onisep, titre RNCP, sigle, nom de la banque
  d'épreuves (`lib_comp_voe_ins`) : c'est ce qui rend « bachelor ESSEC », « concours Sésame », « PGE ESSEC » trouvables
  (B517) ;
- **champs neufs** dans `data/reference/champs_etape_c.csv` : valeur du diplôme (phrase D3 ou « même valeur qu'une
  licence / qu'un master »), mot officiel et date de fin (D2, partie « si l'élève le demande »), prix total, prix moyen
  par an (arrondi D7), fourchette, places 2026 par porte (avec la page du PDF et la portée « programme, école »), délivré
  par (table des tiers, verdict `autre_ecole` seulement), devenir des diplômés (trois parts) et salaire avec sa promotion.
  Une seule définition par champ : la phrase propre à la fiche vit dans la valeur (sonde du 18/11) ;
- **contrôles** dans `controler()` (section 2) ; base construite au premier plan sous `flock -n`, diff table par table
  contre la base servie (`docs/v2/mesures/diff_bases.py`), base à blanc supprimée après son diff.

**C3, moteur (dépend de #341).** `src/v2/outils.py` :
- `chercher_formations` (l. 1302) : jointure des fiches `univ` de nature `ecole` aux portes `L1` et `L3`, filtre `statut`
  respecté pour elles (l. 1416 écarte aujourd'hui tout `univ` sur `prive`), bloc propre « Formations d'écoles hors
  Parcoursup » (l. 1450) avec le libellé « selon l'Onisep et le RNCP » ; bloc D4 « même valeur qu'une licence » sous une
  recherche de licences, jamais mêlé ;
- `chercher_masters` (l. 1677) : bloc D4 « même valeur qu'un master », portes bac+3 et bac+4 seulement ;
- `_bornes_ensemble` (l. 1500) : prix moyen par an et salaire médian avec sa promotion, hors bornage national ;
- `lire_fiche` (l. 2019) et `ESSENTIEL` (l. 56) : valeur du diplôme, prix, places par porte dans l'essentiel ;
- `comparer` (l. 2368) : prix et places par porte au lieu de « sans objet » ;
- `GRADE_PAR_LIBELLE` (l. 588) : inchangé (la liste des licences ne change pas, D4).

**C4, API du panneau.** `src/api/fiches.py` : plateforme propre à la nature `ecole` (pas « universite ») et raisons
d'absence propres (la raison `RAISON_UNIV`, l. 35, dit « propre à l'université » : faux pour une école), champs neufs
exposés au front.

**C5, harnais du test d'accès.** `src/eval/couverture/acces.py` : motif d'identifiant `univ:` (`MOTIF_ID`), cases
`doit_contenir` et `ne_doit_pas_contenir` (B512). Puis test d'accès « après » sur la base de C2, cases rouges bloquantes.

**C6, empreintes et version.** `src_v2_sha`, empreinte de la base, `docs/prod/empreintes_attendues.json`, et la version
servie (v2w ou suivante) : selon la procédure de prod en vigueur, avec Jarvis.

**Front, PR à part dans `OrientAI_Platform`**, après C4 : rubrique « Ce que vaut le diplôme », prix moyen par an, places
par porte, libellé de plateforme pour une école hors Parcoursup. Sans elle, le panneau n'affiche rien de neuf ; le
moteur, lui, sert déjà le texte au modèle.

## 2. Contrôles et leviers (bloquants à la construction ou à la suite)

| Contrôle | Où | Levier `ORIENTIA_SABOTAGE_C` (base) ou du moteur | Témoin positif d'abord |
|---|---|---|---|
| T-V3B-RECO : valeur du diplôme depuis un code RNCP de l'export daté, type visé ou grade, date de fin | C2 | `reco_sans_rncp` | une valeur posée sans code doit rougir |
| T-V3B-ECHEANCE (D2) : date en base, jamais hors de la partie « si l'élève le demande » | C2, C3 | `echeance_affichee` | la date sortie dans une autre ligne doit rougir |
| T-V3B-RATTACHE : seulement depuis la table relue ; une fiche, un diplôme | C2 | `rattache_par_lieu` | le rattachement par lieu et niveau (Orléans, Tours) doit rougir |
| T-V3B-DOUBLON : aucune fiche neuve au lieu, diplôme et porte d'une fiche enrichie ; aucune pour `hors_base` ni `meme_action` | C2 | `doublon_neuve` | une fiche neuve Ferrandi doit rougir |
| T-V3B-MOTS : jamais « reconnue par l'État », « école reconnue » dans une sortie d'outil | C3 | `mot_reconnue` | |
| T-V3B-PRIX : moyenne = total / durée, arrondi D7 ; « par an » partiel jamais annuel ; total illisible écarté | C1, C2 | `prix_incoherent_garde` | EST Troyes (B510) doit rougir |
| T-V3B-PLACES : chaque nombre cite sa ligne (annexe, page) et l'école de la ligne est celle de la fiche (table des écoles) ; jamais prêté à un lieu partenaire (D5) | C2 | `places_autre_ecole` | Sports Management School avec les places de l'EDC doit rougir |
| T-V3B-TIERS : « délivré par » seulement depuis la table relue, verdict `autre_ecole` | C2 | `tiers_par_siren` | |
| T-V3B-EMPLOI : trois parts qui font 100, jamais le taux brut seul ; aucun taux non salarié après 2022 ; salaire avec sa promotion ; portée selon B523 | C1, C2, C3 | `taux_brut_seul` | |
| T-V3B-BLOC (D4) : liste des licences et des masters identique avant et après ; bloc à part, grades seuls, master aux portes bac+3 et bac+4 ; prix ou « à lire sur la fiche » | C3 | `bloc_melange`, `bloc_sans_grade`, `bloc_master_porte` | témoins d'absence du test d'accès (maths à Clermont, maths dans le Puy-de-Dôme) |
| Témoin canonique : sans les tables de V3b, la base est celle d'avant à l'octet | C2 | construction à blanc | |
| Test d'accès après : 23 cas, cases rouges bloquantes | C5 | jointure `ecole` éteinte, bloc sans diplôme d'école | doit rougir sur la base d'avant |

## 3. Recette, après la construction

1. Test d'accès après (C5).
2. Relecture indépendante de l'affichage : un agent qui n'a pas construit lit 30 sorties tirées au hasard.
3. Revue de 20 fiches par Matteo au format message (tirage stratifié, graine écrite).
4. Banc après des 10 questions, sur go : reste 2,95 USD sur les 3,50 de D9 ; mêmes conditions que l'avant (`REGLE.md`).
5. Prod sur go de Matteo, base et moteur ensemble ; front ensuite ou avec ; QG mis à jour.

## 4. Hors de ce plan

B522 (vœux Parcoursup des écoles de cuisine jamais chargés : lot de base), B520 (visés sans code RNCP), les
recouvrements avec le lot « après prépa » de Claudette 1 (chaîne ECG vers les programmes grande école : la couche 1
fournit les fiches et les places par banque, Claudette 1 câble `suites`, arbitrage de Jarvis du 18/11).
