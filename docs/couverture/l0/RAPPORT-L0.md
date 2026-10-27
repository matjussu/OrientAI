# Lot L0 de la couverture totale : rapport (27/10/2026)

Ordre 2026-10-27-0900, décisions de Matteo 13615-13616 (plan par type, trois trains), 13619 (quatre domaines d'affichage
neufs). 0 USD : aucun appel de modèle, aucun banc. Branche `feat/couverture-l0` (worktree `OrientIA-wt-couv`, depuis main
3e751517). Règle 13 : chaque chiffre cite sa mesure.

## 1. Ce que L0 change

| Avant | Après | Commit |
|---|---|---|
| 6 constantes de périmètre dans `base_etape_c.py`, `DOMAINES_DEMO` dans `alternance.py`, `CLES_PERIMETRE` dans `graphe_fil_maths.py` | une table, `data/reference/domaines/inclusion.csv` (28 lignes, chacune avec sa décision), lue par `src/collect/inclusion.py` ; option `--inclusion` aux étapes B et C | f6aeb43c |
| contrôles bloquants écrits pour l'éco seulement (`controles_eco.py`) | contrôleur générique `src/collect/controles_domaine.py`, un lot = une ligne de `controles_lots.csv` et trois listes ; l'éco y passe | ad8fc13e |
| test d'accès écrit en script par lot (`acces_eco.py`, 182 lignes) | moteur `src/eval/couverture/acces.py` et une spécification JSON par lot ; les quatre formulations de METHODE.md produites d'office | 858d7bf5 |
| liste de relecture écrite en script par lot (`relecture_lot1.py`, 231 lignes) | générateur `src/eval/couverture/relecture.py` et une spécification JSON | def3162c |
| 12 domaines d'affichage | 16 : tourisme_hotellerie (NSF 334), transport_logistique (311), coiffure_esthetique (336), securite (344) | be0d9811 |

**Correction de mon rapport d'inventaire du jour** (section 3.2) : il comptait 7 endroits codés en dur. `insersup_attach.py`
n'est pas dans la chaîne actuelle : seul `run_merge_v3` (v1) l'importe, et `pipeline_donnee` passe par les étapes A, B, B2,
C (relu le 27/10). Il en reste 6 côté collecte, tous dans la table, et 2 dans `src/v2`, laissés à P1 (section 4).

## 2. Témoins

### 2.1 Non-régression de la base

| Mesure | Résultat | Trace |
|---|---|---|
| Code de main, base reconstruite dans le worktree | empreinte canonique 1fe4c7040102, fichier 2389eda134b9 : la base de prod à l'identique ; 62 s, 1,93 Go de pic | `/usr/bin/time -v`, manifeste de sortie |
| Étapes A, B, B2 rejouées (code de main) | corpus 359a3ba7318b, celui de la base de prod (manifeste `entrees.corpus`) ; 11 s, 13 s, 10 s | sha256 du corpus produit |
| **Code du lot (table), chaîne A, B, B2, C complète** | **corpus 359a3ba7318b, empreinte canonique 1fe4c7040102** ; le sha du fichier change (390e6a2127ac) | `docs/v2/mesures/diff_bases.py` : seule la table `meta` diffère (ligne `entrees`, qui porte maintenant `table_inclusion`) |
| Falsification : table sans la ligne E09 | construction refusée, « CONTRÔLE BLOQUANT T-ECO-PERIMETRE : 5 faute(s) » (les 5 prépas éco E09 absentes) | journal de la construction |
| Quatre domaines neufs | diff contre la v2p : 4 noeuds `dom:aff`, 4 liens `affiche_comme`, `meta` ; vue `rangement_lu` identique (8 463 lignes, 0 différence) | `diff_bases.py` et comparaison de la vue |

### 2.2 Équivalence des générateurs avec les gabarits éco

