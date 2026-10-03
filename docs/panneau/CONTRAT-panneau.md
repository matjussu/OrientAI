# Lot du panneau : contrat (ordre 2026-10-02-0925, v1.0 du 02/10/2026)

- v0.1 : contrat écrit, relu par Jarvis (PR #219).
- **v1.0 : validé par Matteo (Telegram 11143, 02/10, « go reco », relayé par Jarvis)**, avec les 6 recommandations
  (section 0). Phase B palier par palier, chacun sur go explicite ; le palier 1 n'est pas encore lancé.

Claudette. Phase A : ce document et deux scripts de mesure, rien d'autre. 0 ligne de code applicatif, 0 appel API,
prod en lecture seule. Nom « lot du panneau » : `docs/cerveau/lotC/` existe déjà (lot C du cerveau, 26/09).

Décisions déjà prises par Matteo (11080, 11137, 11140, relayées par Jarvis le 02/10) :
- **panneau de fiche** : notre fiche, tirée de la base, glisse de la droite (du bas sur téléphone). Le lien officiel
  s'ouvre dans un onglet. Parcoursup interdit l'iframe (`frame-ancestors *.parcoursup.fr`, mesuré le 01/10) ;
- **« Mes possibilités » en frise par années** : une ligne par domaine, chaque formation posée sur ses années bac+1 à
  bac+5, poursuites éclairées au survol ;
- **les états de la première maquette** (0, 1, 30), dont l'état vide d'origine : frise en pointillés et « Revenir à la
  conversation » ;
- **sans l'encadré récapitulatif** (nombre de formations, plateformes, villes, phrase sur les 10 vœux) ;
- **version téléphone repensée** (section 5.3) ;
- **stockage dans le navigateur, sans compte** (11080) ;
- **débouchés exclus du lot** (11140), y compris la ligne « % des diplômés poursuivent leurs études » de la maquette v1.

Maquettes de référence, en lecture seule, dans `~/projets/_orientai-ref/maquettes-lot-panneau/` :
- `frise-retenue-ordi-telephone-2026-10-02.html` : **la cible validée** (fonctions `renderFrise`, `renderFrisePhone`,
  `emptyFrise`, `fiche`) ;
- `maquette-v1-panneau-et-frise-2026-10-01.html` : conversation, panneau et interactions (fonctions `openDrawer`,
  `fillDrawer`, `toggleSave`, glissement, Échap) ;
- `comparaison-4-designs-2026-10-02.html` : archive du choix, rien n'en est repris.

Mesures de ce contrat, rejouables, 0 appel API :
- `docs/panneau/mesures/source_fiche.py` → `source_fiche.json` (sections 2 et 3) ;
- `docs/panneau/mesures/durees.py` → `durees.json` (section 6).
Base mesurée : `data/processed/base_etape_c.sqlite`, sha256 `2472b5f03105`, celui que la prod exige
(`src/api/v2.py:49`).

## 0. En bref, et ce que Matteo choisit

En langage simple :
- **La fiche du panneau ne peut pas venir de la réponse seule.** La réponse du conseiller ne transporte que les
  chiffres que le modèle a lus pendant la conversation. Mesuré sur les 55 tours réels de la v2f qui désignent des
  formations : la fiche complète n'y est que pour **47 formations sur 419**. Il manque surtout les candidats, les
  mentions des admis, le type de bac et le coût (section 2). La base, elle, a tout.
- **Il faut donc une petite route de lecture côté serveur** : on lui donne des identifiants de formation, elle rend
  leurs fiches tirées de la base. Pas de modèle, pas de coût d'API, environ 16 ms pour 50 fiches en local. Elle ne
  touche pas au cerveau mesuré, donc **pas de nouveau banc** (section 3).
- **La réponse gagne trois champs** (le type de formation, son libellé, son domaine), sans rien changer d'autre. C'est ce
  qui permet de ranger une formation sur la frise dès qu'on l'enregistre depuis la conversation (section 4).
- **La frise place chaque formation sur ses années d'études grâce à une table de durées écrite à la main.** La base ne
  donne pas de durée. La maquette se trompe pour deux familles : les écoles d'ingénieurs (10 cycles en 5 ans rangés à
  3 ans) et l'orthophonie (22 formations rangées à 3 ans). 197 formations sur 3 945 (5 %) n'ont pas de durée établie.
  La table est à valider par Matteo (section 6).
- **Mise en prod comme au lot B** : le serveur d'abord, puis le site, le même jour. Le site peut revenir en arrière
  seul. Le serveur aussi, mais alors le panneau dit « fiche indisponible » (section 9).

