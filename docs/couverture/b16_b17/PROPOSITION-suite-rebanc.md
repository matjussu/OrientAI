# Suite du rebanc B16/B17 : propositions pour un go unique (08/10/2026, sans code)

Demande de Jarvis du 08/10, et sa recommandation à Matteo (11892) : corriger dans ce lot (1) le CS par son nom,
(2) `RELIES` tiré de la base, (3) la portée « section » de B17 ; puis un mini rebanc M1 à M5. Le pré-filtre général
plafonné à 50 et le « 416 » vont au BACKLOG, avec une mesure d'abord.

**Rien n'est codé ni joué.** Sources :
- mon rapport, `results/demo/2026-10-08-b16-b17-rebanc/RAPPORT.md`, corrigé après la relecture ;
- `RAPPORT-correctif-b17.md` ;
- la relecture de Jarvis, `~/projets/_orientai-ref/couverture-b16-b17-verif-rebanc-2026-10-08/RAPPORT.md`.

## A. B17 : la règle du prédécesseur lit la section

### A.1 Ce qui change

Pour la seule portée `predecesseur`, le SN peut être nommé :
- dans la ligne du chiffre ;
- dans son paragraphe ;
- dans l'introduction de sa liste ;
- **dans un paragraphe au-dessus, dans la même section**.

Une section va du dernier titre au-dessus du chiffre jusqu'au chiffre. Un titre est une ligne `#...` ou une ligne
seule en gras (`_TITRE`, la même expression que C5).

Le SN doit être nommé au-dessus du chiffre ou avec lui, **jamais seulement après**. Un chiffre du CIEL écrit avant le
nom du SN reste relevé : c'est le risque à garder sous témoin.

Inchangé : les autres portées, la réécriture et le retrait de `mal_nommes`. Aucune phrase n'est insérée.

### A.2 Mesure hors ligne, avant tout appel

`rejeu_b17.py`, étendu aux archives du mini rebanc. Les tours M3/M5 archivés sont 18 : 9 au rebanc (17 brouillons) et
9 au mini rebanc.

