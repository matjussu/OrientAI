# REPRISE APRÈS /clear (07/10, ~18h50 Paris) : LIRE CETTE SECTION D'ABORD

Ordre 2026-10-07-1611. Branche `feat/couverture-lots-1-2` (worktree `~/projets/OrientIA-wt-metiers`), pas de PR, rien en
prod. Matteo a validé l'**option B** (11791, relayé par Jarvis) : corriger hors ligne, par mécanisme (pas de prompt), les
défauts du rebanc LIÉS AU LOT ; vérifier par rejeu ; puis prod SANS nouveau banc payant, avec témoins réels info et santé
en prod. **Ni merge ni prod sans go de Matteo.** Matteo demande que je revérifie tout en repartant.

## Où on en est (dans l'ordre)

1. Relecture de Matteo recopiée (11782, 11784 : `docs/couverture/relecture_11784.py`, rejouable), base relue
   construite et installée : canonique `77ab04b31eb8`, fichier `fd46fb1a0ff4` (copie
   `~/projets/_orientai-ref/couverture-lots12/bases/base_lots12_77ab04b31eb8_relue.sqlite`).
2. Rebanc v2i payant joué (go 11787), 36 tours, 0,7609 USD : `results/demo/2026-10-07-couverture-rebanc/` (CRITERE.md
   commité avant, RAPPORT.md, archives, notation par deux juges + union). **Verdict de Jarvis (méthode 5 bis) :
   NON-RÉGRESSION NON TENUE**, 18 fautes de fait sur 14 tours contre 11 et 10 ; N3 à N6 tenus (0 réécriture, 9,2 s,
   0,0211 USD par tour). Mes erreurs de lecture sont listées en tête du RAPPORT. Preuves de Jarvis :
   `/tmp/claude-1000/-home-matteo-linux/5fe2a0ba-f1ba-4969-b2e4-c12ab6bb1261/scratchpad/verif-rebanc2/`.
