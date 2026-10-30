# Contrat du lot Dauphine (v0.4, 30/10)

Ordre 2026-10-30-0840. Décisions : Matteo 13835 (U2 = C, U5 = C, U8 = A, plafond 16,50 USD, témoin corrigé), Jarvis
30/10 (U3 = A, U4 hors lot). Phase 0 : `../PHASE0-lot-dauphine.md`. Branche `feat/dauphine-lot`.
Ce contrat dit ce que le lot écrit dans la base, ce que les outils en rendent, ce qu'il refuse, et comment chaque garde
se prouve. Les trois accords de la section 8 sont rendus (Jarvis, 30/10) : le schéma est élargi, le front reste en
F2 dans ce lot, et le prompt est accordé sous le nom v10.

## 1. Périmètre

| Entre dans le lot | Reste dehors |
|---|---|
| 21 fiches présentes : valeurs du site (UE, prérequis, capacité, ECTS, langue, régime, stage, alternance) | Frais (U4) |
| 130 fiches neuves rattachées à une clé nationale (U2 = C, lecture (a) arbitrée par Jarvis le 30/10) : 117 par la ligne InserSup de leur mention, 13 M2 par le M1 de leur mention présent en base et relié par le site ; liste extraite par `scripts/universites/dauphine_fiches_neuves.py` dans `lot/fiches_neuves.json` | 12 formations sans clé (certificat, 2 magistères, Research in Management M1 et M2, 5 L2 et 2 L3 non rattachées) : citées par leur nom et leur URL dans les suites, sans fiche ; l'extension à la clé de la L1 pour une L2, l'option (b), est refusée parce que c'est une règle neuve |
| Poursuites du site, fiche vers fiche (L1, L2, L3, M1, M2) | 375 métiers en texte libre des onglets carrières |
| 63 fiches métier du site : 26 reliées après relecture, 37 nœuds « selon l'université » (U5 = C, relecture du 30/10) | Correctif général « après une L1 » pour les licences nationales (B325, mesuré à l'éclaireur seulement) |
| Une ligne `source` par page lue (U3 = A) | Recollecte : le cache du 22/10 suffit (44 Mo, 983 pages, `~/.cache/orientia-universites/dauphine/`) |

Les données sont celles du 22/10 : chaque valeur garde sa date de consultation (`consulte_le` de l'inventaire). Aucune
requête vers le site pendant le lot. S'il en fallait une, elle serait annoncée avec son budget de requêtes.

## 2. Ce qui change dans le schéma (`src/base_c/__init__.py`)

U3 = A tient : la provenance ne change rien au schéma. **U2 = C, si** : une fiche neuve doit vivre dans la table
`formation`, puisque `lire_fiche`, `trouver_formation`, le panneau et `GET /v2/fiches` lisent cette table, et deux
contraintes la ferment aujourd'hui :

| Contrainte | Aujourd'hui | Après le lot |
|---|---|---|
| `formation.espace` (CHECK) et `ESPACES` | `psup`, `psup_app`, `mm` | + `univ` |
| `lien.nature` (CHECK) | 11 natures | + `poursuite_site` |

Pourquoi une nature neuve plutôt que `poursuite_possible` : les 49 liens `poursuite_possible` vont d'un diplôme
national vers une étape (CAPES, CRPE, doctorat), et la vue `etape_lue` (`src/collect/graphe_metiers.py:730`, lue
par `src/v2/metiers.py:1123`) prend TOUS les liens de cette nature, sans filtre sur le type de la cible (lu le 30/10). Y mêler des liens fiche vers
fiche ferait entrer les formations de Dauphine dans la logique des étapes sans que personne ne le voie. La base se
reconstruit à chaque version : il n'y a pas de migration, seulement la chaîne `SCHEMA`.

## 3. Ce que le lot écrit

### 3.1 Sources (U3 = A, U8 = A)

Une ligne par page dont une valeur est tirée :
- `source_id = site:dauphine:<10 premiers caractères hex du sha256 de l'URL>` ;
- `url` : l'URL normalisée de la page, `collecte` : la date UTC de `consulte_le`, `sha256` : celui de la page en cache ;
- `niveau = 'etablissement'`, `licence_statut = 'ouverte_info_publique'`, `licence_etablie = 0` ;
- `licence_motif` : « SUPPOSÉ : information publique d'une administration (CRPA), même statut que les sources
  établissement (D3 du 02/10), à confirmer » ;
- `libelle` : « Université Paris Dauphine - PSL, page <intitulé de la fiche> (<onglet>) ».

Le nombre de lignes se mesure à la construction et s'écrit au manifeste (de l'ordre de 1 000 pour les fiches gardées).

