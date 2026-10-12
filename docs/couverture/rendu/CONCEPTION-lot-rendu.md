# Lot « rendu propre » : mesure, causes et conception (phase 1)

Ordre 2026-10-12-1535 (go de Matteo 12151, plan validé en 12097). Branche `feat/rendu-propre`, worktree
`~/projets/OrientIA-wt-rendu` (depuis `origin/main` 3882b0fd). Phase 1 seulement : aucun code de prod, aucun appel
payant, rien en prod. Les décisions D de la section 6 attendent le go de Matteo.

## 1. Résumé

- Les défauts de forme de la famille B40 viennent du **rendu**, pas du modèle : sur chaque cas archivé, le brouillon
  est complet et le trou apparaît à l'étage du rendu (section 3). Deux mécanismes distincts : le retrait d'un marqueur
  de désignation qui tenait la place d'un nom (B28, B40, B51) et le retrait de citations séparées par des virgules
  (B52).
- B20 (sources ou limite doublées) vient du **modèle**, qui imite au 2e tour ce que le rendu a ajouté au 1er ; B57 vient
  d'une **étiquette du code** ; B69 et B65 viennent de la **donnée** (libellé de la base recopié).
- Fréquence sur la version servie (v2i), tours dont le texte d'avant rendu est archivé : trous de désignation 13 sur
  684, séparateurs de citations 5, sources ou limite doublées 9, libellé brut de prédécesseur 13, désignation invalide 7.
- Les correctifs de B28, B40, B51, B52, B20 et B57 sont déterministes et se prouvent par rejeu des archives, sans banc
  payant. Seul B69 (et B65) changerait ce que lit le modèle : reco de le reporter au lot de gel du contenu (D5).

## 2. Mesure

Scripts rejouables, lecture seule, hors ligne (`unshare -rn`), dans `docs/couverture/rendu/mesures/` :

| Script | Sortie | Ce qu'il mesure |
|---|---|---|
| `archives.py` | - | lecture commune des trois formats d'archives (banc hors ligne, lanceur multiversion, flux de l'API) |
| `mesure_rendu.py` | `mesure_rendu.json` | défauts par tour, étage d'apparition, toutes versions et dernière version de chaque question, témoins |
| `b57_etiquettes.py` | `b57_etiquettes.json` | étiquettes d'étape de `metiers` et `suites`, appels archivés rejoués sur la base de prod |
| `prototype_rejeu.py` | `prototype_rejeu.json` | portée des deux correctifs du rendu (P1, P2), avant/après de chaque tour changé |

Commandes (depuis la racine du worktree, base de prod 9b47dad5f5e5 en lecture) :

    PYTHONPATH=. python docs/couverture/rendu/mesures/mesure_rendu.py --sortie docs/couverture/rendu/mesures/mesure_rendu.json
    PYTHONPATH=. unshare -rn python docs/couverture/rendu/mesures/b57_etiquettes.py --base <base> --sortie ...
    PYTHONPATH=. unshare -rn python docs/couverture/rendu/mesures/prototype_rejeu.py --base <base> \
        --mesure docs/couverture/rendu/mesures/mesure_rendu.json --sortie ...

**Périmètre** : les 2 130 tours du cerveau v2 (versions `v2*`) de `results/`, dédoublonnés (une copie pour le juge ne
compte qu'une fois), dont 1 925 avec le texte d'avant rendu (`reponse_brute` ou trace) et 179 passés par l'API (texte
affiché seul, cause non attribuable). 961 questions distinctes ; « dernière version » = le tour le plus récent de chaque
question (texte, rang dans la conversation). Hors périmètre : 2 699 tours de modèles d'avant le cerveau v2 (bancs
d'étape D et E, v1), qui n'ont pas de rendu à marqueurs.

**Règles de détection** : écrites en tête de `mesure_rendu.py`, avant les comptes. Les deux règles de cause, lues sur le
texte d'avant rendu :
- **trou de désignation** : un groupe `[[psup:...]]` / `[[mm:...]]` en position de nom (à sa gauche, rien de nominal :
  début de ligne ou puce, ponctuation `( : , ; — –`, ou mot-outil ; à sa droite, pas de nom en majuscule), ou coordonné
  à un tel groupe (« [[a]] et [[b]] ») ;
