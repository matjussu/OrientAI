# Suite du rebanc B16/B17 : critère, écrit avant le code (08/10/2026)

- Go de Matteo 11894, relayé par Jarvis, sur `PROPOSITION-suite-rebanc.md` (cfabbff5). Ordre 2026-10-08-1350.
- Ce fichier reprend les seuils de la proposition et précise ce qu'elle laissait ouvert. En cas d'écart, la
  proposition fait foi pour l'intention, ce fichier pour la mesure.
- Ordre de marche : A, B.1, B.2, B.3, suite réseau coupé et empreinte, C. D (BACKLOG) est sans code.

## A. B17 : la règle du prédécesseur lit la section

### A.1 Ce qui change

Pour la seule portée `predecesseur`, le contexte lu est l'union de :
- le contexte de 329a12a1 (ligne du chiffre, son paragraphe, l'introduction de sa liste) ;
- **la section au-dessus du chiffre** : les lignes depuis le dernier titre strictement au-dessus de la ligne du
  chiffre (titre compris) jusqu'à la ligne du chiffre. Sans titre au-dessus, la section part du début du texte. Un
  titre est une ligne qui satisfait `_TITRE` (ligne `#...` ou ligne seule en gras, la même expression que C5).

Une ligne de la section placée **après** le chiffre n'est jamais lue, sauf si elle est dans le paragraphe du chiffre
(ce que 329a12a1 lisait déjà). Inchangé : les mots cherchés (`_PREDECESSEUR`, `_SIGLE_SN`), les autres portées, la
réécriture et le retrait de `mal_nommes`. Aucune phrase n'est insérée.

### A.2 Mesure hors ligne, avant tout appel

`docs/couverture/b16_b17/mesures/rejeu_b17.py`, étendu aux archives du mini rebanc (`reponses_rebanc_b17corr_*`).
Base `943d7a1d9d2d`, code pris sur `git archive`. Seuls les relevés de la règle du prédécesseur comptent (faute qui
nomme « systèmes numériques »). Tours M3/M5 archivés : 9 au rebanc (17 brouillons), 9 au mini rebanc.

| # | Condition | Attendu |
|---|---|---|
| S1 | Témoin de l'instrument : sur `git archive 329a12a1`, le rejeu redonne, brouillon par brouillon et valeur par valeur, les relevés archivés du mini rebanc (`verifications[k].mal_nommes`, 6 brouillons de 6 tours) et le relevé du rebanc de `rejeu_b17_apres.json` (P2 M3.2 br. 1) | identiques |
| S2 | Sur le code corrigé, disparaissent : P2 M3.1 br. 1, P2 M3.2 br. 1 et P2 M5.1 br. 2 du mini rebanc | 0 relevé sur ces 3 |
| S3 | Sur le code corrigé, restent relevés : P1 M3.1 br. 1 et P3 M3.1 br. 1 du mini rebanc ; P2 M3.2 br. 1 du rebanc | relevés |
| S4 | P3 M3.2 br. 1 du mini rebanc (« Comparé à l'option A [...] », SN nommé plus haut dans la section) | passe, et il est nommé dans le rapport comme le prix de la règle |
| S5 | Témoin rouge du risque, deux paragraphes sous le même titre : « Le BTS CIEL du lycée affiche 61 % d'emploi à 6 mois. », ligne vide, « Ces chiffres sont ceux du BTS SN, son prédécesseur. » | relevé |
| S6 | Témoin rouge : un titre, puis une section sans aucun nom du SN, le SN nommé seulement dans la section d'avant | relevé |
| S7 | Levier `predecesseur_portee_paragraphe`, qui rebranche le contexte de 329a12a1 : les 3 brouillons de S2 sont relevés de nouveau | rouge |
| S8 | Tests du vérificateur et du lot verts | verts |

Aucun autre brouillon des 32 ne change de relevé ; s'il en change un, il est nommé et lu dans le rapport. (Écrit
« 34 » avant la mesure : le rejeu compte 17 brouillons au rebanc et 15 au mini rebanc, `rejeu_suite_avant_329a12a1.json`.)

## B. Retrouver un certificat de spécialisation par son nom

### B.1 Outil `metiers`

Une demande qui commence par « certificat de spécialisation » ou par le sigle « CS » (mot entier, en capitales) est
résolue vers un nœud `dn:cs:`. Le reste doit nommer le nœud en entier, mêmes mots, mots vides retirés, sans
correspondance approchée. Un reste vide rend les deux certificats. Un reste inconnu donne un refus qui les liste.

| # | Témoin | Attendu |
|---|---|---|
| B1-a | « certificat de spécialisation cybersécurité » | `dn:cs:CYBERSECURITE`, MET.298 et MET.554, « bac + 1 » |
| B1-b | « CS services numériques aux organisations » | `dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS`, MET.554, « 1 an (32 formations), 2 ans (1 formation) » |
| B1-c | « certificat de spécialisation cuisine » | refus qui liste les deux certificats |
| B1-d | les 23 questions de `docs/couverture/lot4/mesures/rendus_lot4.py` | identiques à l'octet, hors la phrase `RELIES` (B.3) |
| B1-e | levier `cs_mention_ignoree` | B1-a revient au refus d'aujourd'hui, à l'octet |

### B.2 Outil `chercher_formations`

Quand `intitule_contient` nomme un certificat (même règle que B.1), la recherche le traduit en filtres exacts : la
filière de ce CS (lignes C1 et C2 de `correspondance_for_lot4.csv`) et l'intitulé qui commence par « Certificat de
Spécialisation ». Elle passe par la voie des filtres de la base, sans le pré-filtre par mot. Le pré-filtre général
n'est pas touché.

| # | Condition | Attendu |
|---|---|---|
| B2-a | « certificat de spécialisation cybersécurité » | 43 formations (29 + 14) |
| B2-b | « CS services numériques aux organisations » | 39 (32 + 7) |
| B2-c | tous les appels archivés de `chercher_formations` (archives de `results/`, relevés comme `effet_correctif1.py`) dont `intitule_contient` ne nomme pas un CS | identiques à l'octet, `git archive` avant contre après, même base |
| B2-d | levier `cs_intitule_prefiltre` | B2-a revient à 0 |

### B.3 `RELIES` tiré de la base

La phrase est construite à l'ouverture de l'outil depuis `SELECT DISTINCT type_formation FROM metier_lu JOIN noeud`.
Chaque type reçoit un libellé lisible. Un type sans libellé fait échouer l'ouverture.

| # | Condition | Attendu |
|---|---|---|
| B3-a | phrase rendue sur la base 943d7a1d9d2d | nomme les BTS, les BUT et les certificats de spécialisation |
| B3-b | les 23 rendus de `rendus_lot4.py` | seuls ceux qui portent la phrase changent, et seulement sur cette phrase |
| B3-c | un type de `metier_lu` sans libellé (base copiée, une ligne modifiée) | l'ouverture échoue |
| B3-d | levier `relies_fige` | le texte d'aujourd'hui revient, à l'octet |

### B.4 Après A et B

Suite réseau coupé verte, hors le test du canary de prod (attendu jusqu'à la prod). Empreinte relevée sur
`git archive` du commit servi, inscrite dans `ATTENDU` avant le premier appel de C.

## C. Mini rebanc M1 à M5

- **Ce qui est joué** : M1 à M5, mêmes messages, 6 tours par passe, 3 passes, 18 tours. Plan `m1m5`, préfixe neuf
  `rebanc_suite`. Même base, `943d7a1d9d2d`.
- **Plafond** : 0,30 USD par passe, 0,85 au total.
- **Pause** après le premier tour de la passe 1 : je le lis en entier avant de laisser courir.

| # | Critère | Seuil |
|---|---|---|
| D1 | Fautes C1 à C5 (définitions de `CRITERE-rebanc.md`), lues dans les réponses rendues | 0 |
| D2 | Fausse absence d'un CS (« pas dans ma base », « pas relié ») | 0 |
| D3 | M1 : les métiers L1 et L2 rendus | 3 passes sur 3 |
| D4 | Règle B17 : réécritures à tort (SN nommé au-dessus du chiffre dans la section) et retraits | 0 et 0 |
| D5 | Déroulé | 18 tours sur 18, empreinte exacte, aucun arrêt de garde |

M4 (« combien de BTS SIO ») est joué, mais son compte n'est pas jugé ici (BACKLOG). C5 vaut toujours. Rapport brut à
Jarvis. Ni push, ni PR, ni prod sans go.
