# Domaines, marche M2 (affichage) : plan court

Ordre 2026-10-03-1255. Statut : PLAN, à relire par Jarvis puis Matteo ; rien n'est codé. M1 en prod depuis le
03/10 à 15h04 (base 76d1a9dd51df). Mesures du 03/10 sur cette base, par `regles_a_valider.py` (liste extraite par
script, `regles_a_valider.csv`).

## 1. Validation par règle

### 1.1 Le mécanisme

- **L'unité de validation est la ligne de référence**, pas le lien. Une ligne vit dans un fichier versionné de
  `data/reference/domaines/` et produit tous les liens de sa règle :
  - `regles_par_type.csv` : une ligne par type et motif d'intitulé ;
  - `bts_nsf.csv` (nouveau) : une ligne par spécialité de BTS, qui matérialise le groupe NSF lu dans le MEFSTAT11 ;
    aujourd'hui calculé dans le code, il devient relisible ;
  - `alias_mention.csv`, `doubles_licences.csv` (validable par lot : « 45 par script », « 13 à la lecture ») ;
  - `secondaires_table_a.csv` et `affiche_comme.csv` (gagnent les colonnes `statut`, `relu_par`, `relu_le`) ;
  - `affichage.csv` : les 11 libellés (P12, section 2).
- **Matteo valide une règle** : sa ligne passe `valide` avec `relu_par` « Matteo (n° du message) » et `relu_le`.
  La construction recopie statut, relecteur et date sur chaque lien de la règle ; la colonne `preuve` du lien garde la
  clé de la ligne. On retrouve donc, pour n'importe quel lien affiché, la règle, le relecteur et la date (P6).
- **Contrôles** :
  - T-RELECTEUR (existant) : un lien `valide` sans relecteur échoue ;
  - T-REGLE-RELUE (nouveau) : un lien dont le statut diffère de celui de sa ligne de référence échoue ; sabotage :
    passer un lien `valide` sans toucher sa ligne.
- **Exception lien par lien** : un fichier `rangements_releves.csv`, sur le modèle de `liens_releves.csv`, pour rejeter
  ou corriger un cas précis sans toucher à la règle. Vide au départ.

### 1.2 Règles à valider (52, regroupées par ligne de référence)

**Mise à jour (03/10, demande de Jarvis) : la liste qui fait foi est `regles_a_valider.csv`**, générée par
`regles_a_valider.py` sur la base de la branche. Elle a 128 lignes : 84 règles de rangement, une ligne par règle et par
type, plus les 33 rattachements d'affichage et les 11 libellés effectivement appliqués. 2 629 liens à relire sur 2 026
formations.
- Chaque ligne de `regles_par_type.csv` a un identifiant unique, qui est la clé de preuve de ses liens. L'ancienne
  ligne « ecole_ingenieur » en cachait deux.
- Règles fines ajoutées : 8 pour les écoles (dont 2 doubles diplômes d'école à deux principaux) et une pour les
  formations data d'écoles de commerce, marquée « à trancher ».
- Colonnes `deja_valide_11298` (16 règles) et `reco_claudette`, tirées de `avis_regles.csv` ; une règle sans avis fait
  échouer le script.
- Le tableau ci-dessous est l'état d'avant cette mise à jour, gardé comme trace.

État de la base de prod : 2 026 formations ont au moins un rangement `propose` (2 636 liens). Les 13 règles du haut
couvrent 1 756 de ces 2 026 formations (86,7 %). Les cinq marquées (*) ont déjà été approuvées à l'oral par Matteo (« ce que tu me dis me
semble très bien », relayé par Jarvis) ; il faut le numéro de son message pour les tracer.