### 3.2 Fiches neuves (U2 = C)

- `id = univ:d<10 caractères hex>`, dérivé de l'URL de la fiche. La forme `^(psup|psup_app|mm):[A-Za-z0-9]{1,24}$`
  de `src/api/fiches.py` (FORMAT_ID) s'élargit à `univ`.
- `espace = 'univ'` ; `identifiant_source` = le chemin de l'URL ; `intitule` = l'intitulé du site, à la lettre ;
  `etablissement` = « Université Paris Dauphine - PSL » ; `uai = 0750736T`, ou l'UAI du campus pour Madrid et Londres ;
  `lien_officiel` = l'URL de la fiche ; `derniere_session = '-'` (`SANS_SESSION`).
- `type` : `licence` (L2, L3), `master` (M1 et M2 de diplôme national), `autre` (diplômes d'établissement valant grade
  de master, magistères). `type_libelle` reprend le type de diplôme lu sur la fiche (« Diplôme de grand établissement
  conférant le grade de Licence »).
- `domaine` : celui de la clé de rattachement (M1 de la mention, ou diplôme national par le RNCP ou InserSup), par les
  règles de rangement existantes. **Une fiche dont le domaine ne se calcule pas est refusée, pas devinée** ; son compte
  s'écrit au manifeste.
