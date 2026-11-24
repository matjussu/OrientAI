# Fiches justes : mesures et conception courte (ordre 2026-11-24-0720)

Claudette 1, 24/11. Mesures à 0 USD, lecture seule. Base servie `6c6761484548`
(`_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite`, ouverte en `immutable=1`), code de `main` 4e391892
(extrait par `git archive` dans le scratchpad). Prod relue le 24/11 : v2w, 48e853905c25, déploiement d8f208f8.

## 0. Cerveau : 402, 404, 410 (avenant) : FAIT, PR #350

Code seul (`src/api/cerveau.py`), témoin rouge sur l'ancien code (3 échecs), vert après. Suite locale complète en
cours sur 8fb39064. Procédure de prod seule dans la description de la PR.

## 1. B654 : la fiche BCE servie à une prépa B/L, sans valeurs

| Mesure | Résultat |
|---|---|
| Fiches de concours en base | 8 nœuds `concours:*`, 18 alias (`alias_recherche_concours`) |
| Jointures sur les bancs du 15 au 23/11 (29 jsonl de `main`) | 171 questions `chercher_connaissance` distinctes, 7 joignent une fiche de concours |
| `valeurs` rendues avec une fiche de concours | 0 : `lire_concours` (`ecoles.py:441`) rend un `Resultat` sans `valeurs`, qu'il soit joint par `chercher_connaissance` ou lu par `lire_fiche` |
| Étape et texte lus par l'élève et le modèle | `pipeline.trouve` (l.336) compte les sections seules ; `corpus.rendu` écrit « Aucune section du corpus ne répond » AVANT la fiche jointe |
| Voie B/L | `concours:bce` porte 4 880 places et 18 programmes, total de la ligne « prépa », sans voie ; B622 : 9 programmes sans ligne « Littéraires » |

Cause, trois mécanismes : (1) chiffres non déclarés au vérificateur ; (2) compte et phrase d'absence qui ignorent la
fiche jointe ; (3) la fiche ne dit pas que son total couvre toutes les voies de prépa.

Voie : **code maintenant** pour 1, 2, 3 (la fiche dit sa portée, ligne « ne dit pas » tirée du nœud : aucun nombre par
voie dans le document tel que relu). **Train du 17/12** : les places par voie (lignes « Littéraires » du PDF, B622).
Ce qu'on ne fait pas : retirer la jointure pour un profil B/L (la BCE recrute des B/L ; le défaut est le chiffre sans
portée, pas la fiche).

## 2. B589 : la couche 1 absente d'une question générale

| Mesure | Résultat |
|---|---|
| Q07 (« Tremplin, Passerelle ») | la question du modèle nommait Tremplin ; jointure ratée : `_plat` garde la ponctuation, « tremplin, » ne contient pas « tremplin » entouré d'espaces ; « Passerelle » seul n'est pas un alias (seulement « Concours Passerelle ») ; même chose pour « Ecricome » seul |
| Sur les 171 questions | 1 jointure perdue par la ponctuation (Q07) |
| Corpus de `chercher_connaissance` | 337 sections ; 19 parlent de grade, visa ou école ; 0 des admissions parallèles ou des concours d'école de commerce |
| Q01, Q08, Q09 | aucune école ni aucun concours nommé ; rien ne mène aux 379 fiches d'école (prix, visa, grade) ni aux 8 concours ; Q09 : « je n'ai pas les montants » |

Cause : la couche 1 n'est atteignable que par les outils de formation, ou par un nom exact de concours.

Voie : **code maintenant**. (a) Jointure par mots, insensible à la ponctuation, alias courts tirés des noms des nœuds
(« Passerelle », « Ecricome » rend les deux concours Ecricome). (b) Une proposition à arbitrer, voir Q3.

## 3. B570 : même diplôme, deux écoles, deux prix

