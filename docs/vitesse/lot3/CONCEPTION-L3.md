# Lot L3 du chantier vitesse : outils et savoir d'office (conception)

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Écrite avant le code. Mesures : `docs/vitesse/lot3/AUDIT-outils.md`,
`docs/vitesse/lot3/mesures/` (branche `feat/verificateur-chiffres`, jusqu'à 045dd42b). Décisions de Jarvis du 30/10 :
santé d'office, alternance des masters et frais d'IFSI remontent dans L3 ; **`outils.py` attend la fusion de v2t**
(Dauphine, Claudette 1) ; aucune réindexation du corpus sans son accord ; la donnée d'alternance des masters est dans la
zone de la base C (Claudette 1) : conception seulement avant la fusion de v2t.

Gain visé, mesuré sur les 165 tours : coût −2,3 USD sur 22,0 (−10 %) pour les outils, et 46 s de raisonnement en santé
(9 % du temps des tours de santé de la capture). Le profil enregistré par le code (−1,33 USD, 340 s) est un lot à part,
L3b, avec sa propre conception (risque mesuré à B120).

## 1. Outils (après la fusion de v2t)

Ordre : du plus sûr au plus risqué ; chaque marche mesurée hors ligne avant le code quand c'est possible.

| Marche | Changement | Gain mesuré (audit) | Mesure avant le code (0 USD) |
|---|---|---|---|
| O1 | Retirer de la liste `trouver_commune` (0 appel sur 165 tours), `comparer` (1 ; `lire_fiche` à plusieurs fiches le fait 106 fois), `lister_valeurs` (3 ; l'erreur de filière rend déjà les noms proches) | 0,73 USD (3,3 %) | aucune (retrait d'outils inutilisés) |
| O2 | Types de formation définis une seule fois (`trouver_formation` renvoie à `chercher_formations`) | 0,23 USD après O1 | taille du catalogue relevée avant et après |
| O3 | `theme` retiré de `chercher_connaissance` (il ne départage que des sections à score égal, `src/v2/connaissance.py:195`) | 0,13 USD de liste ; borne de 567 s de raisonnement | **rejeu lexical hors ligne des 149 appels des traces, avec et sans thème** : sections rendues identiques, ou liste des écarts. Si des écarts portent sur des sections citées, la marche s'arrête |
| O4 | Noms résolus par l'outil : filière trouvée par mots ou racine (pas par ressemblance de chaîne : « Maïeutique » proposait « Mécanique »), note PASS/LAS aussi sur `filieres` (« Maïeutique », « Kinésithérapie »), sigles de licence (MIASHS, TSI), commune homonyme tranchée quand une seule a des formations | 0,62 USD (2,8 %), 48 s ; 26 appels de relance évités | **rejeu hors ligne des arguments des 30 erreurs et 25 recherches vides** des traces contre l'outil corrigé : combien trouvent, et aucune résolution sur une correspondance qui n'est pas unique (tour de Jarvis : lit la base) |
| O5 | `chercher_masters` fondu dans `chercher_formations` (type « master ») | 0,53 USD, taille du schéma fusionné supposée | taille relevée ; reporté si la fusion fait perdre un filtre MonMaster |

Écartés par la mesure (audit, §6) : lecture d'office des premiers résultats (solde négatif), deux extraits au lieu de
quatre, liste limitée à 10 lignes. Le détail ciblé de `lire_fiche` attend une mesure des champs réellement cités.

## 2. Savoir d'office : les sections de santé

**Constat** (`mesures/savoir.txt`) : 10 des 14 tirages de raisonnement sur la réforme des études de santé et l'accès en
kiné tombent au 1er appel du tour, avant tout résultat d'outil. Le modèle reconstruit de mémoire ce que la base contient
déjà (12 sections `sp-reforme-sante-a18890-*`, arrêté d'admission en IFMK, article D4321-16), puis va le chercher.

**Mécanisme** : avant le 1er appel du tour, si les messages de l'élève touchent une voie de santé, le code appelle
`chercher_connaissance` lui-même et joint les sections rendues au contexte (citables, comme la lecture d'office M5 le
fait déjà pour les fiches). Ni le prompt ni le corpus ne changent.

**Déclencheur, mesuré sur les 165 tours** (`mesures/declencheur_sante.py`, 045dd42b) : une expression sur les messages
(PASS, LAS, kiné, médecine, maïeutique, sage-femme, odontologie, dentaire, pharmacie, MMOPK, PACES, « études de santé ») :
- 28 tours touchés, **tous de santé** ; 0 en informatique et en maths ;
- dans 25 de ces 28 tours, le modèle allait chercher ces sections de lui-même : les rendre d'office n'ajoute presque pas
  d'entrée, et peut retirer un appel ;
- 4 tours de santé ont cherché ces sections sans déclencheur : des questions d'IFSI (infirmier, paramédical). Les ajouter
  au déclencheur est à mesurer à part (la réforme concerne peu l'IFSI).

**Coût estimé** (estimation, à relever à l'éclaireur) : une sortie de `chercher_connaissance` fait 1 297 jetons en
médiane (audit, §2). Rendue d'office, elle entre dans les appels qui précédaient la recherche du modèle, environ 1 par
tour sur les 25 tours, et dans les 4 appels environ des 3 autres : environ 48 000 jetons d'entrée, 0,10 USD sur les 165
tours. Si le modèle saute sa propre recherche dans la moitié des 25 tours, environ 12 appels évités, à 0,02 USD environ
l'appel : 0,24 USD. Solde : de −0,10 à +0,14 USD, proche de zéro. **Le gain attendu est en temps et en justesse, pas en
coût.**

**Risque** : faible. Garde : la même règle que les autres sections (citées par lien, contrôlées par le vérificateur).

## 3. Données (conception ; code après la fusion de v2t)

- **Alternance des masters** : toute fiche porte « Existe en alternance : non », avec une définition propre à Parcoursup
  (« la même formation existe aussi en apprentissage »). Sur une fiche MonMaster, ce « non » est faux de sens : le filtre
  alternance de `chercher_masters` dit autre chose (4 tirages de raisonnement sur ce conflit dans la capture ; lié à
  B161). Correctif : le champ est « sans objet » hors Parcoursup (rendu ou base C, à trancher avec Claudette 1).
- **Frais d'IFSI** : aucune section. Une recherche « coût des formations paramédicales (IFSI…) » a rendu 0 section
  (V-SAN-20.0, capture du 29/10). Correctif : une section tirée d'une source officielle, relevée et relue (contrôle
  manuel de 3 à 5 échantillons contre la source, ADR-026). **Le corpus change (`corpus_sha`) : réindexation sur accord de
  Jarvis, coordonnée avec v2t.** Les sources sont à identifier ; aucune n'est supposée ici.

## 4. Éclaireur de L3, puis banc commun

- **Éclaireur** (sur go) : 12 conversations tirées par script parmi celles qui ont des erreurs d'outils, des relances ou
  des tours de santé ; A = la version de prod du moment, B = v2u avec L3, échéance longue. Critères : erreurs d'outils et
  relances de B au plus A ; appels par tour de B au plus A ; entrée médiane par tour de B au moins 5 % sous A ; sur les
  tours de santé touchés, jetons de raisonnement du 1er appel de B sous ceux de A ; lecture de 3 réponses choisies avant.
  Environ 3,5 USD, plafond 5.
- **Banc commun** de la v2u (B305 + L2 + L3), option B de Jarvis : critères de `CONCEPTION-L2.md`, section 6, cibles
  projetées de L2 + L3 (temps normalisé médian −11 s environ, coût −12 %) ; règle d'attribution tour par tour écrite
  avant le jeu (les tours où L2 agit sont marqués dans la trace).

## 5. BACKLOG

B306 à B310 (`docs/couverture/BACKLOG.md`, section du chantier vitesse) : alternance des masters, frais d'IFSI,
suggestions par ressemblance de chaîne, note PASS/LAS absente sur `filieres`, déclencheur des questions d'IFSI.
