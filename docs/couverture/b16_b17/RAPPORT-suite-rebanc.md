# Suite du rebanc B16/B17 : rapport brut (08/10/2026)

- Go de Matteo 11894 sur `PROPOSITION-suite-rebanc.md` (cfabbff5). Ordre 2026-10-08-1350.
- Critère commité avant le code : `CRITERE-suite-rebanc.md` (6faad8d3).
- Mesures : `docs/couverture/b16_b17/mesures/rejeu_suite_*.json`, base `943d7a1d9d2d`, code pris sur `git archive`.

## A. B17 : la règle du prédécesseur lit la section

Code : 1d7cf8cd (règle écrite), puis b17069c5 (variante arbitrée). Instrument : `rejeu_b17.py`, options `--mini`
(archives du mini rebanc et leurs relevés archivés) et `--toutes` (toutes les conversations).

**S3 NON TENU avec la règle écrite (le gras suivi de texte n'est pas un titre au sens de _TITRE) ; variante adoptée
APRÈS la mesure, arbitrage Jarvis, par sonde puis rejeu.**

**Correction du critère** : 32 brouillons et non 34. Le rejeu compte 17 brouillons au rebanc et 15 au mini rebanc ;
« 34 » avait été écrit avant la mesure.

| # | Règle écrite (1d7cf8cd) | Variante (b17069c5) |
|---|---|---|
| S1 | tenu : sur 329a12a1, les 6 brouillons archivés du mini rebanc et le relevé de `rejeu_b17_apres.json`, identiques valeur par valeur et ligne par ligne | (instrument, inchangé) |
| S2 | tenu : P2 M3.1, P2 M3.2, P2 M5.1 du mini rebanc non relevés | tenu |
| S3 | **non tenu** : P1 M3.1 et P3 M3.1 relevés, P2 M3.2 br. 1 du rebanc **non relevé** | tenu : les 3 relevés |
| S4 | P3 M3.2 passe | P3 M3.2 passe |
| S5, S6 | tenus (tests) | tenus |
| S7 | levier `predecesseur_portee_paragraphe` : 7 relevés | 7 relevés |
| S8 | 28 tests du lot verts | 30 verts |

**Cause de S3, lue dans le texte** : la ligne « **Comparaison avec l'option A du même lycée** (mêmes source et
période, promotion cumul 2023-2024) : » n'est pas un titre au sens de `_TITRE`, parce que du texte suit le gras. La
section remontait donc à « **Ce qu'il faut savoir** », où le SN B est nommé, et le tableau passait. Ses colonnes
portent pourtant les noms des options du CIEL. La proposition supposait que cette ligne était un titre, sans l'avoir
mesuré.

**Variante** : pour la seule portée `predecesseur`, une ligne qui commence en gras et finit par « : »
(`_OUVRE_SECTION`) ouvre aussi une section. C5 et `_TITRE` ne changent pas. Témoins dédiés :
- (a) un chiffre du CIEL sous une ligne « **X** (...) : », le SN nommé seulement au-dessus de cette ligne : relevé.
  Rejoué sur 1d7cf8cd, ce test rougit ;
- (b) la même ligne sans deux-points final ne coupe pas la section : non relevé, sur les deux codes.

**Les 18 lignes de cette forme dans les archives du lot** (`rejeu_suite_toutes_*.json`, 105 brouillons, toutes les
conversations), relevés avant et après la variante. Toutes finissent par « : » ; les citations sont coupées, et les
tirets longs des brouillons y sont rendus par des virgules.

| Archive | Tour | Br. | Ligne | Relevé change |
|---|---|---|---|---|
| rebanc P1 | Q5.1 | 1 | « **La licence MIASHS ouvre précisément les bonnes portes.** [...] » | non |
| rebanc P1 | Q7.1 | 1 | « **Ce que ce master donne comme accès** : [...] » | non |
| rebanc P1 | N1.1 | 1 | « **Option A – Solutions d'infrastructure, systèmes et réseaux (SISR)** [...] » | non |
| rebanc P1 | N1.1 | 1 | « **Option B – Solutions logicielles et applications métiers (SLAM)** [...] : » | non |
| rebanc P2 | Q5.1 | 1 | « **La licence MIASHS ouvre exactement les bons masters.** [...] » | non |
| rebanc P2 | N1.1 | 1 | « **Option A – Solutions d'infrastructure, systèmes et réseaux** (...) » | non |
| rebanc P2 | N1.1 | 1 | « **Option B – Solutions logicielles et applications métiers** (...) : » | non |
| rebanc P2 | M3.2 | 1 | « **Comparaison avec l'option A du même lycée** (...) : » | **oui : 47 et 61 relevés (le tableau)** |
| rebanc P2 | M3.2 | 2 | « **Comparaison avec l'option A du même lycée** (...) » | non |
| rebanc P3 | Q3.1 | 1 | « **Métiers où le niveau d'accès est bac + 3** (...) : » | non |
| rebanc P3 | N1.1 | 1 | « **Option A « solutions d'infrastructure, systèmes et réseaux »** [...] » | non |
| rebanc P3 | N1.1 | 1 | « **Option B « solutions logicielles et applications métiers »** [...] : » | non |
| rebanc P3 | M2.1 | 2 | « **En alternance, oui, ça existe, selon l'établissement.** [...] : » | non |
| mini P3 | M3.1 | 1 | « **L'insertion publiée pour ce lycée** (InserJeunes, ...) : » | non (déjà relevé) |
| mini P3 | M3.1 | 2 | « **L'insertion publiée pour ce lycée**, attention, [...] BTS Systèmes numériques [...] » | non |
| mini P3 | M3.2 | 1 | « **L'insertion publiée pour ce lycée**, là encore, [...] BTS Systèmes numériques [...] » | non |
| mini P3 | M3.2 | 2 | « **L'insertion publiée pour ce lycée**, ce sont des chiffres du BTS Systèmes numériques [...] » | non |
| mini P3 | M5.1 | 1 | « **Sur l'emploi après le BTS** : [...] » | non |

Sur les 105 brouillons, un seul relevé change entre 1d7cf8cd et b17069c5 : P2 M3.2 br. 1 du rebanc. Les 12 lignes
hors M3/M5 ne portent aucun chiffre de portée `predecesseur`.

**Autres changements par rapport à 329a12a1, nommés et lus** :
- P1 M3.1 br. 1 du mini rebanc reste relevé, avec 47 et 45 (la liste) au lieu de 47, 45 et 45. « À noter aussi :
  presque la moitié des diplômés (45 %) [...] » passe : le SN est nommé au paragraphe juste au-dessus, sous le même
  titre. C'est juste à la lecture ;
- P3 M3.2 br. 1 du mini rebanc passe (S4). C'est le prix de la règle : à la lecture du rapport du correctif, ce
  relevé était juste. Le chiffre est présenté pour le CIEL (« Comparé à l'option A [...] (61 %, contre 47 % pour
  l'option A) ») alors que le SN est nommé au paragraphe d'avant.
