# Éclaireur des chiffres désignés : arrêt après 5 tours, diagnostic des réécritures (28/10)

Décision de Jarvis : arrêter l'éclaireur après la conversation en cours, puisque les 3 premiers tours étaient tous
réécrits. Le processus a été arrêté par son PID pendant V-INF-10.0 ; le script a ensuite enchaîné PIE-02, arrêté de même
avant tout tour enregistré. **5 tours joués** : V-INF-02.0, V-INF-02.1, V-INF-03.0, V-INF-05.0, V-INF-05.1.

## 1. Coût exact

- **Facturé, mesuré : 0,555371 USD** (somme des `cout_facture_usd` des 5 tours, égale au registre `budget.json`). Au
  prix public (`cout_usd`), 0,829225 USD.
- **Non mesuré** : les appels coupés de V-INF-10.0 et de PIE-02.0 (au plus le filtre et un premier appel au cerveau
  chacun, **supposé** sous 0,25 USD en tout).
- **Correction de mon alerte en cours de banc** : j'avais projeté le dépassement du plafond en prix public, alors que le
  registre et le plafond comptent le coût facturé, et que les 2,58 USD de la v2r de référence étaient eux aussi au prix
  public. Sur la même base facturée :
  - les 24 tours de la v2r ont coûté 1,566568 USD ;
  - les 5 tours joués : v2r9 0,555 contre v2r 0,355 (+57 %) ;
  - projection sur 24 tours : environ 2,45 USD ;
  - **le plafond de 3,90 n'aurait pas été atteint**. La hausse vient des réécritures.

## 2. Pourquoi chaque tour a été réécrit (1er brouillon, `verifications[0]`)

| Tour | Chiffres libres | Jetons invalides | Valeur hors phrase | Après la réécriture |
|---|---|---|---|---|
| V-INF-02.0 | 2 (« 78 places », « la moitié des candidats ») | 0 | 5 | propre |
| V-INF-02.1 | 1 (« les 2 % ») | 0 | 4 | propre |
| V-INF-03.0 | 0 | 3 (« taux d'emploi à 6 mois », « Poursuite d'études ») | 8 | 3 jetons invalides et 2 hors phrase restent : 1 phrase juste retirée |
| V-INF-05.0 | 0 | 0 | 6 | propre |
| V-INF-05.1 | 0 | 2 (« Texte publié par la source ») | 2 | échéance pendant la réécriture : secours, 2 phrases retirées |

Lecture des brouillons, par mécanisme :

1. **Règle de même proposition (B258), 25 relevés sur 37 : faux refus.** Le modèle désigne la formation dans
   l'intertitre ou la ligne qui introduit la liste (« **BUT de Lens** [[psup:7520]] » puis « - 78 places pour
   [[psup:7520#...]] »), ou la nomme en clair sans marqueur (« à Bréquigny », « au lycée Basch », « **Efrei (privé,
   Villejuif)** » puis « Son entrée principale ... »). Relues une à une, **les 25 paires sont justes** : le jeton
   désigne bien la formation dont parle le texte. La v9 demandait le marqueur dans la phrase ; le modèle ne l'a pas fait
   dans les 5 tours.
2. **Libellé à parenthèse imbriquée : mon défaut, pas celui du modèle (3 jetons, V-INF-03.0).** Le libellé de
   l'insertion InserJeunes d'un BTS prédécesseur finit par « (InserJeunes, ..., BTS ... (prédécesseur ...)) ». Le motif
   qui retire la parenthèse finale ne gérait pas l'imbrication, et « taux d'emploi à 6 mois », recopié juste par le
   modèle, était refusé. Le rejeu (A) ne l'avait pas vu : il fabriquait le libellé visible avec le même motif que le
   code. **Un témoin qui reprend le mécanisme qu'il contrôle est aveugle à son défaut.**
3. **« Texte publié par la source » (2 jetons, V-INF-05.1) : refus juste.** Le modèle a voulu désigner le texte de la
   fiche (frais détaillés par année), qui n'est pas une valeur. La conception l'avait prévu (montants du texte non
   désignables en P2), mais la v9 ne le disait pas.
4. **Chiffres libres (3, V-INF-02) : vrais oublis.** « 78 places » et « la moitié des candidats » écrits à la main dans
   une phrase qui porte un jeton ; « les 2 % » reprend un chiffre déjà donné plus haut. Le contrôle fait son travail.
   **Trou de lecture vu à la relecture** : « un tiers de ses admis viennent d'un bac technologique » (V-INF-02.0) est un
   chiffre écrit à la main que le contrôle ne lit pas. La fraction en mots (`_FRACTION_MOT`) n'est reconnue qu'après
   « des », « de ces » ou « de leurs », pas après « de ses ». La valeur était juste (33 %), mais elle est passée sans
   jeton.

## 3. Correctifs (codés, commit de ce diagnostic) et rejeu hors ligne