| Mesure | Résultat |
|---|---|
| RNCP portés par plusieurs fiches d'école | 96 ; par plusieurs noms d'établissement : 51 (185 fiches) |
| Même RNCP, même commune, établissements différents | 2 groupes : Brest (fiche Parcoursup et sa jumelle en apprentissage, même prix) et Troyes (S-07) |
| Même RNCP, même commune, prix par an différents | 1 : S-07 |
| S-07 | AF.35495 (SCBS, après bac+2, 3 ans, 33 500 euros) et AF.131793 (ESTourisme, après bac+3, 2 ans, 23 000 euros), même RNCP36682, même fiche Onisep FOR.1278 ; moyenne par an 11 167 et 11 500, arrondies au millier : 11 000 et 12 000 |
| « Délivré par » sur AF.131793 | absent : la table relue `v3b_tiers.csv` ne porte que 66 actions (certificateur de SIREN différent), celle-ci n'y est pas |

Cause : (1) deux lignes d'un même diplôme sans lien entre elles ; (2) l'arrondi au millier (D7) creuse un écart de 333
euros en 1 000 ; (3) une école du même groupe qui prépare le diplôme d'une autre, hors de la table relue.

Voie : **code maintenant** pour (1) : dans une liste ou une comparaison, deux lignes au même RNCP le disent (« même
diplôme que [id], autre entrée » ou « autre lieu »), tiré de `ecole_rncp`, `ecole_porte`, le lieu. (2) : Q1.
**Train** pour (3) : étendre la relecture des tiers aux actions dont l'intitulé nomme une autre école (à mesurer).

## 4. B571 : titre HEC, diplôme de Polytechnique

| Mesure | Résultat |
|---|---|
| Fiches avec `ecole_delivre_par` | 8 (HEC/X, EFREI/ISIT, CentraleSupélec/ESCP, Besign/École de design Nantes, Sports Management School/EDC x2, Minimes/GEM, psup:43298/EDHEC) ; 7 `non_etabli` sans phrase (IDRAC, ESCI) |
| Où l'élève voit le titre | `lire_fiche` (titre, puis la ligne « délivré par » plus bas) ; listes (`ecoles._ligne`, `chercher_formations`, `comparer`) : titre seul, AUCUN « délivré par » ; site (`src/api/fiche_ecole.py`, bloc `ecole` v2) : titre « type, établissement », aucun champ « délivré par », 0 des 8 le disent |

Cause : le titre de base est « lieu : diplôme » ; la délivrance n'est dite qu'à un seul endroit.

Voie : **code maintenant** : pour une fiche à `ecole_delivre_par`, titre rendu « diplôme de <délivreur>, préparé à
<lieu> » dans `lire_fiche` et les listes ; champ `delivre_par` ajouté au bloc `ecole` (contrat v3) et affiché par le
site (dépôt OrientAI_Platform, même lot). Le nom du délivreur se lit dans la phrase que notre collecte écrit
(`ecoles_v3b.py`, gabarit unique), test sur les 8. **Train** : le nom en champ structuré.

## 5. B572 : bachelor d'école privée sans prix, ni durée, ni valeur

| Mesure | Résultat |
|---|---|
| psup:30821 (ISEN Toulon) | aucune valeur `ecole_*` ; prix EN BASE (`cout.scolarite_total_eur` 7 500, texte « 7500 euros en 2026 (gratuit en apprentissage en 2e et 3e année) ») mais absent de la vue courte : le coût n'y a pas de ligne (M19), seulement son nom dans « autres chiffres » ; `type_libelle` en base : « Bachelor d'une école d'ingénieurs, recrutement post-bac (bac + 3) » |
| Même gabarit, fiches privées sans couche 1 | bachelors d'écoles d'ingénieurs « Formation Bac + 3 » : 59 (18 avec un prix chiffré en base) ; écoles d'ingénieurs post-bac : 451 (13) ; écoles de commerce post-bac hors couche 1 : 84 (5) |
| Titres « Formation … » privés sans couche 1 | 1 228 |
| Pourquoi hors couche 1 | les écoles d'ingénieurs sont hors périmètre (CONCEPTION-couche-1, section 2) ; 22 actions de commerce sans RNCP (B520) |