- `lieu` : la commune du campus lue sur la fiche (Paris, Madrid, Londres), sinon celle de l'UAI.
- Lien `releve_de` vers la clé nationale : `dn:master:<mention>` (RNCP de l'onglet carrières, 38 fiches le 22/10), ou
  la fiche `mm:` du M1 de la mention. Ce lien garde la clé, et c'est lui qui fait naître la fiche (U2 = C) : **une fiche
  sans ce lien n'est pas écrite.**
- La liste des 130 fiches s'extrait par script (règle 13 (iii)) : `lot/fiches_neuves.json`, comptes par voie et par
  année. Le compte construit doit valoir 130, et un écart se lit dans le rapport, pas dans un seuil relâché. Le phase 0
  annonçait 117 : mon compte ne prenait que la clé InserSup, alors que l'option C écrite incluait le M1 de la mention.
  Correction signalée à Jarvis et relayée à Matteo.

### 3.3 Valeurs du site

Pour les 21 présentes et les fiches neuves, avec `portee = 'universite'` et `source_id` = la page de l'onglet d'où vient
la valeur :

| Champ (neuf) | Type | Origine dans l'inventaire |
|---|---|---|
| `site_programme_ue` | texte (intitulés séparés, nombre d'UE) | `programme_ue` |
| `site_prerequis` | texte | `admission_prerequis` |
| `site_capacite` | nombre | `capacite` |
| `site_ects` | nombre | `ects` |
| `site_langue`, `site_regime`, `site_stage` | texte | blocs de caractéristiques |
| `site_alternance` | texte | `alternance` |
| `site_candidature` | texte (plateforme et dates) | `plateforme_candidature`, `calendrier_dates` |

Préfixe `site_` : une valeur du site **ne remplace jamais** une valeur nationale du même sens. MIAGE M1 garde ses
72 places MonMaster et reçoit à côté `site_capacite = 80`, chacune avec sa source (U7). Chaque champ neuf a sa ligne dans
`champ`, avec `ne_dit_pas` : « chiffre de l'université, pas un chiffre national ».

### 3.4 Poursuites (`poursuite_site`)

- De : une fiche `psup:` présente (L1) ou une fiche `univ:`. Vers : une fiche `univ:`, une fiche `mm:` présente, ou,
  pour les 25 sans clé, un nœud `diplome_etablissement` qui porte seulement le nom et l'URL.
- Tirées de l'onglet poursuite d'études (`poursuite_liens_internes`) ; `statut = 'valide'`, `regle_id =
  'site_dauphine_poursuite_2026'`, `preuve` = l'URL de la page, `source_id` = cette page.
- `ordre` : l'année de la cible (L2 = 2, L3 = 3, M1 = 4, M2 = 5), pour que `suites` rende la chaîne dans l'ordre.

### 3.5 Métiers (U5 = C)

- **Relecture des 63 fiches**, et pas seulement des 20 : la correspondance automatique du 22/10 se trompait dans les
  deux sens (« actuaire » classé absent alors que la base a « actuaire »). Elle est consignée dans
  `lot/metiers_relus.csv`, produit par `scripts/universites/dauphine_metiers_relus.py`, qui refuse une fiche ou un
  métier inconnu. Résultat du 30/10 : **26 fiches reliées (27 liens)**, chacun motivé par le libellé ou l'alias Onisep
  de la base, et **37 fiches sans correspondance**.
- **37 nœuds** `metier`, `noeud_id = met:site:dauphine:<slug>`, `libelle` = le nom de la fiche du site, et
  `attributs_json` porte `{"selon": "Université Paris Dauphine - PSL", "url": ...}`. Pas de ROME, aucun chiffre.
- Liens `accessible_avec` de la fiche (M2 surtout) vers le métier, `source_id` = la page carrières. Contrairement aux
  liens Onisep, ils partent d'une fiche et non d'un diplôme national : `metiers` doit le dire, « selon l'université ».

## 4. Ce que rendent les outils (`src/v2/outils.py`, zone de Claudette 2 : annonce avant la première édition)

| Outil | Changement | Témoin |
|---|---|---|
| `suites` | Une fiche qui porte des `poursuite_site` rend sa chaîne par année : « Selon l'Université Paris Dauphine - PSL : après la L1 Mathématiques-Informatique, 2e année : ... ; 3e année : ... ; puis ... », avec un identifiant par fiche et l'URL de la page. B326 : sans suite, la raison donnée est la vraie (« formation valant grade de licence, sans diplôme national »). Les suites officielles d'une licence nationale ne changent pas. | B324 rejoué : psup:25821 rend les 2 L2 et les 3 L3 sous leurs intitulés exacts ; psup:10001 garde 59 |
| `lire_fiche` | Les champs `site_*`, sous un titre « Selon l'université », avec leur source. | Fiche MIAGE M1 : 72 (MonMaster) et 80 (site) côte à côte |
| `trouver_formation`, `chercher_formations`, `chercher_masters` | Index de l'espace `univ`. Les types et le domaine passent par les mêmes filtres. | Test d'accès R0 (section 6) |
| `metiers` | Fiche `univ:` ou présente : métiers « selon l'université » et métiers reliés. | M2 IASD : métiers cités, marqués « selon l'université » |
| Vérificateur, désignation | Un `[[univ:...]]` est un identifiant reconnu. | Tests hors ligne |

## 5. Prompt (v9) et front

- **Prompt v10** (nom donné par Jarvis le 30/10 : la v9 existe sur `feat/verificateur-chiffres`, la branche de Claudette 2 ; le fichier est écrit depuis la v8 à l'octet, plus cette seule règle) : une règle de formulation, « une donnée marquée selon l'université se dit comme telle, jamais comme un
  chiffre national ni comme une donnée de Parcoursup ou de MonMaster ». Le sha est figé et le fichier lu au démarrage :
  il faut donc un nouveau fichier, `CHEMINS`, le `Dockerfile` (COPY), le `.dockerignore` et les empreintes attendues
  (CLAUDE.md du dépôt, section 4). B325 n'y entre pas : il se mesure d'abord.
- **Front** (`~/projets/OrientAI_Platform`, autre dépôt) : `plateforme` est une énumération fermée
  (`z.enum(["parcoursup", "monmaster"])`, dans `src/lib/api/fiches-schemas.ts:22` et `src/lib/api/forme-schemas.ts:60`).
  Une fiche `univ:` posée dans une trame `formations`, ou rendue par `GET /v2/fiches`, ne passerait pas la validation.
  **F2 accordée** : le back ne pose aucune fiche `univ:` dans une trame ni dans `GET /v2/fiches`, et Claire les cite par
  leur nom avec un lien vers le site. F1 viendra au lot suivant.
- **Les champs `site_*` ne sont pas dans le panneau**, même pour les 21 fiches présentes. `GET /v2/fiches` ne lit que
  la liste blanche `RUBRIQUES` (`src/api/fiches.py:36-51`, filtre `champ IN CHAMPS_LUS` aux lignes 209-210). Claire les
  lit par `lire_fiche`. Formulation relayée à Matteo (13842).

## 6. Tests et preuves

- **R0 test d'accès, gratuit, avant le code des outils** (règle de couverture du 08/10). Tableau croisé de 4 types neufs
  (L2, L3, M2 national, grade master d'établissement), 4 outils d'accès et 4 formulations d'élève (intitulé complet, sigle
  ou nom court comme IDD, MIDO ou MIAGE, « c'est quoi X », « X ça mène où »). Une case rouge bloque le code.
- **Gardes et leviers de falsification** (règle 9), chacun avec un test qui doit rougir sous son levier
  `ORIENTIA_SABOTAGE_DAUPHINE` :
  - `sans_url` : une valeur `site_*` écrite sans source de page ;
  - `ecrase_national` : une valeur `site_capacite` qui remplace la capacité MonMaster ;
  - `fiche_sans_cle` : une fiche `univ:` écrite sans `releve_de` ;
  - `ordre_perdu` : `suites` rend la chaîne sans l'ordre des années ;
  - `selon_absent` : un métier du site rendu sans la mention « selon l'université » ;
  - `univ_dans_etapes` : une fiche `univ:` ou un lien `poursuite_site` qui entre dans la vue `etape_lue` (demande de
    Jarvis, accord 1) ;
  - `univ_en_trame` : un identifiant `univ:` dans une trame `formations` ou dans la réponse de `GET /v2/fiches` (demande
    de Jarvis, accord 2, F2).
- **Diff de base** : `docs/v2/mesures/diff_bases.py`, table par table, contre la v2s (a54f69f9a042). Seuls les ajouts
  voulus apparaissent. Construction avec `--corpus` lu dans `entrees.corpus` du manifeste de la v2s.
- **Construction et suites lourdes : au tour de Jarvis**, avec un `basetemp` dans le scratchpad, et un commit avant
  chaque geste lourd.

## 7. Recette (plafond 16,50 USD, Matteo 13835)

Voir `../PHASE0-lot-dauphine.md`, section 4 : R0 (0), R1 éclaireur Dauphine (plafond 3,00, avec la question L1 MIDO et
la même question sur une L1 nationale pour B325), R2 non-régression côté v2t contre la référence v2s du 29/10
(plafond 8,00), R3 rejeu ciblé alterné conditionnel (plafond 5,50). Une règle de banc est écrite avant le banc, et aucun
appel payant n'est fait sans le go relayé par Jarvis.

## 8. Accords (rendus par Jarvis le 30/10)

1. Schéma : **accordé**.
2. Front : **F2** dans ce lot, F1 au lot suivant, sauf objection de Matteo.
3. Prompt : **accordé sous le nom v10**. `src/v2/prompt.py` sera édité des deux côtés : j'annonce mon édition.

Texte de la demande :

1. **Schéma** : élargir `formation.espace` à `univ`, et `lien.nature` à `poursuite_site` (section 2). C'est une
   modification structurelle, qui s'escalade selon le contrat de confiance. C'est la conséquence directe de U2 = C : sans
   elle, les fiches neuves n'existent pas pour les outils.
2. **Front**, deux options :
   - **F1** : PR dans OrientAI_Platform, avec une `plateforme` « universite », le panneau qui affiche « selon
     l'Université Paris Dauphine - PSL » et le lien vers le site. Le déploiement Vercel se fait sur go.
   - **F2** : le back ne pose aucune fiche `univ:` dans une trame ni dans `GET /v2/fiches`. Claire les cite par leur nom
     avec un lien vers le site, sans panneau, et le front ne change pas.

   **Recommandation : F2 dans ce lot, F1 en lot suivant.** Le front ne bloque pas la recette, et le panneau des fiches
   universitaires se conçoit une fois pour toutes les universités. Le coût : pas de panneau pour les fiches neuves de
   Dauphine en attendant.
3. **Prompt v9** : un fichier neuf, avec l'image et les empreintes à jour (section 5). Il est mesuré par R1 et R2.

## 9. Conception corrigée après la première construction (v0.3, accord de Jarvis le 30/10)

La première construction (30/10, 227 s, 2,86 Go) a été **refusée** par cinq contrôles existants. Aucun n'a été assoupli.
Règle de Jarvis : une donnée « selon l'université » n'emprunte jamais une nature ou un périmètre réservé au national ;
elle prend une nature ou une portée propre, sans exception dans un contrôle.

| Contrôle rouge | Cause | Ce que l'élève aurait vu si on passait outre | Correction |
|---|---|---|---|
| T-METIER-NATURE, T-METIER-NOMS, T-METIER-RELU | Nœuds `metier` « selon l'université » et liens `accessible_avec` partant d'une fiche, alors que le contrat Métiers v0.4 réserve les deux à l'Onisep et au chemin diplôme national vers métier | L'outil `metiers` aurait rendu des intitulés de la page carrières de Dauphine comme des métiers des sources officielles, liés à la fiche comme une condition d'accès relue | **A** : aucun nœud ni lien métier. Deux valeurs sur la fiche : `site_metiers` (noms tels que la page de la FORMATION les cite, `liens_fiches_metier`) et `site_metiers_onisep` (libellé Onisep exact des métiers relus). Elles ne sont posées que là où la page de la formation cite des métiers. La L1 MIDO n'en porte aucune |
| T-FIL-PERIMETRE, T-ECO-PERIMETRE | Les fiches `univ:` portaient un domaine national et un `rangee_dans` national | Une recherche par domaine aurait mêlé les diplômes d'établissement de Dauphine aux masters MonMaster, sans distinction ; le fil des maths aurait compté des masters du site comme figurant sur la liste officielle | **B** : `formation.domaine = 'site_universite'`, aucun `rangee_dans`. Le domaine de la clé est écrit dans `domaine_regle` (« SITE:eco_gestion par secteur InserSup 31 (...) »). `src/v2/perimetre.py` le traite comme `non_precise` : hors de la phrase et des rattachements |
| (aucun, prudence) | `releve_de` visait la fiche `mm:` du M1 pour les 13 M2 | Sans objet | **C** : un nœud `diplome_etablissement` par page de mention du site, qui porte le M1 présent en identifiant `m1_present` |

Conséquences assumées, au BACKLOG pour F1 (B329) :
- une fiche `univ:` ne sort pas d'une recherche par domaine. Elle est trouvable par son nom, par `suites` depuis la L1 et
  les M1 présents, et par `lire_fiche` ;
- le compte « Je connais N formations » de la fiche de Claire (`connaissance.compte_base`) ne compte pas les fiches du
  site. Le compte servi ne change pas ;
- prompt v10 : la règle « selon l'université » couvre les métiers cités par l'université (lus par `lire_fiche`), sans
  rouvrir B325. Le critère de l'éclaireur : après la L1 MIDO, Claire donne les poursuites L2 puis L3 et ne liste pas de
  métiers.

## 10. Deuxième construction refusée (v0.4, accord de Jarvis le 30/10)

Deux autres contrôles existants ont rougi (238 s, 2,87 Go) : les cinq de la section 9 étaient verts.

| Contrôle rouge | Cause | Ce que l'élève aurait vu si on passait outre | Correction |
|---|---|---|---|
| T-COHERENCE | `diplome_etablissement` est le type du rattachement InserSup (clé fine et même établissement exigées). Je l'avais emprunté pour les formations sans clé (nœud nom + URL, contrat 3.4), pour les mentions (C) et pour les clés InserSup | « Après la L1 Talents : L2 Talents » présentée comme une suite reliée à un diplôme contrôlé, alors qu'aucune fiche n'existe ; des nœuds du site pris pour des diplômes InserSup | Les 12 formations dehors n'ont ni nœud ni lien (U2 lu en (a)). Les liens perdus sont comptés (`poursuites_vers_formation_dehors`). Les clés deviennent des IDENTIFIANTS de la fiche (`cle_insersup_site`, `cle_mention_site`, page en source) : plus de `releve_de` ni de nœud de diplôme pour le site. T-UNIV-CLE porte sur l'identifiant |
| T-PRINCIPAL | Toute fiche a un rangement principal (sauf l'échappatoire nommée `domaine_non_precise`, B263, non empruntée) | Une fiche sans rangement est une forme que le reste du code ne connaît pas | Branche propre `dom:site` : racine `dom:site:dom:universite`, poste `dom:site:universite` (rangement principal exact, règle `site_dauphine_2026` dans `graphe_domaines.EXACTS`), affichage `dom:aff:site_universite` « a_relire », lien `affiche_comme` « propose » sous une règle à part (`site_dauphine_affichage_2026`, hors de EXACTS). `rangement_lu` ne garde que les affichages exacts ou valides : 0 fiche `univ:` dedans, mesuré sur la base miniature, avec un témoin positif à 130 quand l'affichage est rendu valide |

Effets à vérifier sur la construction complète : 0 fiche `univ:` dans `rangement_lu`, 0 phrase de périmètre nouvelle,
alarme « libellés d'affichage à relire : 1 » (B330).