| # | Choix | Options | Recommandation |
|---|---|---|---|
| K1 | D'où vient la fiche du panneau | a : une route de lecture de la base (section 3) ; b : la réponse du conseiller porte la fiche complète de chaque formation désignée | **a**. b changerait la garantie G3 du lot B : des chiffres que le modèle n'a jamais lus arriveraient dans le flux. Chaque réponse grossirait de 4,8 Ko par formation au plus (jusqu'à 30 dans un tableau), et une formation enregistrée n'aurait plus de fiche hors de sa conversation |
| K2 | Lignes de la frise | a : 3 domaines comme la maquette (cybersécurité, données et IA rangées en Informatique) ; b : les 5 domaines de la base | **a** : la maquette validée en a 3, et cyber (64) et data_ia (70) sont des sous-familles de l'informatique (`durees.json`, base `formation.domaine`) |
| K3 | Formation sans durée établie (197 sur 3 945) | a : rangée sous son domaine, sans barre, avec « durée non précisée dans nos données » ; b : retirée de la frise, listée à part en bas de page ; c : posée à son niveau de sortie quand le libellé le donne (titres professionnels « Bac +3 ») | **a** : rien d'inventé, rien de caché. c confond niveau de sortie et durée : un titre « Bac +3 » se prépare souvent en un an après un bac+2 (supposé, non mesuré) |
| K4 | Table des durées et des suites générales | valider la table de la section 6, avec ses deux corrections (cycles d'ingénieur à 5 ans lus dans le libellé, orthophonie à 5 ans) | **valider**. Une ligne sans texte officiel relevé au palier 1 n'est pas livrée : ses formations passent en « durée non précisée » |
| K5 | Mise en prod | back puis front le même jour ; ou front d'abord derrière un drapeau | **back puis front** : le back n'ajoute que des champs et une route que l'ancien front ignore (section 9) |
| K6 | `pnpm-workspace.yaml` d'OrientAI_Platform | `allowBuilds` à `false` pour msw, sharp, unrs-resolver, commité dans ce lot ; ou rien | **false**. C'est le comportement actuel : ces scripts n'ont jamais tourné (section 8) |

**Choix de Matteo (11143)** :
- K1 = a, la route de lecture ;
- K2 = a, 3 domaines ;
- K3 = a, sans barre, « durée non précisée dans nos données » ;
- K4 = table validée, avec sa règle : une ligne sans texte officiel relevé au palier 1 passe en « durée non précisée » ;
- K5 = back puis front, le même jour ;
- K6 = `allowBuilds` à `false`.

Le reste découle des décisions de Matteo ou relève de l'exécution.

## 1. Périmètre

**Le lot livre :**
- le panneau de fiche, ouvert depuis un bloc de la conversation (fiche, liste, tableau du lot B) et depuis la frise ;
- le signet à côté de chaque formation d'un bloc, et « Enregistrer » dans le panneau ;
- la page « Mes possibilités » : frise sur ordinateur, frise repensée sur téléphone, états 0, 1, 6 et 30 ;
- la route de lecture `GET /v2/fiches` (back) et son relais `GET /api/v2/fiches` (front) ;
- les champs `type`, `type_libelle`, `domaine` dans la trame `formations` (contrat d'interface v1.2) ;
- le stockage dans le navigateur ;
- la décision `allowBuilds` de `pnpm-workspace.yaml`, commitée.

**Le lot ne livre pas :**
- **les débouchés**, sous aucune forme : ni rubrique « débouchés » dans la fiche, ni taux d'emploi, ni salaire, ni la
  ligne « % des diplômés poursuivent leurs études » de la maquette v1 (Matteo, 11140). Chantier débouchés après ce
  lot. **Garantie** : la route ne rend aucune donnée d'insertion (`insertion_ligne` n'est pas lue), le front ne peut
  donc pas l'afficher par accident (G-P5, section 7) ;
- l'encadré récapitulatif de la frise (Matteo) ;
- les comptes, la synchronisation entre appareils, tout stockage côté serveur de ce que l'élève enregistre ;
- l'affichage de la fiche Parcoursup ou MonMaster dans le site (iframe interdite par Parcoursup, 01/10) ;
- tout changement du cerveau : `src/v2/`, prompt, version v2f, `src_v2_sha 54c2ee199c5c` restent tels quels ;
- les noms de formation dans le texte libre de la réponse : ils ne sont pas cliquables. Seuls les blocs le sont, parce
  que seuls eux portent un identifiant (lot B, 1.3 : les marqueurs sont retirés du texte).

## 2. Source des données de la fiche : mesure

### 2.1 Rubriques de la fiche et champs de la base

Rubriques de la maquette v1 (`fillDrawer`), sans l'insertion (débouchés exclus). Pour chacune, le champ de la base, sa
source et sa session, relus dans la base le 02/10 (`valeur` jointe à `source`) :

| Rubrique | Parcoursup | Apprentissage (psup_app) | MonMaster | Source et année (la plus récente) |
|---|---|---|---|---|
| Taux d'accès | `taux_acces` | aucun | `taux_acces` | MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; fiche MonMaster |
| Places | `places` | `places` | `capacite_accueil` | fiche publique Parcoursup, session 2025 (relevé du 25/09) ; fiche MonMaster, campagne en cours (2026) |
| Candidats | `candidats_ont_postule` | `voeux_toutes_phases_bilan_final` | `candidatures_campagne_precedente` | fiche publique Parcoursup 2025 ; MESR 2025 ; fiche MonMaster, campagne précédente |
| Mentions des admis | `part_mention_tbf`, `_tb`, `_b`, `_ab`, `_sans_mention` | aucun | aucun | MESR (SIES), session 2025 |
| Type de bac des admis | `repartition_admis_bac_general`, `_techno`, `_pro` | aucun | aucun | fiche publique Parcoursup, session 2025 |
| Coût | `cout.droits_inscription_eur`, `cout.cvec_eur`, `cout.scolarite_annuel_eur`, `cout.gratuit_pour_l_apprenti`… | idem | idem | tableau ministériel des droits 2026-2027 ; Service-Public F36520 (CVEC) ; Onisep (scolarité des écoles) ; code du travail L6211-1 (apprenti) |
| Lien officiel | `formation.lien_officiel` | idem | construit (`uai`, `identifiant_source`), lot B 2.5 | |
| Structure | `formation.type`, `type_libelle`, `domaine`, `statut`, `apprentissage` | idem | idem (`statut` vide pour les 480 masters) | |

Règle de session, reprise du lot B (`src/api/forme.py`, `chiffres`) : pour chaque notion, la session la plus récente,
et à égalité la fiche publique. Quand la base dit `non_disponible`, elle donne une **raison** (ex. « taux d'accès non
affiché pour un master en alternance (règle de la page) », 30 cas ; « la fiche publique n'affiche pas ce chiffre pour
ce master », 77 cas). La fiche l'affiche telle quelle au lieu d'un tiret muet.

### 2.2 Ce que la base sait (M1, `source_fiche.json`)

Formations avec une valeur montrée par `lire_fiche` (filtre de concordance `_montrees`, celui du modèle) :

| Rubrique | Parcoursup (2 939) | Apprentissage (526) | MonMaster (480) |
|---|---|---|---|
| Taux d'accès | 2 937 | 0 | 372 |
| Places | 2 939 | 526 | 480 |
| Candidats | 2 800 | 526 | 471 |
| Mentions des admis | 2 939 | 0 | 0 |
| Type de bac des admis | 2 788 | 0 | 0 |
| Coût | 2 549 | 526 | 0 |

Ce qui manque **dans la base** (pas seulement dans la trame), et que la fiche dit :
- MonMaster ne publie ni les mentions ni le type de bac des admis (0 sur 480) : « MonMaster ne publie pas le profil
  des admis » (phrase de la maquette v1) ;
- aucun coût pour les 480 masters : « Non renseigné dans nos données : à vérifier sur la fiche officielle » (maquette) ;
- pas de taux d'accès pour les 526 formations en apprentissage : la base n'en porte aucune ligne, ni valeur ni raison
  (relevé du 02/10). Que la plateforme ne le publie pas pour elles est supposé, à relire au palier 1 ;
- 108 masters sans taux d'accès (480 - 372), chacun avec sa raison.

### 2.3 Ce que la trame `formations` porterait (M2)

Formations désignées dans les tours réels v2f (gate F et G5 complets, 01/10) : 55 tours, 419 formations. Pour chacune,
les rubriques que la trame porterait **dans le cas le plus riche** (bloc fiche, toutes les notions rendues par les
outils, `chiffres(..., toutes=True)`), contre ce que la base en sait :

| Rubrique | Base | Trame |
|---|---|---|
| Taux d'accès | 377 | 376 |
| Places | 419 | 418 |
| Candidats | 416 | 135 |
| Mentions des admis | 371 | 40 |
| Type de bac des admis | 368 | 128 |
| Coût | 374 | 38 |
| **Fiche complète** (toutes les rubriques que la base sait) | | **47 sur 419** |

En liste, la trame est coupée à 3 chiffres (`LISTE_MAX_CHIFFRES`), et en tableau aux notions de `NOTIONS_BLOC` : le
cas réel est plus pauvre que ce tableau.

La trame ne porte pas non plus `type`, `domaine` ni `statut` : ses clés sont `id, espace, nom, specialite,
etablissement, commune, apprentissage, lien, chiffres` (`src/api/forme.py`, `formations()`). Sans `type` et
`domaine`, pas de frise.

**Conclusion** : la trame ne suffit pas, il faut une route de lecture (K1 = a). Plan court envoyé à Jarvis le 02/10,
accord le même jour.

## 3. Route de lecture `GET /v2/fiches`

### 3.1 Interface

```
GET /v2/fiches?ids=psup:5482,mm:1603218DIU47        (bearer ORIENTIA_API_KEY, comme /v2/answer/stream)
200 {"fiches": [Fiche, ...], "inconnus": ["psup:999999"], "base_sha_fichier": "2472b5f03105"}
400 {"error": {"code": "ids_invalides", ...}}       (aucun id valide, plus de 50 ids, format refusé)
```

- **Validation** : `ids` obligatoire, séparés par des virgules, 1 à 50 après dédoublonnage. Format accepté :
  `^(psup|psup_app|mm):[A-Za-z0-9]{1,24}$`. Un id bien formé mais absent de la base est **ignoré et compté** dans
  `inconnus`, sans erreur : c'est le cas d'une formation disparue entre deux bases (section 5.5). Un id mal formé
  rend 400 pour toute la requête.
- **Ordre** : celui de la requête, inconnus retirés.
- `Fiche` :
  ```
  {id, espace, plateforme, nom, specialite, etablissement, commune, statut, apprentissage, type, type_libelle,
   domaine, lien,
   rubriques: {taux_acces?, places?, candidats?, mentions_admis?, bac_admis?, cout?},
   absences: [{rubrique, raison}]}
  ```
  Chaque chiffre a la forme du lot B, `{champ, libelle, session, valeur, unite, source: {id, libelle, url}}`.
  `mentions_admis` et `bac_admis` sont des listes de chiffres d'une même session et d'une même source. `cout` garde
  les champs `cout.*` rendus et la source de chacun. `nom` passe par `nom_affiche` du lot B (MonMaster en casse de
  phrase).
- **Lecture** : `lire_fiche` (`src/base_c/outils.py:347`), donc le même filtre de concordance que le modèle, puis la
  règle de session de 2.1. Aucune ligne de `insertion_ligne` n'est lue ni rendue (G-P5).
- **Relais front** : `GET /api/v2/fiches` dans `src/app/api/[[...route]]/route.ts`, sur le modèle du relais du flux
  (bearer côté serveur, jamais exposé au navigateur). Échéance de 8 s (supposée, à mesurer sur la préversion), puis
  503 `ORIENTIA_UNAVAILABLE`.
- **Coût** : aucun appel de modèle (G-P1). Lecture SQLite seule, sur la base déjà ouverte et déjà vérifiée par
  empreinte au démarrage (`verifier_empreintes`).

### 3.2 Mesures de départ

- Taille d'une fiche projetée (rubriques et sources) : médiane 3 991 octets, p90 4 485, max 4 798, min 658, sur les
  3 945 formations (M3). 50 fiches au plus : environ 240 Ko au pire.
- Latence de lecture en local, 50 fiches tirées au hasard, 20 répétitions : médiane 16,4 ms, max 20,5 ms (mesuré le
  02/10, `lire_fiche` en processus, disque WSL). La latence de bout en bout (Vercel, Railway) n'est pas mesurée :
  elle le sera sur la préversion au palier 2, avant d'en déduire l'échéance.

### 3.3 Empreinte, image, fichiers lus au démarrage

- La route vit dans `src/api/`, pas dans `src/v2/`. `sha_src_v2` ne hache que `src/v2/*.py|json`
  (`src/api/v2.py:74-82`, relu par Jarvis le 02/10) : **`src_v2_sha` reste 54c2ee199c5c, pas de re-banc.**
- La route n'ajoute **aucun fichier lu au démarrage** : elle lit la base déjà chargée. Les tables éditoriales (durées,
  suites) vivent dans le front (section 6), pas dans l'image du back. Leçon de l'incident du 01/10 : un test le garde
  quand même. `tests/api/test_image_prompts.py` est étendu, ou doublé, d'un inventaire des fichiers que `src/api/`
  ouvre au démarrage, comparé au `COPY` du `Dockerfile` et à la liste blanche du `.dockerignore`, avec son levier.
  Témoin au palier 1 : `docker build`, puis `/health` et `GET /v2/fiches` sur l'image construite.

## 4. Contrat d'interface SSE v1.2 (ajout seul)

- Chaque formation de la trame `formations` gagne `type`, `type_libelle` et `domaine`, lus dans `formation`. Rien
  d'autre ne change, aucune trame n'est ajoutée.
- Rétrocompatibilité, mesurée sur le code du front : `FormationBlocSchema` est en `.passthrough()`
  (`src/lib/api/forme-schemas.ts:25-37`). Le front de prod garde les clés inconnues, il ne les rejette pas.
- **Vecteur V16** (`docs/prod/vecteurs_sse_v2.json`, copie du front et garde de sha mises à jour dans la même PR) : flux
  V12 en v1.2 joué contre le client de prod inchangé. Attendu : la réponse s'affiche, le message est enregistré, le
  flux finit par `done`. C'est la preuve qu'on peut déployer le back seul.
- La version reste v2f : `src/api/forme.py` n'entre pas dans `src_v2_sha`, et le texte de la réponse ne change pas.

## 5. Front (`OrientAI_Platform`)

### 5.1 Panneau de fiche

**Ouverture**
- Toucher le **nom** d'une formation dans un bloc (fiche, liste, tableau) ouvre le panneau. Au lot B, ce nom était un
  lien vers la fiche officielle : le lien passe dans le panneau (bouton « Fiche officielle »).
- Toucher une barre de la frise, ou une ligne de la frise téléphone, ouvre le panneau.
- **Contexte de précédent/suivant** : les formations du bloc d'où l'on vient, dans leur ordre ; depuis la frise, les
  barres visibles dans l'ordre de lecture. Compteur « 2 / 5 », masqué s'il n'y en a qu'une.
- Le panneau s'ouvre tout de suite sur ce que le front sait déjà (nom, établissement, ville, chiffres de la trame ou de
  l'instantané), puis se complète quand la route répond. Aucun chiffre n'apparaît sans sa source.

**Interactions**
- **Enregistrer** : bouton à `aria-pressed`, libellé « Enregistrer » ou « Enregistrée ». Le signet d'un bloc fait la
  même chose. Toast `aria-live="polite"` : « Ajoutée à Mes possibilités », action « Voir » ; ou « Retirée de Mes
  possibilités », action « Annuler ». Il disparaît après 3,8 s (valeur de la maquette).
- **Précédent / suivant** : boutons, et flèches gauche et droite du clavier, sauf dans un champ de saisie.
- **Fermer** : bouton, Échap, toucher le fond (voile), glisser vers la droite au doigt (seuil 90 px, valeurs de la
  maquette), glisser vers le bas en feuille sur téléphone. Le focus revient à l'élément d'origine.
- Pendant l'ouverture : défilement de la page bloqué, reste de l'application `inert`.
- `prefers-reduced-motion` : ni glissement ni animation, ouverture et fermeture immédiates.

**Contenu**, dans l'ordre de la maquette v1, sans la rubrique débouchés :
1. étiquettes : domaine, plateforme, statut (Public, Privé ; rien pour un master, la base n'en a pas), « Apprentissage » ;
2. titre (nom officiel, puis nom distinctif), établissement et ville ;
3. actions : Enregistrer, Fiche officielle (nouvel onglet ; absente sans lien, lot B G4) ;
4. trois chiffres : taux d'accès (avec la définition au bouton « i », texte de la maquette), places ou capacité,
   candidats ou candidatures. Chaque chiffre avec sa source et sa session, en lien quand la source a une URL ;
5. « Qui a été admis » : mentions des admis néo-bacheliers (MESR, session), type de bac des admis (fiche Parcoursup,
   session). Barres empilées, avec la légende en texte (la couleur ne porte pas seule l'information) ;
6. « Coût » : droits d'inscription et CVEC, ou scolarité annuelle, ou « gratuit pour l'apprenti », avec la source ;
   sinon la phrase « non renseigné » ;
7. « Et après » : les **suites générales** du type de formation (table de la section 6), avec la mention « Repères
   généraux, à vérifier sur la fiche officielle ». Sur téléphone, s'y ajoutent les formations enregistrées vers
   lesquelles celle-ci mène (section 5.3) ;
8. lien « Voir la fiche officielle, dans un nouvel onglet ».

Une rubrique absente affiche la raison de la base (2.1), sinon « non publié ».

### 5.2 « Mes possibilités », ordinateur

- **Page** `/mes-possibilites`, entrée dans la barre latérale et dans le menu téléphone, avec le compteur des
  formations enregistrées (0 en gris).
- **Frise** (`renderFrise` de la maquette retenue) :
  - colonnes « 1re année Bac+1 » à « 5e année Bac+5 », puis « Ensuite et après » ;
  - une ligne par domaine (K2) : Informatique, Santé, Maths et sciences, chacune avec son libellé et son nombre ;
  - chaque formation est une barre de ses années (section 6). Les barres d'un domaine partagent une rangée quand
    leurs années ne se chevauchent pas ;
  - une barre affiche le nom, l'établissement et la ville, l'accès et les places ;
  - au-delà de 6 formations dans un domaine, il se replie à 4 rangées, avec « Voir les N autres », puis « Réduire » ;
  - puces de filtre par domaine quand il y en a plus d'un ;
  - **poursuites** : au survol ou au focus d'une licence, d'un BUT, d'une LAS ou d'un bachelor d'école d'ingénieurs,
    les masters enregistrés du même domaine s'éclairent, reliés par un trait, et inversement depuis un master (8
    liens au plus, règle `VERS_MASTER` de la maquette). C'est un repère général, jamais une passerelle propre à un
    établissement ;
  - bouton « Retirer » sur chaque barre ;
  - formations sans durée établie (K3 = a) : une rangée « Durée non précisée dans nos données » sous leur domaine,
    sans barre, ouvrable comme les autres.
- **Sans l'encadré récapitulatif.**

**États** (sélecteur de la maquette retiré, ce sont les vrais états) :

| État | Rendu |
|---|---|
| 0 | état vide d'origine : frise en pointillés bac+1 à bac+5, « Aucune formation enregistrée », phrase d'aide sur le signet, bouton « Revenir à la conversation » (`emptyFrise`, maquette v1 `renderMes` cas vide) |
| 1 | la formation, et en pointillés ses deux premières suites générales (« suite générale »), avec la phrase d'aide « En pointillés : les suites générales… » |
| 6 | frise pleine, domaines dépliés (aucun ne dépasse 6 dans le jeu de vérification) |
| 30 | domaines repliés au-delà de 6, puces de filtre, poursuites au survol |

### 5.3 « Mes possibilités », téléphone

En dessous de 600 px de largeur de conteneur (`renderFrisePhone`, requêtes de conteneur comme la maquette) :
- **une formation par ligne**, avec son nom entier (jamais tronqué), l'établissement, la ville, l'accès et les places ;
- sous chacune, **sa barre posée sur une règle** bac+1 à bac+5 et « après ». La règle reste **collée en haut** pendant
  le défilement. Toutes les barres sont alignées sur elle, et les suites sont en pointillés de la fin de la barre à
  « après » ;
- **aucun défilement latéral**, ni de la page ni de la frise ;
- domaine en titre au-dessus de ses formations ; **replié au-delà de 6** (5 visibles, « Voir les N autres ») ;
- puces de filtre défilant d'un doigt ;
- **poursuites dans la fiche** et non au survol : la rubrique « Et après » du panneau liste aussi les formations
  enregistrées vers lesquelles celle-ci mène (même règle `VERS_MASTER`) ;
- le panneau est une **feuille qui monte du bas**, fermée en la glissant vers le bas.

### 5.4 Accessibilité (RGAA 4.1, WCAG 2.2 AA)

- Panneau : `role="dialog"`, `aria-modal="true"`, `aria-labelledby` sur le titre. Le focus est piégé dans le panneau,
  posé sur « Fermer » à l'ouverture, rendu à l'élément d'origine à la fermeture. Échap ferme.
- Barres et lignes de frise : boutons natifs ou `role="button"` avec Entrée et Espace. `aria-label` complet : nom,
  établissement, ville, durée, puis « Ouvrir la fiche ».
- Frise exposée comme une liste de formations par domaine (titre de domaine, puis liste), pas comme un dessin. La
  grille des années est `aria-hidden`, et la durée est dite dans le libellé.
- Poursuites : déclenchées au focus clavier comme au survol. Elles sont aussi dans la fiche, donc jamais réservées à
  la souris.
- Signets : `aria-pressed`, libellé « Enregistrer X » ou « Retirer X ».
- Cibles tactiles de 44 × 44 px au moins (le signet de la maquette est plus petit : sa zone de toucher est agrandie).
- Contrastes AA en clair et en sombre, couleurs de domaine doublées d'un libellé.
- Toast : `aria-live="polite"`. L'action « Annuler » est atteignable au clavier avant que le toast disparaisse, et le
  délai est suspendu tant qu'il a le focus.
- `prefers-reduced-motion` respecté partout (panneau, barres, compteur, toast, trait des poursuites).

### 5.5 Stockage dans le navigateur

**Clé et schéma** : `orientai_possibilites_v1`, à part de `orientai_history_v2` (l'historique des conversations peut
être purgé sans perdre les enregistrements, et inversement).

```
{version: 1,
 items: [{id, ajoute_le, maj_le,
          instantane: {nom, specialite, etablissement, commune, espace, apprentissage, lien,
                       type, type_libelle, domaine,
                       taux_acces: {valeur, session} | null, places: {valeur, session, libelle} | null},
          disparue_le?: string}]}
```

- Taille : l'instantané est un sous-ensemble de la fiche, environ 0,4 Ko (supposé, à mesurer au palier 2). Plafond de
  200 formations, au-delà « Enregistrer » est refusé avec un message (supposé large : Parcoursup permet 10 vœux plus 10
  en apprentissage, phrase de la maquette).
- **D'où vient l'instantané** : du bloc pour un signet de la conversation (trame v1.2 : nom, type, domaine, et taux et
  places quand le bloc les porte), de la route pour « Enregistrer » dans le panneau. Il est rafraîchi par la route à
  chaque ouverture de « Mes possibilités » (un seul appel, 50 ids par requête).
- **Un chiffre a changé entre l'instantané et la route** : la route l'emporte, sans message. L'instantané est réécrit
  avec la valeur et la session de la route. Raison : c'est la même base, plus récente ; l'élève voit la valeur
  sourcée du jour.
- **Une formation a disparu de la base** (id dans `inconnus`) : elle reste enregistrée, `disparue_le` est posé. Sa barre
  s'affiche d'après l'instantané, grisée, avec « Cette formation n'est plus dans nos données ». Le panneau propose la
  fiche officielle (lien de l'instantané) et « Retirer ». Elle n'est jamais supprimée sans geste de l'élève.
- **Route en échec ou hors ligne** : la frise s'affiche sur les instantanés. Le panneau montre ce qu'il a, puis
  « Fiche complète indisponible pour l'instant », avec le lien officiel.
- **Valeur illisible** (JSON invalide, schéma refusé, version inconnue) : la page affiche l'état vide avec « Tes
  enregistrements n'ont pas pu être relus sur ce navigateur ». La valeur n'est **pas** écrasée tant que l'élève
  n'enregistre rien. Au premier enregistrement, elle est remplacée et l'ancienne copiée une fois sous
  `orientai_possibilites_v1_illisible`.
- **Stockage bloqué** (accès qui lève une exception, navigation privée stricte) : les enregistrements vivent en
  mémoire le temps de la visite, avec un message unique « Enregistrement limité à cette visite : ton navigateur bloque
  le stockage ». Aucune erreur console.
- **Plusieurs onglets** : l'événement `storage` resynchronise le compteur et la frise.
- **Purge** : seulement par l'élève (« Retirer », un par un). Pas de « Tout effacer » dans ce lot (absent de la
  maquette). Montée de version future : `orientai_possibilites_v2` lit la v1 et la convertit, sans jamais l'effacer
  avant la réussite de l'écriture.
- **Anciens messages** (stockés avant la v1.2, sans `type` ni `domaine`) : le signet marche. L'instantané est complété
  par la route au moment de l'enregistrement, ou à la prochaine ouverture de « Mes possibilités » si la route ne
  répond pas. D'ici là, la formation est rangée en « durée non précisée ».

## 6. Données éditoriales : durées et suites générales

La base ne porte ni durée ni suites. La maquette les écrit à la main (`SPAN`, `SUITE`). Elles vivent dans le front
(un module de données versionné, sans fichier lu au démarrage côté back). **Aucune ligne n'est livrée sans un texte
officiel relevé au palier 1** (Légifrance, Onisep ou le site du ministère) : une ligne sans source passe en « durée
non précisée ». D'ici là, toutes les valeurs ci-dessous sont **supposées** (durée réglementaire connue, texte non
relu).

### 6.1 Règle de placement, mesurée (`durees.json`)

1. Durée par type quand le type est un diplôme de durée unique : 3 708 formations.
2. Sinon, durée lue dans `type_libelle` quand la base la donne (« recrutement post-bac (bac + 5) ») : 40 formations,
   les écoles d'ingénieurs (30 bachelors en 1 à 3, 10 cycles d'ingénieur en 1 à 5). La maquette les mettait toutes à
   1-3.
