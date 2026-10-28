# Chiffres désignés : implémentation et rejeu hors ligne (ordre 2026-10-28-0840, livrables 3 et 4)

28/10/2026, Claudette 2, branche `feat/verificateur-chiffres`. Conception : `CONCEPTION-chiffres-designes.md`
(go de Jarvis du 28/10 et ses arbitrages : candidats au-dessus de 1 000 « environ » à la centaine ; 3 dérivés ; prompt v9
= v8 + section chiffres). 0 USD, aucun appel de modèle.

## 1. Ce qui est codé

| Fichier | Changement |
|---|---|
| `src/v2/chiffres.py` (neuf) | grammaire des jetons, résolution par libellé visible, rendu « nom, établissement [[id]] (valeurs) », règles d'arrondi, fourchette avec portée, valeurs calculées (coût du diplôme, part avec mention, bien ou mieux), contrôles (chiffre libre, jeton invalide, lieu concurrent), garde des fragments ; 7 leviers |
| `src/v2/pipeline.py` | `self.chiffres` lié au prompt (`prompt in PROMPTS_CHIFFRES`) ; dérivés ajoutés à la lecture (`_completer`, boucle et lecture d'office) ; `_controler` masque les jetons pour les autres contrôles ; message de réécriture ; retrait par phrase dans `_nettoyer` ; **rendu au début de `_fin`, avant toute vérification finale, sources, cartes et trames** |
| `src/v2/designation.py` | `MARQUEUR` lit aussi l'identifiant d'un jeton (lecture d'office du brouillon) ; un texte sans « \| » se lit comme avant |
| `src/v2/prompt.py`, `Dockerfile`, `.dockerignore` | prompt v9 déclaré et copié dans l'image (`test_image_prompts` vert) ; **sha hors de `VALIDES` tant que Matteo ne l'a pas validé** |
| `docs/cerveau/v2/v9_depuis_v8.py` → `prompt_conseiller_v9.txt` | v8 à l'octet, 3 remplacements (l. 7-8, l. 22, section « Désigner une formation et ses chiffres ») ; sha256 `daecce4e7e7c` |

Ni `src/v2/outils.py` ni `src/api/v2.py`. Le mécanisme ne joue qu'avec le prompt v9 ; avec la v8, le pipeline est
inchangé (`test_prompt_v8_inchange_sans_rendu`).

**`src_v2_sha` change** (relevé sur l'arbre de travail : d015356b8340) : sur cette branche, la v2r refuse de démarrer,
comme pour tout lot qui touche `src/v2`. L'empreinte se relève sur `git archive` à la déclaration de la v2s (Claudette
1, sur le signal de Jarvis).

## 2. Les trois points de Jarvis

- **Le flux.** Le texte servi part en une trame `token` après la fin du tour (`src/api/v2.py`, `flux`). Le flux
  Scaleway est recollé par `flux_scaleway._rassembler` avant que le pipeline ne lise le texte. Le rendu a donc lieu sur
  un texte entier. Témoins :
  - un jeton coupé en 4 morceaux de flux est recollé puis rendu (`test_jeton_coupe_entre_deux_morceaux_du_flux_...`) ;
  - un jeton tronqué ou resté invalide n'est jamais servi : sa phrase est retirée par la garde des fragments
    (`test_jeton_tronque_jamais_servi`, `test_jeton_invalide_jamais_rendu`). Levier `jeton_brut_garde` : rouge.
- **Les trames du front.** Le rendu laisse le marqueur `[[id]]` du lot B, et `_designer`, `forme.formations`,
  `forme.verification` et `clairiere` lisent la trace comme avant. `test_trames_du_front_gardent_leur_forme` : mêmes clés
  pour `done.verification`, même `designees`, `chiffres_verifies` égal (2 contre 2) entre un tour v9 à jetons et le même
  tour v8 écrit à la main. **Aucune trame ne change de forme.** Les chiffres écrits par le code entrent dans
  `verification_finale.adosses` avec leur porteur, donc dans `sources` et dans le compte des chiffres vérifiés.
- **La lisibilité.** Le nom écrit par le code (intitulé de la carte + établissement) fait **98 caractères en médiane,
  150 au 90e centile, 334 au plus** (3 514 jetons du rejeu, `rejeu_jetons/resume.json`). Exemple :
  « Licence - Informatique - Portail René Descartes, Aix-Marseille Université - Site de Marseille Saint Charles
  (60 places, taux d'accès 44 %) ». Pour une liste de 5 formations, c'est lourd. C'est le risque n°1 pour la clarté.
  Mesure et 3 réponses rendues à l'éclaireur, comme demandé. Option à trancher avant le banc (B253) : un nom court
  (établissement et site seuls) quand la phrase ou l'intertitre porte déjà le type de formation. Cette règle se mesure
  sur les archives sans coût.

## 3. Tests

`tests/test_chiffres_designes.py` : **31 verts**. Ils couvrent :
- le rendu, l'année, les arrondis, la fourchette ;
- les jetons invalides ;
- les 4 erreurs des bancs ;
- les dérivés ;
- le flux ;
- le pipeline complet (réécriture, retrait, lieu concurrent) ;
- les trames.

**Règle 9, vérifiée en sabotant toute la suite levier par levier** : chacun des 7 leviers fait rougir les tests de sa
garantie. Exemples :
- `rendu_decale` : 9 tests rouges ;
- `jeton_brut_garde` : 5 ;
- `chiffre_libre_laisse` : 3 ;
- `lieu_concurrent_ignore` : 2 ;
- `derives_absents` : 2 ;
- `jeton_non_rendu_accepte` : 1 ;
- `arrondi_hors_regle` : 1.

Suites existantes rejouées fichier par fichier (pas de suite complète, voir l'ordre). Toutes vertes :
- `test_v2.py`, `test_forme_pipeline.py`, `test_lecture_office_v2j.py`, `test_rendu_propre.py`, `test_prompt_v6.py` ;
- `test_v2_etape4.py`, `test_v2_etape6.py`, `test_v2r_p1.py` ;
- `api/test_image_prompts.py`, `api/test_image_fichiers.py`, `api/test_garde_rendu.py`, `api/test_flux_scaleway.py`,
  `api/test_forme_route.py`.

Seules exceptions, 2 rouges connus et antérieurs (sur `main` avec la base L3) : B245
(`test_chaque_lecture_de_sigle_rencontre_la_base`) et B246 (`test_g7_..._toute_la_base`, compte figé à 6 530).

## 4. Rejeu hors ligne sur les archives (critère écrit en section 6 de la conception)

`docs/chiffres/mesures/rejeu_jetons.py`, versions v2l à v2r, sortie `rejeu_jetons/resume.json`. **Critères A et B
TENUS.**

- **(A)** 3 514 chiffres d'archive à paire juste et lisible, chacun converti en jeton `[[id|libellé visible]]` :
  **3 514 résolus, 3 514 rendus à la valeur de la règle d'arrondi**. La même valeur structurée est écrite, et le nombre
  affiché ne s'écarte de l'original qu'à l'unité pour un %, ou à la centaine pour un salaire ou un effectif d'au moins
  1 000.
  - Deux défauts trouvés et corrigés en chemin :
    - l'arrondi de Python va au pair (2 450 donnait « environ 2 400 ») : arrondi demi vers le haut ;
    - le libellé visible garde sa parenthèse (« Accès des terminales (general) »), sauf pour l'insertion.
  - **Exprimabilité** : 24 des 56 376 valeurs de formation lues (0,04 %) n'ont pas de jeton non ambigu (même libellé,
    même année, deux valeurs). Le jeton est refusé et le modèle écrit sans ce chiffre (B255).
- **(B)** Les phrases fautives des bancs, extraites des traces par script :
  - **Saint-Charles (v2p V-INF-11.0)** : telle quelle, 2 chiffres libres (60 places, 47 %). Réécrite avec le jeton de la
    fiche qui porte 47 % (Aix), le lieu concurrent la relève. Le jeton de Saint-Charles écrit 44 %.
  - **Beaune (v2l V-SAN-19.1)** : la fraction collective est un chiffre libre.
  - **« entre 0 et 175 € » (v2r V-SAN-20.0)** : 175 € est un chiffre libre, donc réécriture. La borne 0 n'est pas lue
    (B249) ; c'est sans effet ici, puisque la phrase est relevée par 175.
  - **« 710 places et 21 % »** : pas de trace avec valeurs (tour de prod) ; couvert par
    `test_710_places_et_21_pourcent_impossible`.
- **Fausses alertes du lieu concurrent** sur les paires justes (marqueur de la formation remplacé par son jeton) :
  - premier passage : 70 sur 3 514. Cause : « Lyon 1 » pour une fiche de Villeurbanne, « Paris-Saclay » ;
  - après correction (un lieu contenu dans le nom de l'établissement du jeton n'est pas concurrent) : **4 sur 3 514
    (0,1 %)**, toutes sur des lignes qui énumèrent plusieurs formations avant un seul marqueur, forme que la v9 ne
    demande plus (B254).

## 5. Ce qui n'est pas établi (pour l'éclaireur)

Rien de ce qui précède ne dit si le modèle suivra la v9. C'est l'objet de l'éclaireur, à mesurer : taux de chiffres
libres et de jetons invalides au 1er brouillon (donc de réécritures), latence des questions de coût (absence de détour
**supposée**), lisibilité (3 réponses rendues), libellés recopiés juste.

**Budget proposé, à valider avant toute dépense** :
- 16 questions qui portent des chiffres, **24 tours** : V-INF-02, V-INF-03, V-INF-05, V-INF-10, V-INF-11, V-INF-12,
  V-INF-14, V-INF-16, V-INF-21, V-MAT-02, V-MAT-04, V-SAN-04, V-SAN-12, V-SAN-19, V-SAN-20 (vertical) et PIE-02 (lot v2) ;
- 1 passage, cerveau de la recette v2r ;
- coût mesuré sur ces mêmes 24 tours à la recette v2r : **2,582634 USD** (somme des `cout_usd`,
  `results/multiversion/2026-10-28_recette_v2r/v2r__vertical.jsonl` et `v2r__lot_v2.jsonl`) ;
- marge de 50 % pour les réécritures et les lectures plus longues (dérivés), que la v9 peut ajouter ou retirer :
  **plafond 3,90 USD, arrêt automatique au plafond** ;
- comparaison avec la v2r sur les mêmes tours : archives existantes, 0 USD ;
- lanceur à écrire (dérivé de celui de la recette v2r, Pipeline en prompt v9), et sa règle de lecture écrite avant tout
  appel.