- **séparateur de citations** : deux marqueurs séparés par `,` ou `;`.

### 2.1 Comptes

| Défaut | Toutes versions | v2i | Dernière version | Étage d'apparition |
|---|---|---|---|---|
| B28, B40, B51 : trou de désignation | 16 / 1 925 | 13 / 684 | 5 / 908 | rendu (16 sur 16) |
| B52 : séparateur entre citations | 10 / 1 925 | 5 / 684 | 6 / 908 | rendu (10 sur 10) |
| B20 : « Sources » ou limite doublées | 12 / 1 925 | 9 / 684 | 4 / 908 | modèle (12 sur 12, jamais au 1er tour) |
| B21 : désignation invalide | 7 / 1 925 | 7 / 684 | 0 / 908 | modèle (identifiant collé) |
| B69 : libellé brut de prédécesseur | 13 / 2 130 | 13 / 719 | 0 / 961 | donnée recopiée par le modèle (12) ; API (1) |
| B65 : « l'étape B-1 » | 0 / 2 130 | 0 | 0 | exposé 39 fois par un outil, recopié 0 fois |
| B57 : « aucun ... dans ma base » sur contenu servi | 3 appels distincts sur 121 | | | code (étiquette) |

La « dernière version » sous-estime les défauts actuels : 908 questions n'ont été jouées que dans une version ancienne
(v2e6, v2f), et le code du rendu en cause n'a pas changé depuis. Le chiffre qui décrit la prod est la colonne v2i.

**Identifiant affiché** (7 tours, v2h et v2i du 07/10) : `[[Ministère ...]]`, `[[m-039a9a23 → m-65e03a10]]` ; corrigé
le 07/10 par `normaliser_crochets` (test `tests/test_couverture_correctifs_rebanc.py`), 0 depuis. Hors de ce lot.

### 2.2 Témoins positifs