3. Sinon, durée non précisée : 197 formations (140 `autre`, 57 `titre_pro`).

### 6.2 Table proposée à Matteo (K4)

| Type (base) | Formations | Années (maquette) | Proposé | Source à relever (palier 1) | Suites générales (maquette, retouchées) |
|---|---|---|---|---|---|
| `bts` | 985 | 1-2 | 1-2 | supposé | BUT en 3e année, licence professionnelle ou prépa ATS |
| `but` | 131 | 1-3 | 1-3 | supposé | Master ; école d'ingénieurs, en admission parallèle |
| `licence` | 284 | 1-3 | 1-3 | supposé | Master |
| `las` | 513 | 1-3 | 1-3 | supposé (la LAS est une licence avec une option santé) | Études de santé, après validation ; master |
| `pass` | 287 | 1 | 1 | supposé | 2e année d'études de santé, ou L2 en LAS |
| `cpge` | 485 | 1-2 | 1-2 | supposé | Écoles d'ingénieurs, sur concours |
| `cupge` | 14 | 1-2 | 1-2 | supposé | Écoles d'ingénieurs, sur concours ou sur dossier |
| `ifsi` | 344 | 1-3 | 1-3 | supposé | Exercice, puis spécialisations |
| `diplome_sante` | 185 | 1-3 | **par libellé** : 1-3, sauf orthophoniste 1-5 | supposé ; à relever **par libellé** (9 libellés) | Exercice, ou spécialisation |
| `ecole_ingenieur` | 40 | 1-3 | **par libellé** : 1-3 (30) ou 1-5 (10) | libellé de la base | Master ou cycle ingénieur (bachelor) ; emploi (cycle ingénieur) |
| `master` | 480 | 4-5 | 4-5 | supposé | Emploi, ou doctorat |
| `titre_pro` | 57 | absent | durée non précisée | | |
| `autre` | 140 | absent | durée non précisée | | |