| Générateur | Témoin | Résultat |
|---|---|---|
| Test d'accès | `acces_eco.py` transcrit par script (`transcrire_acces_eco.py` : arbre syntaxique et exécution jusqu'à la boucle de jeu, aucun cas tapé) en `spec_acces_eco.json`, puis les deux joués sous `unshare -rn` sur la base v2p | **118 cas sur 118 aux sorties identiques**, mêmes témoins, mêmes catégories ; même tableau de verdicts (112 verts, 1 accepté, 5 pré-existants), `mesures/acces_eco_par_le_moteur_generique.md` |
| Relecture | `relecture_lot1.py` joué dans une copie jetable (`git archive`, il écrit à côté de lui-même), le générique avec `spec_relecture_eco.json`, même base | 4 CSV identiques à l'octet (rangements par type, doubles, secondes mentions, insertion des masters), mêmes 181 lignes de métiers et d'arbitrages. Un écart trouvé puis corrigé : la réserve « Cinéma absente de la liste nationale » était tapée dans l'ancien script, elle est maintenant tirée de la note de la ligne |
| Contrôles | `tests/test_eco_gestion_lot1.py` (leviers de sabotage compris) passe par le contrôleur générique ; lot fictif d'informatique vert, puis rouge quand on retire une fiche de ses listes | 29 tests verts ; `tests/test_controles_domaine.py` |

Section neuve de la relecture (lignes d'affichage encore « propose » atteintes par le domaine) : 0 pour l'éco sur la base v2p,
et rouge quand la ligne de la discipline 31 repasse en « propose ». Défaut trouvé par ce test : la première version ne
suivait pas la hiérarchie des postes (les masters MBFA sont rangés en secteur 63, la ligne porte sur la discipline 31).

### 2.3 Tests

Ciblés, en local : 212 tests (étapes B1, B2, domaines, décisions 13521, éco, fil des maths) avant la table des contrôles,
puis les fichiers neufs (`test_inclusion_l0.py` 12, `test_controles_domaine.py` 3, `test_acces_couverture.py` 9,
`test_relecture_couverture.py` 2) et `test_v2_fil.py` 24 : tous verts. Suite complète : par la CI de la PR (règle de Jarvis
du 27/10, Claudette 2 a la main sur pytest en local).

## 3. Construction à blanc de la base totale

Table `docs/couverture/l0/inclusion_totale.csv` : toute fiche Parcoursup, scolaire et apprentissage, sous son domaine du
corpus, et tout parcours MonMaster. Jamais servie. Étape B rejouée avec tous les domaines d'apprentissage, puis étape C
depuis une copie jetable du code (règle 13 i), où deux points bloquants sont comptés au lieu de lever (B181, B182).

| Mesure | Base v2p | Base totale | Trace |
|---|---|---|---|
| Formations | 6 530 | **33 955** (Parcoursup 14 252, apprentissage 11 536, MonMaster 8 167) | `SELECT espace, count(*)` |
| Taille | 103 Mo | **394 Mo** | taille du fichier |
| Valeurs, liens, noeuds | 301 290 / 24 060 / 9 276 | 1 188 602 / 62 624 / 43 959 | comptes des tables |
| Construction (étape C) | 62 s, 1,93 Go de pic | **2 min 12, 2,79 Go de pic** | `/usr/bin/time -v` |
| Étape B | 13 s, 1,9 Go | 26 s, 2,2 Go | idem |
| Ouverture des outils | 0,43 s, 89,7 Mo | 2,02 s, 259,5 Mo | `mesures/latence_outils_*.json` |
| `chercher_formations` licences à Lyon | 31,9 ms | **479,8 ms** | médiane de 5 |
| `chercher_formations` « droit » | 53,8 ms | 255,4 ms | idem |
| `chercher_formations` BTS « commerce » | 10,4 ms | 164,0 ms | idem |
| `trouver_formation` BTS MCO | 11,5 ms | 80,5 ms | idem |
| `chercher_masters` « droit » | 17,5 ms | 104,0 ms | idem |
| `lire_fiche` | 0,7 ms | 0,8 ms | idem |

Lecture :
- **La machine tient** une base cinq fois plus grosse. Pic de 2,79 Go sous un plafond posé à 4,2 Go, avec 3,3 Go disponibles
  au départ. Une construction à la fois reste la règle.
- **La latence des recherches est le risque réel.** Elle est 15 fois plus forte sur la recherche la plus large, pour
  5 fois plus de formations (B183). À profiler avant P1.
- **Blocages rencontrés** (`mesures/sonde_blocages_base_totale.txt`) :
  - 5 rattachements InserSup ambigus (B181) ;
  - 261 doubles diplômes non classés (B182) ;
  - les contrôles du lot éco, qui refusent une base qu'ils ne connaissent pas : attendu (B188).
  Et 10 823 fiches d'apprentissage sur 11 536 n'ont aucune règle de domaine (B187).
- Le garde de `src/v2/perimetre.py` refuse d'ouvrir cette base (domaines du corpus sans clé d'affichage), comme il le doit.