3. Les 5 corrections (témoins : `tests/test_couverture_correctifs_rebanc.py`, rejeu du tour RÉEL du rebanc par la
   classe `Rejeu` de `docs/metiers/mesures/rejeu_banc_0710.py`, chercher_connaissance relu dans l'archive) :
   - **C1 FAIT** (rendu des `[[...]]` mal formés) : `vf.normaliser_crochets` appelé en tête de `rendre_citations_v06` ;
     un `[[a → b]]` garde le dernier identifiant connu, les autres formes gardent leurs identifiants connus, sinon rien.
     Levier `crochets_mal_formes_laisses` (vu rendre la chaîne exacte de P1 Q3.1). Témoins verts.
   - **C2 FAIT** (total des masters compatibles, P2 Q1.1 « 8 mentions ») : `V06_SUITES_COMPTE` (« 25 dans ma base ; les 8
     ci-dessous... ; les 25 sont dans l'outil suites »), levier existant `liste_complete`. 25 = base = arrêté (mesuré).
   - **C3 FAIT** (niveau, P1 Q9.1 « DE accessible avec un niveau bac + 3 ») : `V06_NIVEAU` dit « niveau d'accès au
     métier ... (niveau d'études pour exercer, pas pour entrer en formation) », `NIVEAU_METIER` dans les listes de
     licences ; témoin sur la sortie réelle de « infirmier ». Pas de levier (formulation, pas une garantie).
   - **C4 VÉRIFIÉ, pas de code** (PASS/LAS, P3 Q9.1) : la phrase vient de la fiche Onisep (« Quelques instituts
     proposent d'intégrer la 2e année du cursus après un PASS ou une LAS », juste : arrêté art. 19 III), généralisée
     par le modèle à « étudiants en PASS ou LAS » et attribuée à `legi-...-11` (art. 19 I-II : 2e semestre de la 1re
     année). Corpus pas mal découpé (art. 19 I-II en section 11, III-V en section 12). Backlog B12 (lot 6). À dire à Jarvis.
   - **C5 À FAIRE** (B11, P3 Q8.1 « et 13 autres ») : le libellé `NOM_NON_EXACT` dit « dont le nom contient ces mots »
     alors que la recherche passe par les synonymes ; et le compte « (et 13 autres) » ne tient pas (12 listés + 13 =
     25, le compte rendu est 17, lecture de Jarvis). Jarvis : à faire si c'est mécanique (libellé et compte exacts,
     témoin rouge sur P3 Q8.1 puis vert) ; si cela touche la recherche elle-même, backlog et le dire.
4. Reste : C5 ; empreintes (`src_v2_sha` change à chaque modification de `src/v2` : 5 tests d'empreinte rouges ATTENDUS
   jusqu'au relevé, sur `git archive` du commit) ; suite complète réseau coupé (`ip link set lo up`) ; vérificateurs ;
   PR en brouillon ; procédure de prod mise à jour (base relue finale `fd46fb1a0ff4`/`77ab04b31eb8`, témoins réels info
   et santé) ; REPRISE ; message à Jarvis. Les tests de sorties maths ont été mis à jour après le rebanc (commit
   « tests de sorties maths mis à jour après le rebanc »).

---

# État de l'ordre 2026-10-07-1611 (couverture info et santé, lots 1 et 2) au checkpoint du 07/10, 16h40 Paris

Note de reprise écrite avant un `/clear` demandé par Matteo (via Jarvis). Branche `feat/couverture-lots-1-2` (worktree
`~/projets/OrientIA-wt-metiers`), poussée ; PAS de PR ; rien en prod ; 0 USD.

## Décisions déjà prises (Jarvis, 07/10, sur la conception `CONCEPTION-lots-1-2.md`, commit f88491ce)

- Écart 67 contre 62 licences info rattachables : mon chiffre fait foi.
- **Masters info inclus dans le lot** (mêmes règles F1 que les masters maths ; alias ambigus listés, jamais au jugé). Si
  la relecture des alias s'alourdit : licences + santé d'abord, masters en second commit.
- Noeuds santé : `dn:diplome_etat:...`, `dn:certificat_capacite:...`, `dn:dts:...`, `dn:bts:...`.
- Témoin UAI : témoin seul ; les 69 fiches en écart vont en annexe de la liste de relecture, avec motif probable.
- Tout métier dont le lien au diplôme n'est pas évident pour un lycéen (ex. « assistant/e médical/e » par le D.E
  infirmier) : section « à trancher » de la liste.
- Sources de Jarvis (vérifiées) : `~/projets/_orientai-ref/sources-info-sante-2026-10-07/` (notes-sources.txt,
  notes-rncp-textes-reglementaires.txt, arrêté IDE 2026). À porter en table et notes : Idéo sous **ODbL** (attribution +
  partage à l'identique) ; infirmier réingénié (arrêté du 20/02/2026, RNCP42589 au 01/09/2026, remplace RNCP39923 : dire
  dans la table si FOR.2378 pointe encore l'ancienne fiche) ; audioprothésiste expire 31/12/2026 ; BTS diététique et
  biologie médicale réformés en 2027 ; grade de licence NON vérifié pour ergo, psychomot, manip radio, orthoptie : ne pas
  l'écrire ; insertion santé : « non applicable, pas de dispositif officiel » ; BTS SIO non renommé (corriger au backlog
  lot 4 l'hypothèse SIO -> SNO de l'état des lieux) ; ROME v3/v4 jamais joints par code sans table de passage ; SCEI pour
  le lot 7.

## Fait (code, non encore dans une PR)

1. **Lot 1** (`src/collect/graphe_fil_maths.py`) : `CLES_PERIMETRE = (dom:aff:maths, dom:aff:info)` pour licences ET
   masters ; contrôle T-FIL-PERIMETRE sur `cle IN ('maths','info')` et ne compte plus que les liens vers `dn:licence:` /
   `dn:master:` ; T-FIL-NIVEAU accepte les liens santé (règle `correspondance_for_sante_2026`, types santé des deux côtés).
2. **Étapes restreintes aux maths** (`graphe_metiers.Metiers.construire`) : `etapes(self.mentions((CLE_AFFICHAGE,)))`.
   Mesuré : sans ça, les 300 masters info atteignaient enseignant-chercheur par « doctorat en mathématiques » et les
   licences Droit/Lettres le CAPES de maths. Avec : `etape_lue` et les liens d'étape identiques à la prod (26 liens).
3. **Lot 2** : table `data/reference/metiers/correspondance_for_sante.csv` extraite par `src/collect/correspondance_sante.py`
   (règle : même type de diplôme, mêmes mots une fois le type retiré, une seule FOR ; `--verifier` ; garde la relecture) :
   14 filières, 14 FOR, 640 fiches, statut `propose`. `graphe_metiers` : `ReferencesMetiers.sante`, `Metiers.sante()`
   (noeuds + `releve_de`), jointure par la FOR de la table dans `mention_vers_metiers`, `statut_lien_mention` rabat à
   `propose` si la ligne n'est pas `valide`, contrôle **T-SANTE-RELEVE** et son levier `metier_sante_autre_diplome`
   (vu rougir sur son seul contrôle) ; règle déclarée dans `data/reference/debouches/regles.csv`.
4. **Alias MIAGE** (`alias_mention_metier.csv`, FOR.10998, `propose`, à relire) : même cas que MIASHS.
5. **Outil `metiers`** (`src/v2/metiers.py`) : `NIVEAUX_SANTE`, `niveau_lisible`, `_sante_demandee` (un diplôme de santé
   se demande par son libellé exact) ; tête « Diplôme d'État d'infirmier : » ; « formations de ce diplôme ».
6. **Base construite** : canonique `8403a226d37b`, fichier `e9bac15950bd`, installée dans
   `data/processed/base_etape_c.sqlite` du worktree (la copie de prod c44cb994d85e reste dans
   `~/projets/_orientai-ref/metiers/audit-2026-10-06/base_prod_c44cb994d85e.sqlite`). Copies et mesures :
   `~/projets/_orientai-ref/couverture-lots12/` (bases, base relue simulée `4e615e08b4e9`, sorties c1/c5).
   Construire : `PYTHONPATH=. python -m src.collect.base_etape_c --sortie <dossier> --sans-copie-resultats` (58 s ; une
   à la fois). Témoin : le code d'avant redonne `4d0624541bda` (canonique de prod).

7. **Validation d'une règle bornée à son périmètre de relecture** (reprise du 07/10, 16h50, validé par Jarvis) :
   `regles_relues_fil.csv` porte une colonne `perimetre` (`maths` pour les deux lignes de 11360) ; hors de lui, un lien
   reste `propose` (`graphe_fil_maths.statut_relu`, lu par la construction ET par T-FIL-RELUE ; levier
   `fil_relu_hors_perimetre`). Mesuré sur 8403a226d37b : 281 insertions de masters info et 10 secondes mentions info
   étaient `valide, Matteo (11360)` sans relecture, dont 6 du motif que 11360 a rejeté (Paris-Saclay 28852, 28912,
   28930 : mention composée de l'annexe p. 16 et p. 42 + mentions simples). Témoin : T-FIL-RELUE rouge sur 8403, vert
   sur la corrigée, rouge sous le levier. **Base installée : canonique `fd3bd2fd7032`, fichier `af297a02e230`**
   (copie `~/projets/_orientai-ref/couverture-lots12/bases/base_lots12_fd3bd2fd7032.sqlite`).
   Audit des statuts hérités (demande Jarvis) : `docs/couverture/mesures/audit_valides_neufs.py` et
   `audit_vues_exposees.py`, sortie dans `_orientai-ref/couverture-lots12/mesures/audit_statuts_herites_fd3bd2fd7032.txt` :
   1 seul valide neuf (alias MIASHS sur Droit-Informatique, table d'alias relue en entière) ; metier_lu, etape_lue,
   insertion_lue, rangement_lu +0 ; fait_metier_lu +119 non atteignables par l'outil (table des noms sur metier_lu).

## Mesures (scripts : `docs/couverture/mesures/`, c1/c5 de Jarvis paramétrés par `COUV_BASE`, `COUV_OUT`)

| | Ancienne (prod) | Construite (propose invisibles) | Relecture simulée |
|---|---|---|---|
| maths, complètes / >= 1 métier | 25,1 % / 62,3 % | identique | identique |
| info | 0,8 % / 3,0 % | 2,2 % / 9,0 % (licences par les masters maths compatibles) | 23,7 % / 32,5 % |
| santé | 0 % / 0 % | 0 % / 0 % | 38,6 % / 44,4 % (IFSI 344/344, diplômes 185/185, BTS 111/111 ; PASS/LAS hors lot) |

Info relu, reste : masters 39 sans métier (MIAGE avant l'alias ; à remesurer après l'alias), BTS/BUT/titres (hors lot).
Outil `metiers` sur les appels du banc du 07/10, nouveau code, ancienne base contre nouvelle (`diff_sorties_metiers_bases.py`) :
82 appels identiques, 28 lignes changées, **toutes expliquées** (22 lignes de licences compatibles et 6 de « mentions
proches » : nouvelles mentions de licence des doubles info) ; effet du code seul : le message d'erreur d'une mention
invalide (« ... ou le diplôme de santé »), 4 appels MPSI.

## Couverture c5 sur fd3bd2fd7032 (reprise 07/10, après la borne et l'alias MIAGE)

Relecture simulée versionnée : `docs/couverture/mesures/simuler_relecture.py` ; copies dans
`_orientai-ref/couverture-lots12/bases/base_lots12_fd3b_relue*.sqlite` ; sorties `mesures/couverture_c1_c5/out_fd3b_*`.

| complètes / >= 1 métier | construite | relue (métiers et santé) | relue + règles du fil (insertion, secondes mentions) |
|---|---|---|---|
| maths | 25,1 % / 62,3 % | identique | identique |
| info | 2,2 % / 8,9 % | 2,2 % / 36,0 % | 26,9 % / 36,0 % |
| santé | 0 % / 0 % | 38,6 % / 44,4 % | identique |

Info : masters 319 sur 319 avec au moins un métier une fois relus (39 sans métier au checkpoint : alias MIAGE) ; licences
60 sur 60 avec suite et métier ; doubles 21 sur 22 (LLCER en alarme). Les masters info ne sont complets (insertion) qu'avec
la règle 11.5 relue pour l'info : 9, puis 284. Le « 23,7 % » du checkpoint comptait des insertions passées valides sans
relecture. Santé : IFSI 344/344, diplômes 185/185, BTS 111/111 avec un métier ; PASS/LAS hors lot.

## Tests sur fd3bd2fd7032 (reprise 07/10, 17h)

Suite complète réseau coupé : 4264 réussis, 54 ignorés, 8 échecs, dont 4 `test_fumee_v2` qui sont un artefact de
l'instrument (`unshare -rn` laisse `lo` éteint ; verts avec `ip link set lo up`) et 4 d'empreinte (`src_v2_sha`
2b9ee606f116, base af297a02e230 : point 6). Recomptés et expliqués : secondes mentions lues 36 (inchangé, les 10 info
sont propose), insertions 172 valides + 281 propose non rendues, liens cachés 34 + 640 santé à part, 1362 identifiants
(+269 c-, +119 f-, 0 collision, ids de prod stables).

## En cours au checkpoint

Suite de tests sur la NOUVELLE base (`METIERS_BASE=$PWD/data/processed/base_etape_c.sqlite`) : 5 échecs, tous des
comptes mesurés sur l'ancienne base, à recompter et expliquer (pas à remplacer à l'aveugle) :
- `test_fil_maths.py::test_vue_cache_les_liens_rejetes...` : `seconde_mention_double_licence` dans `lien_lu` 36 -> 46 ;
- `test_fil_maths.py::test_insertion_des_masters_rendue...` : masters avec `paysage_mention_master` valide 172 -> 453
  (masters info rattachés à leur insertion par la règle validée 11360 : à vérifier que c'est voulu) ;
- `test_socle_debouches.py::test_vue_ne_rend_aucun_lien_a_relire` : liens cachés 34 -> 674 (640 santé `propose` + ...) ;
- `test_metiers_v06_prototype.py::test_identifiants_distincts_et_stables` : 974 -> 1374 enregistrements (nouvelles
  compatibilités `c-` des licences des doubles, liens `m-` santé et info) ; vérifier toujours 0 collision ;
- `test_metiers.py::test_api_v2h...` et les tests d'empreinte : `src_v2_sha` à recalculer à la fin (et `ATTENDU`,
  `empreintes_attendues.json` : nouveau code ET nouvelle base `e9bac15950bd` / `8403a226d37b`).
Déjà mis à jour : `test_metiers.py` (cible du nouveau levier, alias MIAGE `propose`).

## Avancement au soir du 07/10

Points 1 à 8 faits (commits de la branche) : tests recomptés, `tests/test_couverture_lots12.py`, c5 remesuré, notes de
sources, `RELECTURE-lots-1-2.md`, vérificateurs, empreintes (`src_v2_sha 2b9ee606f116`, base `cfac10e24afa`
provisoire), `PROCEDURE-prod-lots-1-2.md`, `BACKLOG.md`, REPRISE. Reste : order-done ; puis, après la réponse de Matteo,
recopie de sa relecture (script nommant son message), reconstruction, empreintes, PR.

## Reste à faire (ordre de l'ordre)

1. Finir les tests ci-dessus ; ajouter `tests/test_couverture_lots12.py` : témoins + (IFSI vers infirmier/ère, BTS
   diététique vers diététicien/ne, licence Informatique vers développeur/euse, après relecture simulée sur copie) et −
   (licence Droit simple non rattachée à INFORMATIQUE, LAS info non rattachée, FOR.6592 jointe à rien, LLCER `psup:24026`
   en alarme, aucune étape depuis un noeud info) ; règle de la table (manipulateur/trice oui, IBODE et IPA non).
2. Remesurer c5 après l'alias MIAGE ; vérifier le 453 des insertions de masters.
3. Notes de sources dans la table (colonne `note`) : sources de Jarvis (section ci-dessus).
4. **Liste de relecture pour Matteo** (point 4) : par diplôme, métiers proposés, FOR/MET + lien Onisep, lisible, courte ;
   sections « à trancher » (assistant/e médical/e...) et annexe des 69 fiches UAI ; alias MIAGE ; 5 mentions de doubles
   sans FOR (Droit-Info, Éco-Maths, Info-SV, MPSI, MSV).
5. `couverture.py --verifier`, `metiers_fiches --verifier`, `correspondance_sante --verifier`.
6. Empreintes (`src_v2_sha`, base) ; suite complète verte réseau coupé.
7. Procédure de prod (nouvelle base sur le volume dans un dossier NEUF, variable `ORIENTIA_BASE_C_PATH`, code ; retour
   arrière : variable vers `base_c_20261005_metiers` ET revert ; Railway retire l'ancien déploiement) ; rien sans go.
8. Backlog et REPRISE avec mesures, dont lots 3 à 8 de l'état des lieux et la correction SIO.
9. order-done à Jarvis.

## Pièges connus

- Ne jamais construire deux bases en parallèle (mémoire). Construire hors de l'arbre (`--sortie`), installer ensuite.
- `formations_etape_b2.json` du worktree est un LIEN vers le dépôt principal : le lire seulement.
- Le lexique des métiers (F2) ne lit que `metier_lu` : rien ne change avant la relecture de Matteo.
- Les étapes relues sont celles du fil MATHS : ne jamais les étendre implicitement.
- Le relecteur doit valider deux fichiers pour un diplôme de santé : la ligne de `correspondance_for_sante.csv` ET la ligne
  de `relecture_mentions.csv` de son noeud (sinon les liens restent `propose`).