Libellés de `diplome_sante` (base) : DTS imagerie médicale et radiologie thérapeutique (36), DE ergothérapeute (29),
DE manipulateur en électroradiologie médicale (28), certificat de capacité d'orthophoniste (22), DE psychomotricien
(21), certificat de capacité d'orthoptiste (21), DE pédicure-podologue (14), DE audioprothésiste (11), DE technicien de
laboratoire médical (3). **L'orthophonie à 5 ans est supposée** (connaissance générale, non relue) : c'est une
correction de la maquette, à confirmer par le texte avant la livraison. Les 8 autres sont supposés à 3 ans.

Les suites générales sont des repères éditoriaux, pas des données : la fiche les présente comme tels (« Repères
généraux, à vérifier sur la fiche officielle »), sans chiffre ni nom d'établissement.

## 7. Garanties et ce qui les falsifie (règle 9)

Leviers : `ORIENTIA_SABOTAGE_PROD` (route, back), injection dans les tests (front), jamais posés en prod.

| # | Garantie | Levier qui la casse | Test qui doit rougir |
|---|---|---|---|
| G-P1 | la route n'appelle aucun modèle | `PROD=fiches_appel_modele` (la route construit un client Mistral) | test qui remplace le client Mistral par une doublure qui compte les appels : 0 exigé, et le levier doit donner 1 |
| G-P2 | chaque chiffre rendu par la route est une valeur de la base pour cet id, avec sa source et sa session | `PROD=fiche_chiffre_invente` | contrôle de chaque chiffre contre `valeur` (porté depuis le contrôle de bloc G3 du lot B) ; une fiche sans chiffre contrôlé rougit aussi |
| G-P3 | ids validés : format, 50 au plus, inconnus comptés et non inventés | `PROD=fiches_sans_validation` | table de cas : id mal formé (400), 51 ids (400), id inconnu (dans `inconnus`, absent de `fiches`) |
| G-P4 | lien de la fiche = celui du lot B (G4) | `PROD=lien_invente` (existant) | même contrôle que G4 |
| G-P5 | aucune donnée d'insertion ou de débouchés rendue | `PROD=fiches_avec_insertion` | test : aucune clé d'`insertion_ligne` ni de taux d'emploi dans la réponse, sur les 275 formations qui ont une insertion dans la base (table `valeur`, champ `insertion`, relevé du 02/10) |
| G-P6 | aucun nouveau fichier lu au démarrage hors de l'image | levier de l'inventaire (3.3) | test de l'inventaire contre `Dockerfile` et `.dockerignore`, plus le témoin `docker build` |
| G-P7 | trame v1.2 lue par le front de prod (ajout seul) | front : `FormationBlocSchema` en `.strict()` injecté | V16 |
| G-P8 | stockage : illisible non écrasé, bloqué sans erreur, version inconnue non effacée | front : stockage qui lève, valeur corrompue, version 99 | tests de `possibilites.ts` |
| G-P9 | la route l'emporte sur l'instantané, une formation disparue n'est jamais supprimée seule | front : rafraîchissement qui ignore la route, ou qui retire les inconnus | tests de rafraîchissement |
| G-P10 | aucune frise ne place une formation sans durée sourcée (texte officiel, ou déduction déclarée : section 14, décision 11155) | front : table où une ligne n'a pas de source | test : chaque ligne utilisée porte une source de type `texte` ou `deduction`, sinon la formation passe en « durée non précisée » |