## 4. Ce qui reste dans src/v2, laissé au train P1 (B180)

Tout octet changé dans `src/v2` change `src_v2_sha`, que deux tests lient à la v2p servie (`tests/test_metiers.py:376`,
`tests/api/test_fiches_c5_base.py:219`) : toucher src/v2 aurait fait de L0 une version v2, avec sa recette. Restent donc
écrits dans src/v2 :
- `TypeFormationEco` ;
- la table `inclusion` et les phrases de `perimetre.json` ;
- `DomaineCle`.

Deux contrôles attrapent l'écart avant toute construction :
- `ecarts_avec_src_v2` : domaine de la table sans sa ligne dans perimetre.json, type posé par la construction ni
  filtrable ni exclu ;
- `affichages_sans_phrase` : il nomme exactement les 4 domaines neufs. Une base qui les porte n'ouvre pas avec le code
  v2p, mesuré : « libellé d'affichage sans forme de phrase ».

## 5. Les deux autres risques

**Pages publiques (B185).**
- Coût :
  - 92 Ko par page (cache de 3 465 pages Parcoursup, 320 Mo), gzip 4,7 fois plus petit (200 pages) ;
  - relevé du 25/09 à 1,6 s par page ;
  - pour les 25 793 lignes du catalogue 2026 : environ 2,4 Go brut ou 0,5 Go compressé, et 11 à 12 h de relevé (supposé
    linéaire).
- Ce que la page apporte et que l'open data n'a pas : la session en cours (places, vœux confirmés, existence de la fiche
  2026 : 3 192 fiches avec des places de l'année en cours dans la base v2p), le bloc d'accès santé (720 fiches), et pour
  MonMaster la capacité, le rang du dernier appelé, les taux affichés.
- Concordance sur 30 fiches tirées au hasard (graine 20261027), chiffres 2025 de la page contre l'open data 2025 :
  - « ont postulé » 22/30 et « classés » 18/20 ;
  - « ont pu recevoir une proposition » 0/30 et « ont intégré » 7/30.
  Les définitions diffèrent (supposé, non lues) : la page montre ce que l'élève voit sur Parcoursup, l'open data
  autre chose.

**Catalogue 2027 (B186).** Calendrier officiel Parcoursup 2026-2027 (`sources/calendrier-parcoursup-2027.pdf`, sha
9f7b7878ae35, parcoursup.gouv.fr, téléchargé le 27/10) :
- carte des formations 2027 ouverte le **jeudi 17 décembre 2026** ;
- vœux du **lundi 18 janvier** au jeudi 11 mars 2027.
Le train P3 a donc 32 jours, fêtes comprises. La date de publication du jeu ouvert de la cartographie 2027 n'est pas
connue : celle de 2026 porte une modification du 17/12/2025.

## 6. Disque

- C: est passé de 16 Go libres à 6,9 Go au plus bas vers 9h10 : une suite pytest complète de Claudette 2 et mes
  constructions tournaient ensemble.
- Jarvis a retiré les dossiers des anciennes suites, et C: est remonté à 21 Go : le disque virtuel rend la place depuis
  le 26/10.
- Règle commune posée par Jarvis : `--basetemp` dans le scratchpad pour tout pytest.
- Mes dossiers `/tmp/pytest-of-matteo_linux/pytest-5` à `7` (2,8 Go), créés avant cette règle : leur retrait a été
  refusé par le classifieur, à moi comme à Jarvis ; remonté à Matteo.

## 7. Fichiers

- Table et chargeur : `data/reference/domaines/inclusion.csv`, `src/collect/inclusion.py`.
- Contrôles : `data/reference/domaines/controles_lots.csv`, `src/collect/controles_domaine.py`.
- Test d'accès : `src/eval/couverture/acces.py`, `docs/couverture/l0/spec_acces_eco.json`, `transcrire_acces_eco.py`.
- Relecture : `src/eval/couverture/relecture.py`, `docs/couverture/l0/spec_relecture_eco.json`.
- Construction à blanc : `docs/couverture/l0/inclusion_totale.csv`, `mesures/`.
- BACKLOG : B180 à B188 (`docs/couverture/BACKLOG.md`, section « Lot L0 »).