| # | Condition | Attendu |
|---|---|---|
| S1 | Témoin de l'instrument : sur le code de 329a12a1, le rejeu redonne les relevés archivés du mini rebanc (6 brouillons de 6 tours) et le relevé restant du rebanc (P2 M3.2 br. 1) | identiques |
| S2 | Disparaissent : P2 M3.1 br. 1, P2 M3.2 br. 1 et P2 M5.1 br. 2 du mini rebanc (SN nommé au-dessus, dans la section) | 0 relevé sur ces 3 |
| S3 | Restent : P1 M3.1 br. 1 et P3 M3.1 br. 1 du mini rebanc (SN nommé seulement après le chiffre) ; P2 M3.2 br. 1 du rebanc (tableau sous le titre « Comparaison avec l'option A », sans SN) | relevés |
| S4 | Cas écrit avant la mesure : P3 M3.2 br. 1 du mini rebanc (« Comparé à l'option A [...] », SN nommé plus haut dans la section) | passe, nommé dans le rapport |
| S5 | Témoin rouge du risque : « Le BTS CIEL du lycée affiche 50 % d'emploi à 6 mois. », puis dans la même section « Ces chiffres sont ceux du BTS SN, son prédécesseur. » | relevé |
| S6 | Témoin rouge : une section sans aucun nom du SN | relevé |
| S7 | Levier `predecesseur_portee_paragraphe`, qui rebranche la portée de 329a12a1 : S2 rougit | rouge |
| S8 | Tests du vérificateur et du lot verts | verts |

Option 3 (forme) : ne plus montrer le libellé de l'outil dans le message de réécriture. BACKLOG.

## B. Retrouver un certificat par son nom

Constat du rebanc, confirmé par la relecture : P2 M1.1, P3 M1.1 et P2 M2.1. Les métiers des CS ne sont atteints que
par l'identifiant de la fiche (P1 M1.1).

### B.1 Outil `metiers`, mention « certificat de spécialisation X » ou « CS X »

- **Mesure** : la mention est refusée, avec « erreur : précise le niveau et la mention [...] » (T54 rejoué à
  l'identique par Jarvis). `_mentions_demandees` ne résout qu'une option ou un parcours du lot 4, puis une licence, un
  master ou un diplôme de santé.
- **Mécanisme** :
  - une fonction `_cs_demande`, appelée en tête de `_mentions_demandees`, sur le modèle de `_lot4_demande` ;
  - la demande commence par « certificat de spécialisation » ou par le sigle « CS » ;
  - le reste doit nommer un nœud `dn:cs:` en entier (mêmes mots, mots vides retirés) ;
  - aucune correspondance approchée ;
  - un reste vide rend les deux certificats ;
  - un reste inconnu donne un refus qui les liste.
- **Effet** :
  - la sortie d'aujourd'hui pour une fiche CS (en-tête « certificat de spécialisation ; [...] bac + 1 ; durée » et les
    métiers L1 à L3) devient accessible par le nom ;
  - la durée arrive avec, ce qui couvre le point 4.3 du rapport quand le modèle appelle `metiers`.

| # | Témoin | Attendu |
|---|---|---|
| B1-a | « certificat de spécialisation cybersécurité » | `dn:cs:CYBERSECURITE`, MET.298 et MET.554, « bac + 1 » |
| B1-b | « CS services numériques aux organisations » | `dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS`, MET.554, « 1 an (32 formations), 2 ans (1 formation) » |
| B1-c | « certificat de spécialisation cuisine » | refus qui liste les deux certificats |
| B1-d | les 23 questions de `rendus_lot4.py` | identiques à l'octet, hors la phrase `RELIES` (B.3) |
| B1-e | levier `cs_mention_ignoree` | B1-a revient au refus d'aujourd'hui |

### B.2 Outil `chercher_formations` : une recherche qui nomme un CS ne passe plus par le pré-filtre plafonné

Recommandation de Jarvis : ne pas toucher au pré-filtre général.

- **Mesure** : `_chercher_par_intitule` pré-filtre la base sur un seul mot (« certificat ») avec
  `limite=bc.LIMITE_MAX` = 50. La base a 125 fiches pour ce mot, et aucune des 43 CS cybersécurité n'est dans les 50
  premières : la recherche rend « 0 formation(s) trouvée(s), liste tronquée aux 20 premières » (T101). Même 0 pour
  « Services numériques aux organisations » (T140). Le filtre par mots accepte pourtant l'intitulé avec son tiret
  (`_garde_intitule` vaut True).
- **Mécanisme, ciblé** :
  - quand `intitule_contient` nomme un certificat (« certificat de spécialisation X » ou « CS X », même règle que
    B.1), la recherche le traduit en filtres exacts : la filière de ce CS (lignes C1 et C2 de
    `correspondance_for_lot4.csv`) et l'intitulé qui commence par « Certificat de Spécialisation » ;
  - elle passe par la voie des filtres de la base, sans le pré-filtre par mot, comme T112 (`filieres`), qui n'est pas
    plafonné ;
  - toute autre recherche par intitulé est inchangée.
- **Témoins et effet, mesurés hors ligne avant tout appel** :

| # | Condition | Attendu |
|---|---|---|
| B2-a | « certificat de spécialisation cybersécurité » | 43 formations (29 + 14) |
| B2-b | « CS services numériques aux organisations » | 39 (32 + 7) |
| B2-c | tous les appels archivés de `chercher_formations` avec `intitule_contient` qui ne nomment pas un CS | identiques à l'octet (rejeu `git archive` avant contre après, comme `effet_correctif1.py`) |
| B2-d | levier `cs_intitule_prefiltre` | B2-a revient à 0 |

### B.3 `RELIES` tiré de la base

- **Mesure** :
  - `src/v2/metiers.py:42` dit « sont reliés, après relecture : les licences et masters des maths et de
    l'informatique, et des diplômes de santé » ;
  - la base 943d7a1d9d2d relie, par `metier_lu`, des nœuds de type licence (11), master (16), but (11), bts (8), cs
    (2), diplome_etat (7), certificat_capacite (2), dts (1) et doctorat (1) ;
  - le texte est périmé depuis le lot 4, donc en prod. P3 M1.1 le recopie : c'est sa fausse absence.
- **Mécanisme** :
  - la phrase est construite à l'ouverture de l'outil, depuis `SELECT DISTINCT type_formation FROM metier_lu JOIN
    noeud` ;
  - chaque type reçoit un libellé lisible (licences, masters, BUT, BTS, certificats de spécialisation, diplômes de
    santé) ;
  - un type sans libellé fait échouer l'ouverture, plutôt que d'être tu.
- **Effet** :
  - la phrase change partout où elle est rendue (`PAS_RELIE`, `METIER_PAS_RELIE`), et seulement elle ;
  - sur les 23 rendus de `rendus_lot4.py`, seuls ceux qui la portent changent, et seulement sur cette phrase.
- **Témoins** :
  - la phrase rendue nomme les BTS, les BUT et les certificats de spécialisation ;
  - le levier `relies_fige` rebranche le texte d'aujourd'hui.

## C. Mini rebanc M1 à M5, après A et B, sur go

- **Ce qui est joué** : M1 à M5, mêmes messages, 6 tours par passe, 3 passes, 18 tours. Plan `m1m5`, préfixe neuf.
- **Code servi** : relevé sur `git archive` et inscrit dans `ATTENDU` avant le premier appel. Même base,
  `943d7a1d9d2d`.
- **Plafond proposé** : 0,30 USD par passe, 0,85 au total. Estimation : 18 tours entre 0,029 (tours M du rebanc) et
  0,047 (pire tour du mini rebanc), soit 0,52 à 0,85.

| # | Critère | Seuil |
|---|---|---|
| D1 | Fautes C1 à C5 (définitions de `CRITERE-rebanc.md`) | 0 |
| D2 | Fausse absence d'un CS (« pas dans ma base », « pas relié ») | 0 |
| D3 | M1 : les métiers L1 et L2 rendus | 3 passes sur 3 |
| D4 | Règle B17 : réécritures à tort (SN nommé au-dessus dans la section) et retraits | 0 et 0 |
| D5 | Déroulé | 18 tours sur 18, empreinte exacte, aucun arrêt de garde |

M4 (« combien de BTS SIO ») est joué, mais le compte n'est pas jugé ici : il relève du BACKLOG (D). C5 vaut toujours.

## D. BACKLOG, avec une mesure d'abord, sans code

- **Pré-filtre général de la recherche par intitulé, plafonné à 50** : un faux 0 et un compte qui est le plafond
  (« 50 prépas MPSI » pour 124, P1 Q8.1 ; « cybersécurité » : 510 en base, « 50 trouvées »). `compte_minimal` est
  calculé, mais « au moins » n'est affiché qu'avec le filtre `domaines`. Mesurer d'abord la fréquence sur les archives,
  comme B23.
- **« 416 BTS SIO »** : 416 fiches bts (172 en voie scolaire, 244 en apprentissage) ; `psup_app:45640` est typée
  « autre » ; 371 UAI distincts. Ni le nombre de fiches SIO (417), ni le nombre d'établissements.
- **Le type `autre`** est absent du schéma `types` de l'outil : un CS ne peut pas être filtré par type.
- **B17 option 3**, forme du message de réécriture.
- **Désignations effacées au rendu**, qui laissent « (5 places) et (5 places) » ou « Cannes ( et) ». Proche de B21,
  non mesuré.