## 8. `pnpm-workspace.yaml` d'OrientAI_Platform (K6)

**Constat** (relu le 02/10) :
- le fichier de `main` porte `ignoredBuiltDependencies: [sharp, unrs-resolver]` (commit initial e7e7d8f) ;
- pnpm 11.25 en local y ajoute à chaque commande un bloc `allowBuilds` avec la valeur fictive « set this to true or
  false » pour msw, sharp et unrs-resolver. D'après Jarvis, il l'a restauré le 01/10 à 20h50 et le bloc est revenu le
  02/10 à 08:49:29 ; il est présent dans l'arbre de travail le 02/10 (`git diff pnpm-workspace.yaml`) ;
- la CI installe pnpm 10 (`.github/workflows/a11y.yml`, `version: 10`).

**Cause**, d'après la doc pnpm (context7 `/websites/pnpm_io`, pages `settings/build` et notes de version 11.0 et
11.23) :
- pnpm 11 a **retiré** `ignoredBuiltDependencies` et l'ignore sans bruit ;
- un paquet au script de construction non tranché dans `allowBuilds` est inscrit avec cette valeur fictive ;
- `allowBuilds` existe depuis pnpm 10.26.

**Décision proposée** : `allowBuilds: {msw: false, sharp: false, unrs-resolver: false}`, et garder
`ignoredBuiltDependencies` tant que la CI est en pnpm 10. C'est le comportement d'aujourd'hui : sharp et unrs-resolver
étaient déjà ignorés, et pnpm 10 ne lance aucun script non autorisé. msw n'est qu'une dépendance transitive des tests
(vitest), sans `workerDirectory` configuré dans `package.json` (relu le 02/10).