| Règle | Rôle | Effectif (formations) | Exemple | Rangée dans |
|---|---|---|---|---|
| BTS CIEL, groupe NSF 201 (*) | principal | 458 | psup:10053, BTS CIEL option A | Sciences de l'ingénieur |
| Table A I08 (cybersécurité) en secondaire | secondaire | 461 (BTS 458, masters 3) | psup:10053, BTS CIEL | Informatique |
| BTS SIO, groupe NSF 326 | principal | 416 | psup:10118, BTS SIO | Informatique |
| CPGE PCSI et TPC, NSF 111 (*) | principal | 143 | psup:10022, CPGE PCSI | Physique-chimie |
| CPGE MPSI, NSF 114 (*) | principal | 124 | psup:10021, CPGE MPSI | Maths |
| CPGE PTSI et TSI, NSF 200 (*) | principal | 115 | psup:10050, CPGE PTSI | Sciences de l'ingénieur |
| Raison d'inclusion I10 en secondaire | secondaire | 109 (licences 62, CPGE 41, titres pro 5, autre 1) | psup:11108, licence MIASHS | Informatique |
| « autre » par défaut, NSF 326 | principal | 90 | psup:32300, DSP parcs informatiques | Informatique |
| BTS biologie médicale et diététique, NSF 331 | principal | 74 | psup:10062, BTS biologie médicale | Santé |
| Table A M03 (mathématiques) en secondaire | secondaire | 64 (LAS 30, licences 10, PASS 10, masters 7, autre 5, CUPGE 2) | psup:26957 | Maths |
| Alias STAPS en secondaire (LAS, PASS) | secondaire | 56 | psup:26686 | Sport |
| CPGE BCPST, NSF 113 (*) | principal | 54 | psup:10045, CPGE BCPST | Sciences de la vie |
| Titres pro par défaut, NSF 326 | principal | 52 | psup_app:30020, développeur web | Informatique |
| Table A I10 en secondaire | secondaire | 50 (masters 23, LAS 21, PASS 6) | mm:1501284FV8F1, master MIASHS | Informatique |
| Doubles licences classées par script | principal | 45 | psup:11477, Mathématiques / Informatique | les deux mentions |
| CPGE MP2I, NSF 114 (*) | principal | 41 | psup:31677, CPGE MP2I | Maths (Informatique en secondaire) |
| Écoles d'ingénieurs par défaut | principal | 40 | psup:26467, bachelor | Informatique |
| BTS opticien-lunetier, NSF 331 | principal | 30 | psup:10270 | Santé |
| ... 34 autres règles, de 1 à 26 formations | | 164 (somme, une formation peut compter deux fois) | | `regles_a_valider.csv` |

À cela s'ajoutent les rattachements d'affichage (`affiche_comme.csv`, 59 lignes) et les 11 libellés (section 2). Les
rattachements déjà approuvés à l'oral (*) : MIASHS en Maths, Sciences biomédicales et écoles vétérinaires en
Sciences de la vie.

### 1.3 Ce qui s'affiche tant qu'une règle n'est pas validée

P5 appliqué aux rangements : seuls les liens `exact_code` et `valide` atteignent l'élève. Une formation dont le
principal est encore `propose` garde l'affichage d'aujourd'hui (les 3 domaines K2, Informatique, Santé, Maths et
sciences) : aucune régression, et la validation peut se faire en plusieurs fois. Un secondaire non validé ne s'affiche
pas.

## 2. Libellés d'élève (P12), à relire mot pour mot

| Clé | Libellé proposé |
|---|---|
| info | Informatique |
| maths | Maths |
| physique_chimie | Physique-chimie |
| ingenieur | Sciences de l'ingénieur |
| vie | Sciences de la vie |
| sante | Santé |
| sport | Sport |
| eco_gestion | Économie et gestion |
| droit | Droit |
| lettres_com | Lettres, langues et communication |
| sciences_humaines | Sciences humaines |

Libellés à créer en M2, aussi soumis à Matteo :
- badge du secondaire dans la fiche : « Avec aussi : Informatique » (proposition) ;
- marque de double licence : « Double licence : Droit et Informatique » ;
- couloir des formations d'avant M2 sans domaine : « Domaine non précisé », existant, inchangé.

Contrôle T-LIBELLES (contrat P12) étendu aux domaines : un libellé affiché hors de `affichage.csv` relu, ou contenant un
mot de la liste de jargon, échoue ; la date de relecture de Matteo est dans le fichier.

## 3. Effet back (cerveau inchangé)