Chaque exemple cité par l'ordre et le BACKLOG est retrouvé par sa règle (sinon le script sort en échec) :
B28 (M2 « Cannes ( et) », M5 « (5 places) et (5 places) »), B40 (P2 « c'est. », P10 « est ici :. »), B51 (S1),
B52 (S9 « ,,. », S12 « ,. »), B20 (M3 sources, N4 limite), B21 (Q2 `mm:1703353XIGN6`), B69 (N1 du rebanc insertion),
et B65 par contrôle positif sur la raison réelle de la base (`src/collect/base_etape_c.py:821`), puisque son compte
est nul.

### 2.3 Contre-vérification par le texte affiché

Quatre signatures lues sur le texte affiché (parenthèse creuse, phrase creuse, ponctuation orpheline, liste sans
libellé) donnent un contrôle indépendant des règles de cause : 17 tours portent une signature apparue à l'étage du
rendu, et **les 17 sont expliqués** par un trou de désignation ou un séparateur de citations (0 non expliqué). Les 14
signatures attribuées au modèle sont des faux positifs de la signature, lus un par un (« Les voici, avec ... », « mieux
c'est. ») : du français correct.

## 3. Causes

Établies en comparant, pour chaque tour, le brouillon final du modèle, le texte après nettoyage (`reponse_brute`) et le
texte affiché.

| Défaut | Cause | Mécanisme |
|---|---|---|
| B28, B40, B51 | **rendu** | Le modèle écrit le marqueur à la place du nom (« Cannes ([[psup:36480]] et [[psup_app:48660]]) », « c'est [[psup:8182]]. ») au lieu de « juste après le nom » (prompt v4). Le brouillon désigne bien la fiche ; `designation.retirer` ôte le marqueur et ne met rien à sa place. |
| B52 | **rendu** | Le modèle sépare ses citations par des virgules (« pas [[s-a]], [[s-b]], [[s-c]]. »). Le groupe de `rendre_citations_v06` (et de `designation.retirer`) n'admet que des blancs entre marqueurs : chaque marqueur part, les virgules restent (« pas,,. »). |
| B20 | **modèle, induit par le rendu** | L'historique garde la réponse rendue ; au 2e tour le modèle réécrit un bloc « Sources : » et une phrase de limite, et le rendu ajoute les siens. Le bloc du modèle n'est pas une copie : en M3, la ligne InserJeunes (attribution des chiffres d'insertion) n'est que dans le bloc du modèle. |
| B21 | **modèle** | Identifiant collé de deux fiches (Le Mans + Bordeaux), jamais rendu par un outil ; le rendu le retire, rien de faux pour l'élève, mais pas de carte. |
| B57 | **code** | `phrase_resultat` dit « aucun métier relié » / « aucune suite connue » quand `meta["nb"]` vaut 0, alors que la chaîne santé (sage-femme, kiné) et la fiche d'un CUPGE servent des enregistrements citables. |
| B69 | **donnée** | Libellé de ligne construit par `src/collect/insertion.py:315` (« prédécesseur du BTS X, dernière session en N ; arrêté du ..., art. 5 »), rendu par `lire_fiche` et recopié par le modèle dans 12 tours sur 74 où l'outil l'a servi (16 %). Juste, illisible. |
| B65 | **donnée** | Raison « l'étape B-1 couvre le post-bac » (`base_etape_c.py:821`), servie 39 fois, jamais recopiée. Risque, pas défaut observé. |

Le nettoyage (`retirer_phrases`) n'a créé aucun défaut mesuré : 0 signature à l'étage du nettoyage.

## 4. Correctifs proposés

Principe (Matteo 11833, 11060) : le rendu dit ce que le brouillon dit, sans trou ni ajout ; aucun correctif du prompt,
aucune phrase écrite par le code dans la prose.

- **R1, trou de désignation (B28, B40, B51)** : un groupe de désignation en position de nom est remplacé par le nom de
  sa fiche, celui de la carte du front (`forme.nom_affiche` + option si l'intitulé ne la dit pas), plusieurs noms joints
  par « , » et « et ». Les autres groupes sont retirés comme aujourd'hui. C'est le brouillon qui désigne la fiche : le
  rendu écrit son nom au lieu de l'effacer. Libellé : voir D1.
- **R2, séparateurs (B52)** : des marqueurs séparés par `,` ou `;` forment un seul groupe, dans `rendre_citations_v06`
  et dans `designation.retirer` (une citation rendue l'est une fois, le séparateur part avec le groupe).
- **R3, sources et limite (B20)** : un bloc « Sources : » final écrit par le modèle est fusionné avec celui du rendu
  (lignes identiques dédoublonnées, aucune ligne perdue) ; la phrase de limite n'est ajoutée que si le texte n'en dit
  pas déjà une (« se limite aux formations de ma base »). Alternative à la cause racine : D3.
- **R4, étiquette (B57)** : quand l'outil a servi des enregistrements avec un compte nul, l'étiquette dit ce qui a été
  servi (« voie d'accès au métier trouvée » pour la chaîne santé, « suite déclarée par l'établissement » pour un CUPGE)
  au lieu de « aucun ». Libellés exacts : D4.

### 4.1 Faisabilité mesurée (prototype hors code de prod)

`prototype_rejeu.py` applique R1 et R2 aux 1 925 textes d'avant rendu :
- R1 change **exactement** les 16 tours à trou, et aucun autre ; R2 change exactement les 10 tours à séparateur.
- Relecture des 32 groupes remplacés : 30 vrais trous, 1 cas limite (« par exemple [[psup:10118]] à Bressuire » se lit
  sans trou), 1 nom redondant (« sciences infirmières [[a]] (22 places) et [[b]] » : la coordination fait nommer
  [[a]], dont l'option était déjà dite). Aucun nom faux : chaque nom est celui de la fiche désignée par le brouillon.
- Limite visible du libellé de la base : les intitulés Parcoursup sont longs (« BTS - Production - Cybersécurité,
  Informatique et réseaux, ELectronique - Option A : ... »), et `_option` répète la spécialité quand la casse diffère
  de l'intitulé. D'où D1.

Avant/après des 16 tours : `prototype_rejeu.json`, champ `avant_apres_P1`. Exemple (S1, rebanc PASS/LAS) :

> avant : « Trois autres PASS existent, que je n'ai pas détaillés : (40 places, 27 %), (22 places, 17 %) et (70
> places, 10 %). »
> après : « ... : Licence - Parcours d'Accès Spécifique Santé (PASS) (option Economie et gestion) (40 places, 27 %),
> Licence - Parcours d'Accès Spécifique Santé (PASS) (option Sciences infirmières) (22 places, 17 %) et ... »

## 5. Preuve en phase 2 et critères de sortie

1. **Rejeu à l'octet des archives** (le code corrigé contre le code de `main`, mêmes entrées, chaîne de rendu entière
   par le rejeu des outils de `docs/metiers/mesures/rejeu_banc_0710.py`) : les tours dont le texte affiché change sont
   exactement les tours touchés de la section 2.1 (16 + 10 + 12, intersections comptées une fois), aucun autre ;
   après correctif, 0 signature à l'étage du rendu, 0 trou, 0 séparateur.
2. **Témoins** : les 11 tours d'archive de la section 2.2 deviennent des tests sur le tour réel, rouges sous leur levier
   (`ORIENTIA_SABOTAGE_V2`, un par correctif), verts sans.
3. **B57** : rejeu des 121 appels distincts, 3 étiquettes changées, 118 identiques.
4. **Garanties existantes** : G1 (aucun marqueur affiché), désignation lue sur le texte final, citations rendues ;
   suite complète hors ligne verte (`-o tmp_path_retention_policy=none`, sonde disque).
5. **Aucune base neuve** (si D5 = reporter) : seul `src_v2_sha` change. Mise en prod par procédure écrite, sur go
   séparé ; témoins réels en prod sur go (estimé ~0,25 USD : 4 témoins du lot insertion, 0,233 USD mesurés le 12/10).

**Banc payant : aucun.** R1 à R4 sont des transformations déterministes du texte ou de l'étiquette ; ce que lit le
modèle ne change pas, sauf l'historique après un tour défectueux (le rendu corrigé y remplace le texte troué). Le rejeu
suffit. Seule exception : D5 = corriger maintenant (section 6).

Base des estimations de coût de la section 6 (non mesurées, à refaire sur le plan exact) : 0,0275 USD par tour, coût
moyen facturé de l'éclaireur insertion du 12/10 (0,4679 USD pour 17 tours).

## 6. Décisions pour Matteo

| # | Question | Options | Reco |
|---|---|---|---|
| D1 | Libellé écrit à la place d'un marqueur en position de nom (R1) | **a** le nom de la carte tel quel (prototype mesuré) ; **b** le même, nettoyé : option non répétée quand l'intitulé la contient déjà, casse MonMaster corrigée (règle de `nom_affiche`) ; **c** pas de remplissage, le vérificateur demande une réécriture au modèle (payant à l'usage sur ~2 % des tours, banc requis pour la prouver) | **b** : gratuit, prouvé par rejeu, dit ce que le brouillon désigne ; le nettoyage ne touche que la répétition mesurée |
| D2 | R2 appliqué aussi aux marqueurs de désignation séparés par une virgule | oui / non | **oui** : même mécanisme, même trou |
| D3 | B20 : fusion au rendu (R3) ou historique sans les ajouts du rendu (cause racine) | **a** R3, rejeu ; **b** l'historique garde le texte d'avant les ajouts : le modèle ne voit plus de bloc à imiter, mais son entrée change sur tous les 2es tours, banc payant requis (estimé ~1 USD : ~36 tours de 2e tour) | **a** |
| D4 | Libellés d'étape de R4 | ceux proposés en section 4, ou d'autres | ceux proposés |
| D5 | B69 et B65 : libellé reformulé à la source | **a** dans ce lot : construction de base, base neuve sur le volume, éclaireur payant sur les questions d'insertion (estimé ~0,35 USD : 4 questions, 3 passes) parce que le modèle lit le libellé ; **b** au lot de gel du contenu, qui reconstruit la base de toute façon | **b** : B65 n'a jamais été recopié, B69 est juste (illisible) ; ce lot reste du code seul |
| D6 | B21 (identifiant collé) | **a** rien dans ce lot (rien de faux pour l'élève ; compté ici par rejeu) ; **b** archiver `designations_invalides` dans le lanceur des bancs | **a**, et b au prochain banc |

## 7. Ce qu'on ne corrige pas, et pourquoi

- Le modèle qui place un marqueur en position de nom : interdit de corriger le prompt (11833) ; le rendu répare la
  forme, la fréquence reste mesurable (`mesure_rendu.py`).
- B21 : voir D6.
- Les intitulés Parcoursup longs : ce sont les noms officiels, ceux des cartes ; les raccourcir serait écrire un nom
  que la source ne porte pas.

## 8. Phase 2 : code et preuve (go de Matteo 12154, D1 b, D2, D3 a, D4, D5 b, D6 a)

Commit du code `2550cb50` ; `src_v2_sha` **3a3fc50237e5**, relevé sur `git archive` du commit (témoin : la même fonction
redonne 395490e8e6d1 sur `git archive origin/main` 3882b0fd) ; base 9b47dad5f5e5, prompt 733f41e451a5 et corpus
fd3d2ac321f1 inchangés, aucune variable. Inscrit dans `src/api/v2.py` (ATTENDU) et `docs/prod/empreintes_attendues.json`.

| Correctif | Code | Levier |
|---|---|---|
| R1 (D1 b) | `designation.retirer(texte, noms)`, `en_position_de_nom`, `nom_carte` ; `pipeline._designer` passe les noms des seules fiches désignées | `nom_efface` |
| R2 (D2) | groupe à séparateurs `,` `;` dans `designation.GROUPE` et `verificateur.rendre_citations_v06` | `separateurs_laisses` |
| R3 (D3 a) | `verificateur.fusionner_sources` (blocs en liste et « Sources : a ; b ») appelé par `pipeline._fin` ; limite non redite si le texte dit déjà « se limite aux formations de ma base » | `sources_doublees`, `limite_redite` |
| R4 (D4) | `pipeline._chaine_servie` dans `phrase_resultat` | `etiquette_compte` |

**Rejeu à l'octet** (`mesures/rejeu_rendu.py`, `compare_rejeu.py`, bilan `mesures/bilan_phase2.json`) : les 1 925 tours
archivés avec leur texte d'avant rendu passent par `Pipeline._fin` (la chaîne servie), outils rejoués sur la base de
prod, une fois avec le code de `main` (copie `git archive`, hors de l'arbre de travail), une fois avec la branche.
- **40 tours changent, exactement les attendus, 0 autre** : R1 16, R2 10, R3 15. Pour R3, l'attendu est lu sur le rendu
  du code de `main` : il contient les 12 tours de la phase 1 et 3 de plus, des archives v2f et v2h dont le rendu
  archivé, plus ancien, n'ajoutait pas son bloc et que la chaîne actuelle double.
- Signatures de défaut sur le texte affiché : 45 tours avant, 14 après ; les 14 restants sont exactement les 14 faux
  positifs « phrase creuse » de la phase 1, attribués au modèle et lus un par un (français correct).
- **Leviers sur toutes les archives** : chacun change exactement les tours de sa famille et aucun autre (`nom_efface`
  16, `separateurs_laisses` 10, `sources_doublees` 11, `limite_redite` 5), qui redeviennent identiques au rendu de
  `main` (sauf ceux qu'un autre correctif touche aussi).
- **R4** : les 121 appels distincts `metiers` et `suites` rejoués sur les deux arbres : 3 étiquettes changent
  (sage-femme, kiné : « voie d'accès au métier trouvée » ; CUPGE psup:8340 : « suite déclarée par l'établissement »),
  118 identiques.

**Tests** : `tests/test_rendu_propre.py`, 38 tests ; 33 sans base (les tours réels des archives, levier par levier), 5
avec la base de prod (la chaîne `_fin` entière sur un tour rejoué), sautés sans elle. Suite complète réseau coupé
(`unshare -rn`, `lo` levé, rétention none, base 9b47dad5f5e5 dans le worktree) : 4 543 réussis, 72 ignorés, 63 échecs,
tous `FileNotFoundError` sur des données brutes absentes du worktree neuf (zip Onisep et ROME, cartographie Parcoursup,
`formations_etape_b2.json`) ; ces fichiers copiés (sans lien) depuis le worktree insertion, les 63 rejoués : 63 réussis.
Soit 4 606 réussis, 0 échec dû au code.