**Témoins**, au palier 2 :
- `pnpm install` en 11.25 laisse `git status` vide (le fichier n'est plus réécrit) ;
- `pnpm install --frozen-lockfile` en CI (pnpm 10) reste vert ;
- le build Vercel de la préversion est Ready.

La version de pnpm utilisée par Vercel n'est pas établie (supposée déduite du lockfile) : elle sera lue dans le
journal de build de la préversion.

## 9. Mise en prod

Ordre (K5), sur go de Matteo, le même jour :
1. **Back** : merge de la PR back. Railway redéploie : `/src/**` est dans les 11 chemins surveillés
   (`railway status --json`, `serviceManifest.build.watchPatterns`, relu en lecture seule le 02/10).
   Témoins :
   - `/health` : v2f, `src_v2_sha` 54c2ee199c5c et `prompt_fichier_sha` 380505e5c9ff inchangés, clé Mistral ok ;
   - `GET /v2/fiches` sur 3 ids connus et 1 inconnu, plus un tour réel dont la trame porte `type` et `domaine` ;
   - canary vert.
   Le front de prod (dpl_7F7x4S81) continue de fonctionner (V16).
2. **Front** : merge de la PR front, déploiement Vercel. Témoins : verify-kit contre la prod, ordinateur et téléphone,
   un enregistrement, une ouverture de panneau, la frise à 1 formation, 0 erreur console.

**Retour arrière**
- **Front seul** (vers dpl_7F7x4S81) : possible à tout moment. Le back v1.2 n'ajoute que des champs et une route que
  l'ancien front ignore. Les enregistrements restent dans le navigateur, non lus, et reviennent au redéploiement.
- **Back seul** (vers 669c5c42, l'actif d'aujourd'hui) : possible, mais dégradé. La trame perd `type` et `domaine`, et
  la route disparaît : les nouveaux enregistrements passent en « durée non précisée » et le panneau dit « fiche
  complète indisponible ». Rien ne casse (5.5), mais le lot est éteint de fait. **Reco : back et front ensemble pour un
  retour du back**, comme au lot B.
- Le retour arrière du lot B (back 669d3974 et front dpl_F8av, ensemble) reste valable derrière celui-ci.

## 10. Vérification

**Back** (palier 1) :
- tests de la route (G-P1 à G-P6), chacun avec son levier ;
- V16 ;
- suite complète hors ligne (`OFFLINE_JUDGE_TESTS=1`) ;
- témoin Docker (image construite, `/health` et `/v2/fiches`).

**Front** (paliers 2 à 4) : verify-kit v2 (`/verify-web`), soit :
- **gate statique**, et `npx impeccable detect` sur le HTML construit ;
- **harness** sur deux doublures locales, 0 appel API :
  - SSE : le rejeu des trames réelles du palier 0 du lot B (`trames_v11.jsonl`), régénéré en v1.2 par
    `trames_rejeu.py` ;
  - route : un jeu de fiches réelles tiré de la base par un script (les 30 formations de la maquette v1), servi par la
    doublure. Les chiffres de vérification sont donc ceux de la base, pas ceux de la maquette ;
- **régression visuelle**, baselines neuves pour :
  - « Mes possibilités » aux **états 0, 1, 6 et 30**, en **ordinateur** (1280 px, clair) et en **téléphone** (390 px,
    sombre) ;
  - le panneau ouvert, en ordinateur et en téléphone (feuille) ;
  - la conversation avec signets ;
- **oracle vision**, avec verdict JSON versionné. Au lot B, le verdict n'était pas versionné, et la mesure des puces
  « Sources » s'est perdue (REPRISE, dettes) ;
- **0 erreur console** sur tous les parcours, stockage bloqué compris ;
- **captures commitées** ;
- tests unitaires du stockage (G-P8, G-P9), de la table des durées (G-P10) et de V16 côté client ;
- axe sur le panneau et sur la page.

Parcours clavier joués par le harness : ouvrir, précédent/suivant, Échap, retour du focus. La recette tactile
(glissements, feuille) reste celle de Matteo sur la préversion : le headless ne mesure pas un geste du doigt.

## 11. Paliers et estimation

Chaque palier part sur go de Matteo, relayé par Jarvis, et s'arrête sur un rapport. Les jours d'agent sont une
estimation, pas une mesure.

| Palier | Contenu | Jours d'agent (estimé) | Prod |
|---|---|---|---|
| P1 | back : route, trame v1.2, garanties G-P1 à G-P6, V16, inventaire de l'image, témoin Docker ; relevé des textes officiels de la table des durées (section 6) | 1,5 | non (PR) |
| P2 | front : relais, panneau, signets, stockage (G-P7 à G-P9), `pnpm-workspace.yaml` ; latence de la route mesurée sur la préversion | 1,5 | non (préversion) |
| P3 | front : « Mes possibilités », ordinateur et téléphone, états 0/1/6/30, poursuites, G-P10 | 2 | non (préversion) |
| P4 | verify-kit complet, baselines, oracle, a11y, recette téléphone de Matteo | 1 | non |
| P5 | mise en prod (section 9) | 0,5 | **oui, sur go** |
| | **Total** | **6,5** | |

Aucun appel payant n'est prévu : le flux réel n'est joué qu'aux témoins de prod de P5 (1 à 2 tours, environ 0,08 USD
au lot B, plafond proposé 0,30 USD).

## 12. Non établi (supposé)

- Les durées de la section 6, toutes, tant que le texte n'est pas relevé ; l'orthophonie à 5 ans en particulier.
- Taux d'accès des formations en apprentissage : la base n'en porte aucun ; « la plateforme ne le publie pas » est à
  relire avant d'écrire la phrase de la fiche.
- Latence de bout en bout de la route (Vercel puis Railway) et échéance de 8 s du relais.
- Taille d'un instantané (0,4 Ko) et plafond de 200 enregistrements.
- Version de pnpm utilisée par Vercel.
- Un titre professionnel « Bac +3 » préparé en un an après un bac+2 (argument de K3 contre l'option c).

## 13. Amendements d'exécution (palier 1, 02/10/2026)

Aucun ne touche un choix de Matteo ni une garantie. Chacun est écrit avec ce qui l'a imposé.

1. **La route ne passe pas par `lire_fiche`.** `lire_fiche` lit aussi `insertion_ligne`
   (`src/base_c/outils.py:364`), ce que G-P5 interdit. La route lit donc `valeur` elle-même, en se limitant aux
   champs des rubriques (`src/api/fiches.py`, `CHAMPS_LUS`). Elle applique la même fonction de filtre que
   `_montrees`, `montre_au_modele` de `src/base_c`, champ par champ et session par session. Contrôle sur la vraie base
   (`docs/panneau/mesures/route_fiches.json`) : 0 chiffre rendu hors règle de concordance sur 40 148.
2. **Quota propre aux fiches**, 60 requêtes par minute et par IP, séparé des 10 de la conversation. Sans cela,
   parcourir des fiches aurait entamé le quota des questions (`_check_rate_limit`, préfixe `fiches:`). La valeur 60
   est supposée suffisante, elle n'est pas mesurée.
   **Constat** en lisant ce code : le relais du front n'envoie pas l'IP de l'élève (`route.ts`, aucun
   `x-forwarded-for`). Le quota de 10 par minute de `/v2/answer/stream` s'applique donc probablement à l'IP de sortie
   de Vercel, partagée par tous les élèves (supposé, non mesuré). Hors de ce lot, porté au tableau des dettes.
3. **Absences** : `raison` vaut `null` quand la base n'en donne pas, c'est le cas des rubriques qu'une plateforme ne
   publie pas. Le front choisit alors la phrase selon la plateforme (section 2.2).
4. **Vecteurs** : V12, V13 et V15 sont réécrits en v1.2. Leurs flux sont identiques à ceux du lot B hors des trois
   clés ajoutées, comparés trame par trame. V16 est ajouté. La copie du front et sa garde de sha suivent au palier 2.
   D'ici là, la garde du front (`orientia-stream-client.v2.test.ts:16`) compare l'ancienne copie à son propre sha, et
   reste donc verte sur `main`.
5. **Témoin Docker** : le v2 refuse de démarrer sans `MISTRAL_API_KEY`. Le témoin tourne avec une clé factice et
   `--network none`, ce qui rend tout appel sortant impossible.

## 14. Textes officiels de la table des durées, relevés au palier 1 (02/10/2026)

Relevé fait par un sous-agent de recherche, avec la règle « aucune citation non lue sur la page ». **Limite de
l'instrument** : les pages ont été lues par WebFetch, qui passe par un modèle de lecture et non par le HTML brut. Les
citations sont celles que ce lecteur a rendues ; les plus porteuses (D643-6, D612-23, D636-52, D636-18, D612-36-1,
arrêté infirmier art. 12) ont été relues deux fois ou recoupées, les autres sont à lecture unique. L'Onisep et la
plupart des pages du ministère ont répondu 403, et n'ont donc pas été lues. Aucune durée lue ne contredit la table de
la section 6.2.

| Ligne | Durée | Texte | Citation relevée | Statut |
|---|---|---|---|---|
| BTS | 2 ans | Code de l'éducation, D643-6 ([Légifrance](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027865564/)) | « organisée en un cycle d'études [...] d'une durée de deux ans » | sourcée |
| BUT | 3 ans supposés | D642-66 ([Légifrance](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047695327)) : « 180 crédits européens » | aucune phrase de durée lue (annexes de l'arrêté du 15/04/2022 non reproduites, ministère en 403) | **non sourcée** |
| Licence | 3 ans | arrêté du 30/07/2018, art. 2 (180 crédits) ; etudiant.gouv.fr ([page](https://www.etudiant.gouv.fr/fr/formation-generale-544)) | « structurées en six semestres (3 années universitaires) après le baccalauréat » | sourcée |
| LAS | 3 ans | R631-1 I 1° ([Légifrance](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049907046)) ; arrêté du 04/11/2019, art. 2 | « une formation du premier cycle conduisant à un diplôme national de licence » ; « au cours d'une des trois années d'une formation » | sourcée |
| PASS | 1 an | R631-1 I 2° (même page) | « une année de formation » (le sigle PASS n'est pas dans le texte) | sourcée, réserve sur le sigle |
| CPGE | 2 ans | D612-23 ([Légifrance](https://www.legifrance.gouv.fr/codes/id/LEGIARTI000027864450/2013-08-21/)) ; note SIES 25.10 | « Les classes préparatoires aux grandes écoles sont organisées en deux ans. » | sourcée |
| CUPGE | 2 ou 3 ans selon l'établissement (indices) | aucun texte réglementaire trouvé ; fiche Parcoursup de Paris Cité : « formation sur 2 ans après le bac » | | **non sourcée** |
| Infirmier (IFSI) | 3 ans | arrêté du 31/07/2009, art. 12 ([Légifrance](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000020961044)) | « La durée de la formation est de trois années, soit six semestres » | sourcée |
| Master | bac+4 à bac+5 | D612-36-1 ([Légifrance](https://www.legifrance.gouv.fr/jorf/article_jo/JORFARTI000032587051)) | « 120 crédits européens au-delà du grade de licence [...] organisés sur deux années » | sourcée |
| DTS imagerie médicale | 3 ans | D636-52 ([Légifrance](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042359231)) | « La durée de la formation est de trois années, soit six semestres. » | sourcée |
| DE ergothérapeute | 3 ans | arrêté du 05/07/2010, art. 3 ([Légifrance](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000022447668)) | « trois années, soit six semestres » | sourcée |
| DE manipulateur ERM | 3 ans | arrêté du 14/06/2012, art. 4 ([Légifrance](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000026162488)) | « trois années, soit six semestres » (numéro d'article à relire) | sourcée, lecture unique |
| Orthophoniste | **5 ans** | D636-18 ([Légifrance](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027865389/)) | « comportent dix semestres de formation et se composent de deux cycles » | sourcée : **la correction de la maquette est confirmée** |
| DE psychomotricien | 3 ans | arrêté du 07/04/1998, annexe I ([Légifrance](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000027993563)) | « se déroule sur trois ans » | sourcée |
| Orthoptiste | 3 ans | arrêté du 20/10/2014, art. 1 ([Légifrance](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000029913536)) | « sanctionne trois années d'études après le baccalauréat » | sourcée |
| DE pédicure-podologue | 3 ans supposés | arrêté du 05/07/2012 ([Légifrance](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000026170393)) : « 180 crédits », « semestre 6 » | aucune phrase de durée dans le corps du texte | **non sourcée** |
| DE audioprothésiste | 3 ans | D636-4 ([Légifrance](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027865353/)) | « ont une durée de trois ans » | sourcée |
| DE technicien de laboratoire médical | 3 ans | arrêté du 31/07/2024, art. 12 ([Légifrance](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000050066848)) | « organisée en six semestres » | sourcée (six semestres) |
| École d'ingénieurs | 1-3 ou 1-5 | libellé de type de la base (« recrutement post-bac (bac + 3) » ou « (bac + 5) ») | | sourcée par la base |

**Conséquence, règle K4 appliquée telle quelle** : trois lignes passent en « durée non précisée » tant qu'un texte
n'est pas lu.

| Ligne | Formations | Mesure |
|---|---|---|
| BUT | 131 | `durees.json` |
| CUPGE | 14 | `durees.json` |
| pédicure-podologue | 14 | libellés de `diplome_sante` |

Cela ferait 356 formations sans barre au lieu de 197. Le BUT est l'un des types les plus présents dans les réponses
(la maquette en montre trois).

Deux voies, à trancher par Matteo :
- relire les textes du BUT et de la podologie dans un vrai navigateur. Le ministère et l'Onisep bloquent WebFetch,
  mais pas le navigateur connecté de Jarvis : arrêté du 15/04/2022 et ses annexes pour le BUT, référentiel en annexe de
  l'arrêté du 05/07/2012 pour la podologie ;
- ou admettre « 180 crédits européens = 3 ans » comme source. C'est une déduction : la règle de 60 crédits par année
  n'a pas été relue dans un texte.

Le CUPGE reste en « durée non précisée », faute de durée nationale.

**Décision de Matteo (11155, 02/10, relayée par Jarvis) : voie b.**
- **BUT** et **pédicure-podologue** sont affichés en 3 ans, et la table les marque « déduit de 180 crédits ». Source
  lue par Jarvis dans Chrome le 02/10 : arrêté du 6 décembre 2019, article 17, « parcours de licence professionnelle
  organisés en 180 crédits européens » (le DUT y est « les 120 premiers crédits européens »). Aucun semestre ni aucune
  année n'est écrit dans tout le texte (recherche plein texte de Jarvis). Pour la podologie : arrêté du 5 juillet 2012,
  article 21, « 180 crédits ».
- **CUPGE** : « durée non précisée ».
- **G-P10 amendée** : une ligne est livrable si elle porte une source de l'un de deux types.
  - `texte` : citation officielle de la durée ;
  - `deduction` : déduction déclarée, avec son texte d'appui et la mention affichée « déduit de 180 crédits ».
  Une ligne sans aucune source reste interdite.

## 15. Amendements d'exécution (palier 2, front, 02/10/2026)

1. **Unité nulle dans la base.** Le texte de coût publié par la source (`cout.texte_source`) a `unite: null`. Le
   schéma du front le refusait : le jeu de fiches réelles l'a montré (`src/lib/api/__fixtures__/fiches_reelles.json`
   d'OrientAI_Platform, 2 fiches sur 30). Le schéma de la fiche ramène désormais `null` à `""`. Pour le lot B en prod :
   0 unité nulle dans les trames `formations` des 55 tours réels v2f (relu le 02/10), donc aucune exposition mesurée.
2. **pnpm.** Vercel installe pnpm 10.28.0 (journal de build de la préversion : « Using pnpm@10.x based on project
   creation date »), la CI pnpm 10. Témoin, sur une installation neuve en pnpm 11.25 : `main` échoue
   (`ERR_PNPM_IGNORED_BUILDS`) et réécrit le fichier ; la branche passe (code 0), fichier intact. Sur une
   installation déjà à jour, aucune version ne réécrit : le témoin de la section 8 (« `pnpm install` laisse `git
   status` vide ») ne discriminait pas, et il a été remplacé par celui-ci. pnpm 10.28 affiche encore « Ignored build
   scripts: msw » : c'est un message, le script ne tourne pas.
3. **Latence de la route sur la préversion : non mesurable à ce palier.** `ORIENTIA_API_URL` n'est posée qu'en
   Production côté Vercel (`vercel env ls`, 02/10), et la route n'existe pas encore en prod (#220 non mergée). Deux
   voies, à trancher :
   - poser `ORIENTIA_API_URL` en Preview pour la branche (geste Vercel, sur go). On mesurerait alors le trajet relais
     puis Railway, sur une route qui rend 404, plus les 8,8 à 14 ms de lecture déjà mesurés ;
   - mesurer de bout en bout en prod, juste après le déploiement du back (P5), avant celui du front.
4. **Focus rendu au nom** par un déclencheur mémorisé. Un clic ne donne pas le focus à un bouton sous Safari, donc le
   « dernier élément focalisé » de Base UI ne suffit pas (supposé pour Safari ; mesuré dans jsdom, où le focus restait
   sur `body`).
5. **axe dans jsdom.** Les gardes de focus de Base UI y prennent `role="button"` sans nom, parce que jsdom se déclare
   Safari (`navigator.vendor`, relevé le 02/10). Le test les remet dans leur état non-Safari, celui de Chromium, avant
   axe ; le palier 4 rejoue axe dans un vrai Chromium. Constat au passage : le test axe de la barre latérale mobile
   (`SidebarMobile.a11y.test.tsx`) passe axe sur son `container`, sans le contenu du portail. Il n'a donc jamais
   vérifié la feuille ouverte.

**Décision sur le point 3 (Jarvis, 02/10, Matteo informé) : voie a.** La latence de la route se mesure de bout en bout
en prod au palier 5 : juste après le déploiement du back, avant celui du front. Aucune variable de préversion n'est
posée. L'échéance de 8 s du relais reste supposée d'ici là ; si la mesure du P5 la contredit, elle est corrigée avant le
déploiement du front.

## 16. Amendements d'exécution (palier 3, front, 02/10/2026)

Aucun ne touche un choix de Matteo ni une garantie. Code : OrientAI_Platform #58, empilée sur #57.

1. **Écoles d'ingénieurs, genre de source.** G-P10 admet deux genres, `texte` et `deduction`. La durée d'une école
   d'ingénieurs vient du libellé de type de la base, repris de Parcoursup (« recrutement post-bac (bac + 3) » ou
   « (bac + 5) », 30 et 10 formations, relu le 02/10). Elle est classée `texte`, avec ce libellé pour citation et
   « Libellé du type de formation, Parcoursup (base) » pour référence.
2. **Lien du BUT.** L'adresse Légifrance de l'arrêté du 6 décembre 2019 n'est pas dans la section 14. La ligne porte la
   référence et la citation, sans lien, plutôt qu'un lien deviné. Les 17 autres adresses et les 15 citations de la
   table du front ont été comparées par script à la section 14 : 0 absente.
3. **Rubrique « Durée » dans la fiche.** La section 5.1 ne la listait pas, mais G-P10 exige que la mention « déduit de
   180 crédits » soit affichée, et une durée est un chiffre : elle est donc dans la fiche, avec sa source (« 3 ans après
   le bac », « 2 ans, de bac+4 à bac+5 »).
4. **Poursuites dans la fiche, sur toutes les tailles.** La section 5.1 les réservait au téléphone, la section 5.4 dit
   qu'elles sont « aussi dans la fiche, donc jamais réservées à la souris ». Elles y sont sur ordinateur aussi.
5. **« Retirer » sur téléphone.** La section 5.2 met « Retirer » sur chaque barre d'ordinateur ; la section 5.3 n'en
   parle pas. Sur téléphone, le retrait passe par la fiche (« Enregistrée »), une ligne ne porte qu'un bouton.
6. **Domaine inconnu.** Une formation enregistrée depuis un message d'avant la v1.2, que la route n'a pas encore
   complétée, n'a pas de domaine : elle va dans un dernier couloir « Domaine non précisé », sans barre, jusqu'au
   rafraîchissement. Les 5 domaines de la base sont tous rangés dans les 3 de K2 : ce couloir n'apparaît pas autrement.
7. **Repli.** Sur ordinateur, un domaine de plus de 6 formations ne se replie que s'il occupe plus de 4 rangées
   (« Voir les 0 autres » n'existe pas). Sur le jeu de 30, Informatique (14) et Santé (13) se replient, Maths et
   sciences (3) non.
8. **Thème sombre.** La section 10 prévoit des captures de téléphone « sombre ». Le front n'a pas de thème sombre :
   `.dark` hérite de `:root` (`src/app/globals.css`, relu le 02/10). Les couleurs de domaine n'existent donc qu'en
   clair. À trancher au palier 4 : captures téléphone en clair, ou thème sombre ajouté au lot.
9. **Fil d'Ariane.** La barre du haut affiche « Conversation · Nouveau » sur la page « Mes possibilités » (capture du
   02/10). Comportement préexistant de `TopBar`, hors de ce palier, porté en dette.

## 17. Palier 4 allégé (Matteo, 11169, 02/10/2026)

**Dérogation au verify-kit, décidée par Matteo (11169).** Pour ce lot, ni baselines de régression visuelle ni oracle
vision versionné : Matteo fait lui-même le contrôle visuel. La section 10 est amendée en conséquence. Restent : gate
statique, harness d'interactions, axe dans un vrai Chromium, 0 erreur console, recette de Matteo.

1. **Noms lisibles (voie b).** `src/lib/panneau/noms.ts` d'OrientAI_Platform : une règle par type, appliquée à
   l'intitulé et à la spécialité de la base, sur le modèle de `nom()` de la maquette v1 (« BUT Informatique », « Prépa
   MP2I (...) », « Master MIAGE, ... », « Infirmier (IFSI) »). La fiche garde l'intitulé officiel sous le titre.
   Jeu de test : les 3 945 formations, noms rendus par la route, extraits par `mesures/noms_base.py` (1 231 lignes
   distinctes). Tests sur tout le jeu : aucun nom vide, aucune spécialité perdue, aucun mot de l'intitulé perdu hors
   des mots de type déclarés par règle, « en apprentissage » une fois au plus. Deux limites, mesurées :
   - les sigles sont ceux que la base écrit (MIAGE, MIASHS, PASS, CUPGE, IFSI). « BTS SIO » n'y figure nulle part
     (intitulé, spécialité, filière) : le nom reste « BTS Services informatiques aux organisations », plutôt qu'un sigle
     tapé de mémoire ;
   - les mentions MonMaster sont en capitales sans accents dans la base : « Master Mathematiques appliquees,
     statistique ». Les accents ne se devinent pas.
2. **Thème sombre : hors lot** (11169). Captures et vérification en clair (voir 16.8).
3. **axe dans un vrai Chromium** (`verify/possibilites.verif.mjs`, axe-core 4.11.4, règles wcag2a à wcag22aa et
   best-practice) : 13 passes, états 0, 1, 6, 30 en 1280 et 390 px, panneau ouvert, feuille du panneau et feuille du
   menu sur téléphone : 0 violation. Témoin dans le même run : une image sans alternative posée dans la page est vue.
4. **pnpm.** `packageManager: pnpm@10.28.0`. Mesures du 02/10 : Corepack bascule le pnpm 11 local sur 10.28.0 et
   `pnpm install --frozen-lockfile` y passe sans réécrire `pnpm-workspace.yaml` ni le lockfile (copie jetable) ;
   journal de build Vercel de la préversion (commit 219ab63) : « from package.json#packageManager pnpm@10.28.0 », « Done
   in 1.2s using pnpm v10.28.0 » (au palier 2 : « based on project creation date ») ; CI : `pnpm/action-setup@v4`
   refuse `version: 10` en plus du champ (« Multiple versions of pnpm specified », run 36990987918), `version` est
   retirée du workflow.
5. **Recette de Matteo.** La préversion n'a pas de back (`ORIENTIA_API_URL` en Production seulement, 15.3). Choix de
   Jarvis : captures du harness (13, ordinateur et téléphone, clair) et, sur ordinateur, une ligne à coller dans la
   console qui remplit le stockage avec les 30 instantanés réels. Aucun code de démonstration dans la branche. Sur la
   préversion, la frise se dessine, le panneau dit « Fiche complète indisponible pour l'instant ».
6. **« 0 erreur console » quand la route est en panne : intenable tel qu'écrit.** Chromium journalise de lui-même
   « Failed to load resource: ... 503 » pour chaque réponse en échec du relais : 2 messages sur le parcours sans back
   (mesure du 02/10), aucun venant du code de l'application. La garantie de la section 10 vaut donc pour les parcours
   où la route répond ; route en panne, elle se lit « aucune erreur hors du journal réseau du navigateur ».
   **Décision de Jarvis (02/10, relecture du palier 4) : retenu tel quel.** « 0 erreur console » vaut quand la route
   répond ; route en panne, rien hors du journal réseau du navigateur. La vérification compte ces messages et les
   affiche, elle ne les filtre pas en silence.

## 17. Amendement v1.3 : domaines (marche M2, ordre 2026-10-03-1255, 03/10/2026)

Plan : `docs/domaines/m2/PLAN-M2.md` ; décisions de Matteo : 11295, 11302 et 11307, relayées par Jarvis.

1. **Interface (ajout seul).** Dans la trame `formations` (v1.3) et dans chaque fiche de `GET /v2/fiches`, un bloc
   `domaines` : `{principaux: [{cle, libelle}], secondaires: [{cle, libelle}], double_diplome}`. Il est lu dans la vue
   `rangement_lu` (`src/api/domaines.py`) et n'apparaît que si un rangement principal est relu (P5 du contrat des
   débouchés). Les 12 clés sont celles de `data/reference/domaines/affichage.csv`. Le champ `domaine` (5 valeurs) reste,
   pour les messages et les favoris déjà stockés.
2. **Rétrocompatibilité.** `FormationBlocSchema` et le schéma de `/v2/fiches` sont en `passthrough` : le front de prod
   garde la clé sans effet. Vecteur V17 : le flux V16 avec le bloc, rejoué octet pour octet par la route
   (`tests/api/test_forme_route.py`). Côté front, le test de V17 est le même que celui de V16 : lu par le client de
   prod, et levier `.strict()` qui le fait rougir. C'est la preuve que le back de M2 se déploie seul.
3. **Garantie G-P11 : aucun rangement non relu n'est affiché.** Levier : une copie de la base où un rattachement, un
   libellé ou un rangement principal repasse « propose » ; la fiche n'a plus de bloc (`tests/test_domaines.py`,
   `test_p5_un_rangement_non_relu_ne_s_affiche_pas`, avec son témoin positif sur la base propre).
4. **Garantie G-P12 : un secondaire ne répète jamais un principal** (vérifié sur les 3 945 fiches de la base).
5. **Libellés d'interface relus par Matteo (11313, relayé par Jarvis)** : « Avec aussi : » (secondaires) et
   « Double licence : A et B », dans l'ordre de l'intitulé (« Mathématiques / Informatique » : « Double licence :
   Maths et Informatique »). Pour les deux doubles diplômes d'école (psup:31250, psup:42873), le front écrit « Double
   diplôme : A et B », variante non soumise en tant que telle. Teintes : celles des captures, gardées (11313).
6. **Poursuites** : seulement entre formations qui partagent un domaine principal (11313).
7. **Front (palier suivant)** : la frise range par domaine principal (une double licence dans ses deux couloirs, comptée
   une fois), les filtres et le panneau suivent les 12 libellés, avec les secondaires en « Avec aussi : » ; sans bloc,
   le champ `domaine` comme avant.
8. **Le cerveau ne change pas** : `src/v2/` intact, `src_v2_sha` 54c2ee199c5c ; `src/api/` n'entre pas dans cette
   empreinte.