- **Tolérance du contrôle (règle de même proposition).** Une valeur est acceptée :
  - si la proposition désigne sa formation, et elle seule (comme avant) ;
  - sinon, si la désignation la plus proche au-dessus (propositions précédentes de la ligne, ligne ou intertitre du
    bloc) est cette formation et elle seule ;
  - sinon, si le texte local (la proposition, puis ce qui la précède sur sa ligne, et l'intertitre) **nomme en clair** sa
    formation (commune, site, mot distinctif de l'établissement) et aucune autre formation rendue.
  Les témoins Saint-Charles restent rouges : la valeur d'Aix dans une phrase qui désigne ou nomme Saint-Charles est
  refusée. Levier `nom_en_clair_ignore` : rouge.
- **Libellé** : parenthèse finale retirée avec ses imbrications (`sans_parenthese_finale`), témoin sur le libellé réel.
- **Texte du v9** : « La phrase qui porte un jeton de valeur, ou l'intertitre de son bloc, désigne sa formation par son
  identifiant ou la nomme, et ne nomme aucune autre formation » ; « « Texte publié par la source » n'est pas une
  valeur : donne le total que l'outil donne, ou renvoie à la fiche. ». **Nouveau sha : beb405717a2d** (le texte validé
  par Matteo, cf2db0d6adbe, change : à revalider).

**Rejeu des 5 brouillons enregistrés** (`docs/chiffres/mesures/rejeu_brouillons_eclaireur.json`, 0 USD) : relevés du
1er brouillon, contrôle d'alors contre contrôle corrigé.

| | Avant | Après |
|---|---|---|
| Valeurs hors phrase | 25 | 2 |
| Jetons invalides | 5 | 2 (« Texte publié par la source », traité par le v9) |
| Chiffres libres | 3 | 3 (vrais oublis) |
| Tours qui seraient réécrits | 5 | 4 |

Les 2 hors phrase restants (V-INF-05.0, « Son entrée principale ... pas l'EPITA ») nomment par contraste une autre
formation dans la même proposition : refus prudent gardé, paire juste.

Le rejeu A et B sur les archives tient toujours : 3 514 sur 3 514 sur chaque forme, avec un libellé visible désormais
construit indépendamment du code. Tests du lot : 50 verts, chaque levier rouge.

## 4. Ce qui reste ouvert, et la suite proposée

- **Chiffres libres anaphoriques** (« les 2 % » qui reprend une valeur déjà rendue) : on pourrait tolérer un chiffre
  libre égal à une valeur qu'un jeton du même texte a déjà désignée. Proposé, **non codé** : à trancher.
- **Fraction en mots après « de ses » non lue** (trou du contrôle, 1 cas vu) : à élargir avec un rejeu des archives
  avant le code, comme pour B47.
- **Coût des réécritures** : une réécriture coûte un appel complet, et son raisonnement est long (jusqu'à 55 000
  caractères en V-INF-03.0). Sur les 5 tours rejoués, la règle corrigée en évite 1. Le reste dépend du respect de la v9,
  à mesurer.
- **Reprise proposée**, sur nouveau go :
  - les 19 tours restants (V-INF-10 à V-SAN-20, et PIE-02), sous un nouveau tag, avec le code corrigé et le v9
    `beb405717a2d` revalidé ;
  - les 5 premiers tours restent mesurés sous l'ancien code ;
  - budget au coût facturé : 19 tours coûtaient 1,211804 USD en v2r ; x 1,57 (hausse observée sur les 5 tours, avec
    réécritures) = 1,90 USD ; marge de 30 % ; **plafond 2,50 USD**.

## 5. Test de falsification des tolérances (arbitrage de Jarvis, point 2) et décision

`docs/chiffres/mesures/falsification_paires.py`, 0 USD.

**Matériau** : sur les derniers brouillons v2l à v2r, chaque chiffre à paire juste est remplacé par un jeton de valeur,
soit de sa formation (paire vraie, 2 685), soit d'une autre formation désignée dans la même réponse qui porte le même
libellé et la même année (paire fausse, 2 570). Deux situations : la ligne garde ses marqueurs, ou on les retire.

Paires FAUSSES acceptées, marqueurs retirés de la ligne :

| Règle | Fausses acceptées |
|---|---|
| R1 stricte (la proposition désigne la formation, et elle seule) | **0** |
| R1 + désignation au-dessus (toute ligne précédente) | 326 (12,7 %) : des puces sœurs, chacune sur une autre formation |
| R1 + au-dessus + « nommée en clair » | 807 (31,4 %) |
| R1 + au-dessus restreint (intertitre, ligne d'introduction, puce parente) | 4 (0,16 %), et 2 (0,08 %) avec un veto sur les noms d'autres formations |

Les 2 qui restent sont réelles. Sous une ligne d'introduction qui désigne une licence, une puce parle de la double
licence MIDL, nommée seulement par son intitulé, avec le jeton de la licence.

Ligne avec ses marqueurs : 1 paire fausse acceptée dans toutes les configurations. C'est un artefact de fabrication : le
jeton est tombé juste après le marqueur de sa propre formation (« option A [[psup:4320]] [[psup:4320#Places]] »).

**Décision** : la règle stricte seule est gardée. Les deux tolérances sont retirées du code, avec leurs leviers, sans
code orphelin : la proportion de paires fausses acceptées n'est pas nulle (critère de Jarvis), et la tolérance
restreinte ne sauvait aucun des 25 refus de l'éclaireur (le modèle n'y désignait jamais la formation par un
intertitre). Paires vraies acceptées par la règle stricte : 83,5 % quand le marqueur est dans la ligne ; les autres
sont des propositions qui désignent deux formations.

**Le coût passe par le texte du v9** (sha **b4062fbb60ee**, diff exact contre cf2db0d6adbe :
`docs/chiffres/DIFF-v9-cf2db0d6adbe-b4062fbb60ee.txt`) : chaque puce qui porte un chiffre reprend l'identifiant, avec un
exemple ; un intertitre ou une phrase précédente ne suffit pas ; « Texte publié par la source » n'est pas une valeur.
Le correctif du libellé à parenthèse imbriquée reste, puisque c'est un défaut du code.

**Rejeu des 5 brouillons sur le code final** : valeurs hors phrase 25 (inchangé, le modèle n'avait pas mis
l'identifiant dans ses puces) ; jetons invalides 5 → 2 ; chiffres libres 3. Le gain attendu dépend désormais du respect
de la nouvelle ligne du v9 : c'est ce que la reprise mesurera.

Rejeu A et B des archives : tenus. Tests du lot : 46 verts.
