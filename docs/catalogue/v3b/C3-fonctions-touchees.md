# V3b couche 1 : ce que touchent le branchement C2 et le moteur C3, fonction par fonction, face à la PR B (18/11/2026)

Rien de ceci n'est codé. Liste demandée par Jarvis (reprise de 15h10) pour voir le recouvrement avec la PR B de
Claudette 1 (`feat/relecture-affichage-prod-base`, tête `e658344d` le 18/11, lue en local sans fetch).
Lignes : `feat/v3b-couche1-c2` (base `origin/main` `2848e7b7`, #341 comprise). Recouvrement mesuré par
`git diff 2848e7b7 feat/relecture-affichage-prod-base` : la PR B change 17 fichiers de `src/`. Dans le moteur, elle ne
touche que `src/v2/outils.py` (+30 −2) et `src/v2/sante.py` (+18 −8) ; côté base, `src/collect/base_etape_c.py` (+254 −25)
et d'autres modules ; plus `src/eval/format_d.py` (+3).

## 1. Moteur C3 : `src/v2/outils.py` (sous `src_v2_sha`)

| Fonction (ligne) | Ce que C3 y fait | PR B dans la même fonction ? |
|---|---|---|
| `SABOTAGES` (l. 130, tuple du module) | ajoute les leviers du moteur : `mot_reconnue`, `echeance_affichee` (partie C3), `bloc_melange`, `bloc_sans_grade`, `bloc_master_porte`, `jointure_ecole_eteinte` | **OUI, même ligne** : la PR B ajoute `sante_las_somme_seule`, `cs_par_lien_seul`, `lieu_compose` (hunk l. 141). Conflit textuel sûr, sans conflit de sens : union des deux listes |
| `ESSENTIEL` (l. 83, frozenset) | ajoute les notions `ecole_valeur_diplome`, `ecole_prix`, `ecole_places_2026`, `ecole_devenir_12m`, `ecole_delivre_par` à l'essentiel de `lire_fiche` | non |
| `Outils.__init__`, chargement de `self.site` (l. 935 à 944) | les fiches neuves `univ:e…` (nature `ecole`, porte L1 à M2) chargées à part de celles du site d'une université : clé `nature`, porte au lieu d'année, domaine lu dans `formation.domaine` (pas `domaine_cle_site`) | non (la PR B touche `activer_metiers`, l. 1038, pas ce bloc) |
| `_rendu_recherche` (l. ~1177) | rien de prévu | la PR B y met « lieu des cours à vérifier » (M16) ; les fiches d'école en héritent si leur lieu est marqué, ce qui est voulu |
| `chercher_formations` (l. 1373) | appelle la jointure des fiches d'école (porte L1 ; et L3 pour une recherche d'admission en cours d'études) ; bloc D4 « même valeur qu'une licence » sous une recherche de licences, jamais mêlé à la liste des licences | **OUI, même fonction** : la PR B ajoute `types_en_plus` pour `cs` (l. 1402, deux lignes). Zones distinctes de la fonction (filtres de types en tête, jointure de site en queue) : conflit improbable, à relire au rebase |
| `_avec_fiches_site` (l. 1454) | ne pas mêler : aujourd'hui `statut == "prive"` écarte TOUT `univ` (l. 1487) ; les fiches d'école passent sous `prive`, jamais sous `public` ; troisième nature rendue à part, « Formations d'écoles hors Parcoursup (selon l'Onisep et le RNCP) » avec prix moyen par an ou « à lire sur la fiche » | non |
| `_compter_cs` (l. 1631) | rien | la PR B y ajoute une ligne (M6c) |
| `_bornes_ensemble` (l. 1572) | prix moyen par an et salaire médian avec sa promotion, hors du bornage national | non |
| `chercher_masters` (l. 1769) | bloc D4 « même valeur qu'un master », portes L3 et M1 seulement (bac+3 et bac+4) | non |
| `lire_fiche` (l. 2166) et `_lire_une` (l. 2219) | rendu des champs `ecole_*` par une aide neuve `_lignes_ecole` (valeur du diplôme D3/D4, date seulement dans la partie « si l'élève le demande » D2, prix D7, places par porte avec « non communiqué » et campus déjà filtré à la base, devenir en trois parts avec la mention « tous campus confondus ») | non. Choix délibéré : `_lignes_ecole` dans `outils.py`, PAS dans `format_d.Formats`, que la PR B touche (`_entete`, l. 149) |
| `comparer` (l. 2699) | prix et places par porte au lieu de « sans objet » pour une fiche d'école | non (la PR A a déjà touché `comparer_cout_sans_objet` ; #341 fusionnée) |
| `GRADE_PAR_LIBELLE` (l. 650) | inchangé (D4 : la liste des licences ne change pas) | non |
| `suites`, ligne alternance (`_ligne_alternance`, l. 2306) | rien dans la couche 1 (arbitrage du 18/11 : `suites` de la prépa ECG vers les écoles = lot « après prépa » de Claudette 1) | non |

`src/v2/sante.py` (PR B : `pour_qui`, `_places`) : C3 n'y touche pas. Catalogue d'outils : 0 caractère ajouté
(B473 ; un bloc d'école est une sortie d'outil, pas une description d'outil).

## 2. Hors `src/v2`

| Fichier (fonction) | Commit | PR B ? |
|---|---|---|
| `src/api/fiches.py` (`RAISON_UNIV` l. 35, plateforme de la nature `ecole`, champs neufs exposés) | C4 | non |
| `src/eval/couverture/acces.py` (`MOTIF_ID` `univ:`, cases `doit_contenir` / `ne_doit_pas_contenir`) | C5 | non |
| `src/eval/couverture/sorties_v3b.py` (déjà écrit : contrôles des sorties d'outils) | C3 | non |
| `src/api/v2.py` (`ATTENDU_<version>`), `docs/prod/empreintes_attendues.json`, version du lanceur | C6 | non (la PR B changera elle aussi `src_v2_sha` : l'empreinte de C6 se prend APRÈS sa fusion) |

## 3. Branchement C2 : `src/collect/base_etape_c.py`

| Endroit (ligne sur 2848e7b7) | Ce que C2 y fait | PR B ? |
|---|---|---|
| imports (l. 46-47) | `ecoles_v3b`, `controles_v3b` | **OUI** : la PR B change le même bloc d'imports (hunk l. 46, `jargon`) ; conflit textuel sûr, union |
| `main`, après `SiteUniversite` (l. 1435) | `EcolesV3b(g, formations, lieux, valeurs, communes=...)` puis `construire()` | **voisin** : la PR B insère `remplir_departements` à l. 1442 (« après toutes les étapes qui posent un lieu ») et marque `precision_geo = a_verifier` un point à plus de 30 km de sa commune (M16). Les lieux des fiches neuves portent déjà leur département (lu dans l'export Onisep par `ecoles_v3b._neuve`). **Point à trancher au rebase** : placer C2 AVANT ces deux étapes pour que les lieux d'école passent par la même règle M16 (coordonnées Onisep fausses mesurées le 18/11 : emlyon à 9,1 km de son adresse, sous le seuil de 30 km) ; témoin : `precision_geo` et département de chaque `univ:e…` |
| sources (l. 1453), entrées du manifeste (l. 1479) | sources de `ecoles_v3b.SOURCES`, sha des tables gelées de `data/reference/` | non |
| `controler_et_promouvoir` (l. 1550) | `controles_v3b.controler(con)` dans les fautes bloquantes | **voisin** : la PR B ajoute le levier `jargon_affiche` l. 1544 et une ligne l. 1552 ; conflit textuel probable, union |
| graphe (`ajouter_noeud` des fiches neuves) | **à ajouter au module** : aujourd'hui `ecoles_v3b` n'écrit pas de nœud pour une fiche neuve, or le moteur ne charge `self.site` que par `JOIN noeud` (l. 935). Sans le nœud, les 154 fiches neuves sont invisibles du moteur | non |
| `data/reference/champs_etape_c.csv` | les 11 champs `ecole_*` (déjà déclarés dans `ecoles_v3b.CHAMPS`) | à vérifier au rebase (la PR B ajoute des champs `las1`, `las23`) |

## 4. Couplage à tenir

- **C2 sans C3 est faux, pas seulement incomplet** : une fois le nœud écrit, le chargement actuel de `self.site` prend
  les fiches d'école pour des fiches « lues sur le site d'une université » (l. 1519 à 1530, libellé faux). Base et
  moteur partent donc ensemble (plan, section 3, point 5), et le test d'accès « après » se joue sur C2 et C3 réunis.
- Ordre proposé : rebase sur `main` après la fusion de la PR B (tête vérifiée), puis C2 branché (un commit), puis C3 ;
  les conflits textuels attendus sont les trois ci-dessus (imports, `SABOTAGES`, contrôles), tous des unions.