Voie : **code maintenant** : (a) titre : quand l'intitulé est le gabarit générique de Parcoursup, le titre rendu prend
`type_libelle` (qui porte la durée) ; (b) prix : Q2. **Train** : ce que vaut le diplôme (RNCP, CTI) pour les
bachelors et cycles post-bac des écoles d'ingénieurs, c'est-à-dire étendre la couche 1 (510 fiches).

## 6. Arbitrages demandés (Jarvis, puis Matteo si besoin)

- **Q1 (B570, D7)** : le prix par an d'une école reste-t-il arrondi au millier ? Proposition : dans une liste, arrondi à
  la centaine depuis `ecole_prix_total` / durée (11 200 et 11 500) ; D7 est une décision de Matteo.
- **Q2 (B572)** : montrer le coût de la base dans la vue courte : (a) pour les 1 118 fiches privées sans couche 1 qui ont
  un coût chiffré (BTS privés compris), ou (b) seulement les écoles (ingénieurs, commerce, art : 36 fiches). Je
  recommande (a) : le défaut (« pas de prix » quand on l'a) est le même partout ; la relecture tire dans les deux.
- **Q3 (B589)** : pour une question générale, (A) un renvoi tiré de la base à la fin de `chercher_connaissance`
  (thèmes T3 et T5) : ce que la couche 1 porte, en nombres déclarés au vérificateur (fiches visées, à grade, fourchette
  des prix, concours par porte d'entrée), avec l'outil qui les lit ; ou (B) les 8 concours dans l'index sémantique
  (embeddings, quelques millièmes de dollar, corpus modifié). Je recommande A maintenant, B au train : A est
  déterministe et gratuit, mais ajoute du texte à chaque appel T3/T5 (taille à mesurer avant code).

## 7. Ordre de construction proposé

1. #350 (seule, si Matteo veut). 2. B654 + B589a (même fichier, `ecoles.py`, `pipeline.py`). 3. B571 back et site.
4. B570 (1), B572 (a). 5. Q1, Q2, Q3 selon arbitrage. Puis relecture d'affichage (relecteurs de Jarvis), suite locale
d'un seul tenant, banc ciblé sur devis.

## 8. Arbitrages de Jarvis (24/11) et ce qui a changé à la construction

- Q1 : D7 gardé (arrondi au millier) ; la note « même diplôme » suffit pour S-07.
- Q2 : (a), après la réponse sur la source (Onisep Idéo-Actions, `src/collect/couts.py`, relue sur 30 fiches le 23/09,
  extension non relue) ; 20 fiches tirées pour la relecture indépendante (B694).
- Q3 : (A) une fois par tour, au premier appel T3 ou T5 ; (B) au train (B695).
- B654 : la portée proposée d'abord (« total toutes voies de prépa ») était FAUSSE : mesure faite avant le code, le total
  ne compte que les lignes « BCE », 9 programmes ont des places « Littéraires » à part (340). Phrase refaite sur la
  jointure par `n`, approuvée par Jarvis, étendue à Ecricome Littéraires (195) et à la ligne « BCE, ECG+ECT ».
- B589a : aucun alias court (précédent ACCÈS) ; la ponctuation seule.
- B572a : règle bornée au gabarit vide (52 fiches) ; « intitulé = filière » touchait 1 520 fiches (D.E Infirmier,
  masters), écartée.
- B571 : CONTRACT v3 écrit avant le code des deux côtés ; deux sources indépendantes (phrase de la base pour le moteur,
  table relue pour l'oracle) ; 11 verdicts `autre_ecole` donnent 8 fiches (3 visent le lieu partenaire d'une action à
  deux lieux).