- `src/api/fiches.py` (`/v2/fiches`) et `src/api/forme.py` (trame `formations`, v1.3) : un bloc `domaines`.
  - `principaux` et `secondaires` : clé et libellé d'élève ;
  - `double_diplome` ;
  - seulement les liens `exact_code` et `valide` ; absent si le principal n'est pas validé.
  - Le champ `domaine` (5 valeurs) reste, pour les messages déjà stockés.
- `src/base_c/` : la lecture des rangements, par une vue `rangement_lu` qui applique le filtre de statut (comme
  `fait_expose`).
- Le cerveau ne change pas : `src/v2/` intact, `src_v2_sha` 54c2ee199c5c. Les outils du modèle ne lisent pas les
  domaines avant M3.
- Contrat du panneau amendé (trame v1.3, `/v2/fiches`), à faire valider.
- Preuve : les sorties des outils du cerveau restent identiques à l'octet (27 711). Les sorties de `/v2/fiches` et de la
  trame ne diffèrent que par le bloc `domaines` ajouté (diff par clé de sortie).

## 4. Effet front (OrientAI_Platform)

- `src/lib/panneau/domaines.ts` : le type `Domaine` passe aux 11 clés, et les 5 anciennes valeurs restent comprises.
  Les favoris stockent un instantané avec l'ancien `domaine` : il ne doit jamais devenir « non précisé ».
- `src/components/possibilites/commun.ts` : 11 teintes (jetons `dom-*` dans le thème, clair et sombre), contraste AA
  vérifié par verify-kit.
- `src/lib/panneau/frise.ts`, `FriseOrdi.tsx`, `FriseTelephone.tsx`, `MesPossibilites.tsx` : un couloir par domaine
  principal ; une double licence dans ses deux couloirs, comptée une fois dans « Tous » et les totaux (Q5) ; filtres
  jusqu'à 11 puces (défilement horizontal existant sur téléphone).
- `src/components/panneau/PanneauFiche.tsx` : badge du principal (deux pour une double licence), ligne des
  secondaires.
- `src/lib/panneau/poursuites.ts` : il propose aujourd'hui les poursuites « dans le même domaine affiché » (QUESTION 2).
- Estimation : back 1 jour, front 1,5 jour, vérification et captures 0,5 jour [estimation].

## 5. Preuve visuelle

- verify-kit v2 (`/verify-web`) complet sur le front : gate statique, harness, régression visuelle, oracle vision,
  0 erreur console.
- Baselines régénérées seulement pour les vues touchées : la frise ordi et téléphone, les filtres, le panneau de fiche.
  Les vues voisines qui embarquent ces composants sont listées et régénérées avec elles.
- **Captures avant/après pour Matteo**, sur une liste de favoris type :
  - licence Maths parcours info (psup:11638) et licence Éco-gestion parcours info (psup:35342) ;
  - double licence Droit-Informatique (psup:28912) ;
  - LAS Droit ;
  - BTS CIEL et BTS SIO ;
  - CPGE MPSI ;
  - une formation dont la règle n'est pas encore validée, qui doit garder l'affichage d'aujourd'hui.
  En ordi, en téléphone, en thème clair et sombre.

## 6. Ordre de mise en prod

- **Back d'abord** : le bloc `domaines` est un ajout, le front actuel l'ignore (vérifié sur le code le 03/10 : `src/lib/storage/possibilites.ts`
  recopie des champs nommés, dont `domaine` ; `src/lib/api/fiches-schemas.ts` et `forme-schemas.ts` sont en
  `passthrough`, « un champ ajouté par le back ne casse pas le panneau »). Sans risque, et le front peut être vérifié contre les vraies données.
- **Puis le front.**
- Chaque mise en prod sur go de Matteo. Retour arrière indépendant : le revert du front ; le revert du back, avec la
  variable s'il faut une nouvelle base. Une nouvelle base est nécessaire si des règles sont validées : `statut` et
  `relu_par` des liens changent, donc le sha aussi, même séquence volume, variable, merge.

## 7. Questions pour Matteo (avec reco)

1. **Les 52 règles** : les valider par lot ? Reco : en un message, les 13 règles du haut et les 59 rattachements
   d'affichage, puis le reste en une seconde fois.
2. **Poursuites** (« après cette formation, tu peux aller vers... ») : aujourd'hui limitées au même domaine affiché.
   Reco : même domaine principal, l'un des deux pour une double licence ; un secondaire ne suffit pas (même logique
   que A3).
3. **Libellés** : la liste de la section 2, mot pour mot, plus « Avec aussi : » et « Double licence : ».
4. **Couleurs** : reco, je propose 11 teintes dans le thème existant ; il les voit sur les captures avant de valider.

## 8. Décisions de Matteo (11302, 03/10) et ce qu'elles changent

Validées : toutes les règles selon la reco, y compris les deux « à trancher » (formations data d'écoles de commerce
et de Centrale Lyon : principal Économie et gestion, secondaire Informatique) et le secondaire Informatique des MP2I.
Relecteur posé sur chaque ligne de référence (« Matteo (11302, ...) », 03/10). Ce qui reste `propose` : les 28 (31 avant que les 3 rattachements artistiques demandés par Matteo soient posés
valides)
rattachements d'affichage qu'aucun principal n'utilise ; un seul porte des secondaires (discipline 33
« Pluridisciplinaire sciences ») depuis la règle MICA de 11307 (le secteur 12 « Génie civil » n'en porte plus). Ces
secondaires ne s'affichent pas tant que leur rattachement n'est pas relu (P5).

Trois changements :
1. **Un poste officiel peut porter deux libellés** : le secteur 42 « Mathématique et informatique » s'affiche Maths
   ET Informatique. Effets sur le modèle :
   - deux liens `affiche_comme` pour un même poste ;
   - T-AFFICHAGE exige au moins un libellé ;
   - T-SECONDAIRE exige qu'un secondaire montre au moins un libellé de plus que les principaux ;
   - côté code, un secondaire n'est gardé que s'il ajoute un libellé.
   Conséquence mesurée : des secondaires « Mathématique et informatique » réapparaissent là où le principal est
   Informatique (ils ajoutent Maths), par exemple les titres pro et les écoles d'IA.
2. **12e libellé « Arts, design et image »** : rattachés le secteur SISE 21 « Arts » et les groupes NSF 132 (arts
   plastiques), 133 (musique), 134 (autres disciplines artistiques, dont le DN MADE) et 323 (image et son). Le DN MADE
   y va en principal. Le double diplôme ingénieur informatique / designer y a son second principal.
3. **CY Tech « Ingénieur en Mathématiques et Informatique »** (psup:31236, 31237, 31239) : principal Sciences de
   l'ingénieur (secteur 41), secondaire Mathématique et informatique (affiché Maths et Informatique).

**Proposition pour les autres cycles d'ingénieur bac+5** (non appliquée, à valider) :

| Fiche | Aujourd'hui | Proposé |
|---|---|---|
| psup:44413, ISA BTP, CPI orientée numérique | principal Informatique | principal Sciences de l'ingénieur, secondaire Informatique |
| psup:29189, INSA Rennes MICA (maths, info, génie civil, automatique) | principal Mathématique et informatique, secondaire génie civil | principal Sciences de l'ingénieur, secondaire Mathématique et informatique |
| psup:32061, INSA Rennes EMIR ; psup:44879, MIRA robotique | principal Sciences de l'ingénieur (électronique), secondaire Informatique | inchangé, déjà conforme |
| psup:31250, ingénieur informatique / designer ; psup:42873, ingénieur informatique / data et humanités | deux principaux (Informatique ; Arts ou Sciences humaines) | inchangé (double diplôme : les deux diplômes au même rang) ; à confirmer |

Contrôle neuf, codé : **T-REGLE-RELUE**. Le statut, le relecteur et la date de chaque lien de domaine doivent être ceux
de sa ligne de référence. Sabotage `rangement_relu_sans_regle` : un rattachement passé valide dans la base sans sa
ligne ; il rougit. Les 8 sabotages de rangement rougissent chacun leur cible sur la base de la branche.
