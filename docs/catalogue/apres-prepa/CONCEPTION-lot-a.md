# Après prépa, lot A : conception (21/11/2026)

Ordre 2026-11-21-1235 (Jarvis), périmètre A tranché par Matteo (15853). Étape 1 : conception seule, aucun code du moteur
ni de la base. Claudette 1. Les mesures de cadrage du 18/11 sont dans `MESURES-cadrage.md` et `mesures/` ; celles
de ce document sont dans `lot-a/`, chacune avec son script.

Question de Matteo : un élève de prépa, ou un lycéen qui hésite à y aller, doit pouvoir demander « après cette prépa,
où est-ce qu'on entre, et combien de places ? » pour les prépas scientifiques et de commerce, pas seulement pour MPSI et
MP2I.

## 0. Ce que la conception établit avant tout

| Fait porteur | Mesure |
|---|---|
| **Aucune reconstruction de base.** Le morceau 1 vit dans les fichiers à plat de `src/v2` (`prepas_chaine.json`, fichier SCEI), comme le lot prépas du 09/10. Le morceau 2 lit ce que la base servie porte déjà : les nœuds `concours:bce` et `concours:ecricome_prepa`, et le champ `ecole_places_2026` des fiches | `src/v2/prepas.py` (en-tête) ; `lot-a/mesure_jointure_commerce.json`, lu sur la base servie `6c6761484548` |
| La mise en prod est donc **du code seul** : un merge, un déploiement, `src_v2_sha` change, base, prompt et corpus inchangés. Retour arrière : revert du merge | idem |
| Le test d'accès d'aujourd'hui (main `f343ce3e` et base servie) rend les **mêmes verdicts** que le 18/11 : ERREUR 20, SUITE NON RELUE 39, CHAÎNE 3, FICHES 28, AUTRE 5. Seul changement : HEC et ESSEC rendent maintenant leur fiche d'école de la couche 1 | rejoué sous `unshare -rn` le 21/11 (code `git archive f343ce3e`, script `mesures/acces_apres_prepa.py`) : `lot-a/acces_main_f343.json`, `lot-a/TABLEAU-acces-main-f343.md`, comparé cas par cas avec `mesures/acces_avant.json` |
| Volume : 321 fiches scientifiques (PCSI 138, PTSI 67, BCPST 55, TSI 48, TB 8, TPC 5), et 318 de commerce (ECG 270, ECT 48). Toutes ont un UAI présent dans le fichier MESR, sauf 2 ECG et 2 ECT ; la 2e année de la voie existe dans le lycée de 630 fiches sur 639 | `lot-a/mesure_mesr_voies.json` |

## 1. Ce que l'élève lira

La maquette ci-dessous est composée à la main par `lot-a/maquette_rendus.py`, sur les mêmes sources que le moteur
(SCEI 2025 déjà téléchargé, MESR 2025-2026, nœuds de la base servie). Ce n'est pas une sortie du moteur : c'est la cible
que la construction devra reproduire, avec des valeurs réelles. Texte complet : `lot-a/MAQUETTE-rendus.md`.

### Morceau 1 : une fiche PCSI (psup:8183, Lycée du Parc), ce que `suites` et `metiers` rendront

```
Suite d'études : [psup:8183] CPGE - PCSI.
Une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à un métier : elle conduit en 2e année,
puis aux concours des écoles.
1. 2e année [[p-...]] : « La classe de physique, chimie et sciences de l'ingénieur (PCSI) conduit en seconde année,
   dans les conditions fixées aux articles 5 et 18 ci-dessous, à la classe de physique et chimie (PC) ou à la classe
   de physique et sciences de l'ingénieur (PSI) ; »
   Dans ce lycée (Lycée du Parc) en 2025-2026 [[p-...]] : PC, PC*, PSI, PSI*
   Classes étoilées ... (inchangé)
2. 3e année possible ... (inchangé)
3. Concours, par 2e année :
- Banques de concours ouvertes à la PC (SCEI, statistiques 2025) [[p-...]], avec le nombre d'écoles ou de voies
  d'école qui y recrutent : Banque ECOLE POLYTECHNIQUE - ESPCI - interENS (6) ; Banque CENTRALE-SUPELEC (36) ;
  Concours Commun MINES-PONTS (12) ; ... ; CESI (26).
- Distribution observée en PC (...) : 3622 intégrés répartis sur 299 écoles ou voies d'école ; les 5 premières
  pèsent 16,1 %. Les plus fréquentes : CentraleSupélec ... 4,2 % ; ECOLE POLYTECHNIQUE 3,6 % ; ...
- (même bloc pour la PSI, déjà servi aujourd'hui)
```

Avec un concours nommé (« CCINP », « Agro-Véto »), le bloc d'une 2e année devient la liste des écoles de la banque
(ce que la MP fait déjà), **avec leurs places SCEI**, ligne par ligne (section 2.3). Pour TSI, TPC, BCPST et TB, la 2e
année porte le même nom que la 1re (section 2.1).

### Morceau 2 : une fiche ECG (psup:31314, Lycée du Parc)

```
Suite d'études : [psup:31314] CPGE - ECG.
Une classe préparatoire ... (inchangé)
1. Concours [[p-...]] (ministère, page des CPGE) : « La filière économique et commerciale prépare aux concours des
   écoles supérieures de commerce et de management (groupes BCE et Ecricome), ... »
   Dans ce lycée en 2025-2026 [[p-...]] : 2e année de la voie (MESR).
2. Places 2026 aux concours de la BCE [[concours:bce]] : 4880 places sur 18 programmes (document du ministère des
   places 2026, colonne « prépa ») ; le document ne sépare pas l'ECG de l'ECT. Programmes :
   [univ:...] Audencia Business School Nantes (programme grande école) 525 ; ... ; [univ:ea14baf1a08] HEC Paris
   (programme grande école) 415 ; ... ; EXCELIA Business School (programme grande école) 50 (pas de fiche
   d'entrée après prépa dans ma base) ; ...
   Places 2026 d'Ecricome Prépa [[concours:ecricome_prepa]] : 1970 places sur 5 programmes : EM Strasbourg 120 (pas de
   fiche d'entrée après prépa) ; KEDGE 560 ; Montpellier Business School 285 ; NEOMA 705 ; Rennes School of Business 300.
3. Cursus et après la prépa sans concours ... (inchangé)
```

Les voies D1, D2 et littéraires gardent « pas encore le détail ». La phrase est générée depuis la liste des voies
couvertes, et dira donc « je l'ai pour MPSI, MP2I, PCSI, PTSI, TSI, TPC, BCPST, TB, ECG et ECT » au lieu de « MPSI et
MP2I ». Sans cela, elle deviendrait fausse le jour du merge.

## 2. Mécanisme : étendre la chaîne existante

Une seule fonction rend la chaîne (`prepas.chaine`, appelée par `suites` et par le refus de `metiers`). On l'étend,
aucun chemin parallèle n'est ajouté.

### 2.1 Voie de 1re année vers 2e année : une table extraite, jamais tapée

`voies_arrete` (dans `src/collect/prepas.py`) lit aujourd'hui l'article 2 pour MPSI et MP2I, et lèverait une erreur
sur une autre voie. La table s'étend par trois règles, chacune avec son témoin d'extraction (le collecteur s'arrête si
le texte ne dit pas ce qui est attendu) :

| Voie | 2e année | Source dans le corpus |
|---|---|---|
| PCSI | PC ou PSI | arrêté de 1995, art. 2, l. 59 (même motif « conduit en seconde année » que MPSI) |
| PTSI | PT ou PSI | art. 2, l. 61 |
| TSI, TPC | même nom | art. 10 et 11 (« classes de première et seconde années mentionnées à l'article 10 ») |
| BCPST | même nom | art. 12 (« classes de première et seconde années de [...] (BCPST) ») |
| TB | même nom | **pas dans l'arrêté** (art. 15 ne nomme pas de seconde année ; renvoi à l'arrêté du 25/10/2005, absent du corpus) ; page du ministère `esr-cpge-46496`, l. 51 : « 9 voies en seconde année : MP, MPI, PC, PSI, PT, BCPST, TSI, TPC et TB » |

La reconnaissance d'une voie demandée (`voie_demandee`) suit la même règle que `_VOIES` : sigle ou nom complet, motifs
tirés des libellés de l'arrêté. `_DEUXIEME` passe de « MP, MPI, PSI » aux 9 2e années (« prépa PC », « PC* », « PT »).
TB et TPC ont des sigles courts : on applique la règle déjà écrite pour D1 et D2 (lus seuls, ou à côté d'un mot de
prépa). Comme « TB » se confond avec « très bien », le motif seul ne passe que si la demande entière est le sigle.
Le test d'accès le vérifie (section 3).

### 2.2 Le millésime SCEI : proposition, servir 2026 pour les 9 filières

Mesure (`lot-a/mesure_millesime.json`, pages 2026 lues en mémoire le 21/11 et rien enregistré ; règle d'extraction de
main). On retrouve les comptes 2025 du 18/11 (PC 414 lignes, 30 agrégats, 3 622 intégrés, 5 555 places ; idem pour les
huit autres), ce qui sert de témoin.

| | MP | MPI | PSI | PC | PT | TSI | BCPST | TB | TPC |
|---|---|---|---|---|---|---|---|---|---|
| Lignes école 2025 / 2026 | 407 / 427 | 243 / 264 | 404 / 419 | 414 / 425 | 263 / 284 | 211 / 224 | 94 / 97 | 36 / 37 | 46 / 46 |
| Libellés communs aux deux années | 336 | 194 | 331 | 344 | 207 | 177 | 75 | 25 | 43 |
| Banques 2025 / 2026 | 17 / 16 | 17 / 16 | 17 / 16 | 18 / 17 | 15 / 14 | 12 / 12 | 10 / 10 | 6 / 6 | 3 / 3 |

**Proposition : SCEI 2026 pour les 9 filières, dans un seul fichier `prepas_scei_2026.json`** qui remplace celui de 2025.
Le retrait de SCEI reste un seul geste.
- Au 18/01/2027, la session 2025 date de deux ans, alors que la phrase servie dit « l'an passé (2025) » (`BORNES`) :
  elle serait fausse le jour des vœux.
- **Puissance Alpha**, banque servie aujourd'hui en MP, MPI et PSI (et présente en 2025 pour PC et PT), n'apparaît plus dans les pages 2026. Que la
  banque ait disparu n'est pas établi, seulement qu'elle n'est plus chez SCEI.
- Garder un seul millésime pour les 9 filières évite que la question « MPSI ou PCSI ? » (banc, Q8) compare deux années.

Coût, mesuré : la relecture porte sur 2 223 lignes en 2026 au lieu de 1 064 en gardant 2025. Mais pour MP, MPI et PSI,
déjà relues en octobre, 861 libellés sont communs avec 2025 : on ne relit que les 241 nouveaux et la règle d'agrégats
(section 4). Le texte servi pour MP, MPI et PSI change donc aussi, puisque ses chiffres passent en 2026, et la relecture
l'inclut.

Repli si Jarvis préfère le plus court : garder 2025 pour les 9 et corriger `BORNES` en « à la session 2025 ».

Le statut de licence en base reste « non établie » tant que l'écrit de SCEI n'est pas lu (B550), comme pour 2025 ; ce
n'est pas une condition du lot (ordre). **Point à trancher par Jarvis :** enregistrer les pages brutes 2026 dans
`data/raw/prepas/scei2026/` (hors git) sous la décision 11998, comme celles de 2025.

### 2.3 Agrégats, libellés et places pour les 6 filières neuves

- **Agrégats** : la règle de main (libellé commençant par « Concours » et code partagé par 3 lignes au moins) s'applique
  telle quelle ; elle écarte 175 lignes en 2026 sur les 9 pages. Elle n'est relue que pour MP, MPI et PSI : la relecture
  indépendante lit toutes les lignes écartées des 9 pages et les lignes « Concours » gardées (section 4). Cas de bord à
  surveiller, non mesurés : « Concours POLYTECH BCPST », « Concours A TB ENS », « Concours Commun INP » (TPC) sont des
  noms de banque qui commencent par « Concours ».
- **Libellés** : toujours ceux de SCEI, sans réécriture (« intitulés de SCEI, ordre de SCEI, pas un classement »). Une
  ligne de voie (apprentissage), de campus ou d'école étrangère reste telle que SCEI l'écrit.
- **Places, nouvelles dans la chaîne** : la colonne 16 (`places`) est déjà extraite mais jamais rendue. Le lot la rend
  dans le bloc d'une banque demandée (« Centrale Lyon 120 places »), et la somme par banque dans le résumé, **jamais une
  somme sur plusieurs banques** : une école qui recrute par plusieurs banques a plusieurs lignes (MESURES, section 2).
  Libellé : « places offertes à la session 2026 aux candidats de [2e année] (SCEI) ». Ce n'est pas un taux et ce n'est
  pas propre au lycée. La MP en profite aussi (même fonction).
- **Banque demandée** : `_banque_demandee` garde la meilleure banque seulement. Avec « Agro-Véto » en BCPST, elle prend
  « CPGE BCPST AGRO » et perd « CPGE BCPST VÉTO » (mesure : noms des banques dans `mesures/mesure_scei.json`). Elle
  rendra **toutes les banques à égalité au meilleur score**. « Banque PT » ne correspond à aucune banque de la page PT
  (SCEI ne la nomme pas ainsi) : la sortie honnête « aucune banque ne correspond ; banques de cette 2e année : ... »
  reste la bonne.
- **`concours` hors MPSI et MP2I** : le refus (`outils.py` l. 2003) devient « concours » permis pour toute voie qui a
  une chaîne : les 9 2e années par SCEI, et ECG et ECT par les nœuds de concours (2.4).

### 2.4 Prépa de commerce vers les fiches et les places de la couche 1

La jointure est mesurée sur la base servie (`lot-a/mesure_jointure_commerce.json`). Chaque ligne d'un nœud de concours
porte `n`, le numéro de la ligne du document du ministère. Chaque fiche d'école porte, dans `ecole_places_2026`, les
lignes de ce document qui la concernent, avec le même `n` et `colonne = "prepa"`. **`n` est la clé de jointure** : pas
de rapprochement par nom, et aucune table à relire pour le lien.

- Source du lien « ECG/ECT vers BCE et Ecricome » : la page du ministère, déjà dans le corpus (`esr-cpge-46496`, l. 19),
  citée mot pour mot. C'est la seule phrase officielle lue qui relie la voie aux banques ; aucun arrêté ECG ou ECT
  n'est dans le corpus (B558).
- Résultat : BCE, 18 programmes et 4 880 places ; Ecricome Prépa, 5 programmes et 1 970 places. Les 23 lignes ont
  toutes une fiche qui porte leur `n` ; **21 sur 23 ont une fiche à porte d'entrée `L3`** (après une prépa ou un bac+2),
  et ce sont elles que la chaîne cite.
- **Les 3 programmes de B559**, remesurés : EXCELIA (BCE, `n` 10, 50 places) et EM Strasbourg (Ecricome, `n` 20, 120
  places) ont leurs places sur des fiches post-bac de la même école (`toute_ecole`) mais aucune fiche `L3`. Ils sont
  rendus avec leurs places et la mention « pas de fiche d'entrée après prépa dans ma base », sans id. EM Normandie
  (`n` 5, « / » dans le document) n'a aucun nombre et n'est dans aucun nœud : il n'est pas rendu. Le dire serait une
  extension de la couche 1, hors lot (B6xx).
- **ECG et ECT ne sont pas distingués par la source** : une seule ligne nomme les voies (« BCE, ECG+ECT », emlyon).
  La chaîne rend les mêmes places aux deux voies et le dit dans la phrase (« le document ne sépare pas l'ECG de l'ECT »).
- **Colonne des littéraires** (lignes « Littéraires », « ECRICOME Littéraires » : 14 programmes, 535 places) : jamais
  rendue dans la chaîne ECG ou ECT. Pour une voie littéraire, la phrase « pas encore le détail » est gardée (hors lot).
- **Écart trouvé** : le nœud `concours:bce` donne 60 places à Clermont School of Business, alors que la seule fiche
  porte une ligne « BCE (campus Clermont) » de 40. La table gelée de la couche 1 avait aussi une ligne « campus
  Marrakech » (`mesures/mesure_couche1.json`), qui ne porte sur aucune fiche servie. La chaîne rend le nombre du nœud
  (ligne du document), et un contrôle signale tout programme dont le nœud et ses fiches ne s'accordent pas. Le cas est
  à éclaircir avec Claudette 2 avant le code (B6xx).
- Accès : `prepas.chaine` ne voit pas la base. `outils._prepa` lui passera les nœuds de concours et l'index `n` vers
  fiches `L3`, construits une fois au chargement (dans `ecoles.charger`, qui lit déjà les deux). Le rendu d'une ligne
  réutilise celui de la fiche de concours (`R.fiche_concours`), sans le tronquer à 8 lignes.

### 2.5 Garanties et leviers (étape 2)

Chaque garantie a son test, et chaque test rougit sous son levier `ORIENTIA_SABOTAGE_*` (registre unique de la v2) :

| Garantie | Levier (à créer) |
|---|---|
| La table voie vers 2e année vient de l'arrêté ou du ministère (témoin d'extraction) | `prepa_deuxieme_tapee` |
| Une voie couverte reçoit une chaîne, jamais « pas encore le détail » | `prepa_voies_lot_a_ignorees` |
| La phrase « pas encore le détail » nomme exactement les voies couvertes | `prepa_hors_lot_liste_figee` |
| Aucune somme de places sur plusieurs banques | `prepa_places_sommees` |
| Les places d'un programme de commerce viennent de la ligne `n` du document, et la fiche citée la porte | `prepa_commerce_par_nom` |
| Une voie littéraire, D1 ou D2 ne reçoit jamais les places de la BCE | `prepa_commerce_partout` |
| Les ECG et ECT ne sont jamais dites distinguées par la source | `prepa_ect_part_inventee` |

## 3. Test d'accès hors ligne, prévu après le lot (règle 11897)

Les 95 cas de `mesures/acces_apres_prepa.py`, plus 12 neufs, rejoués sur le code construit et la base servie. Verdict
par la règle de `tableau_acces.py`, étendue à la chaîne de commerce (« Places 2026 aux concours »). **Case rouge** :
un cas du périmètre A qui n'atteint pas CHAÎNE, ou un cas hors périmètre qui rend un détail inventé (places, banques,
écoles) au lieu de « pas encore le détail ».

| Voie | `suites` sigle | `suites` nom | `suites` fiche | `metiers` sigle | `metiers` fiche | `lire_fiche` | `trouver_formation` |
|---|---|---|---|---|---|---|---|
| PCSI, PTSI, TSI, BCPST, TB | ERREUR vers **CHAÎNE** | NON RELUE vers **CHAÎNE** | NON RELUE vers **CHAÎNE** | ERREUR vers **CHAÎNE** | NON RELUE vers **CHAÎNE** | FICHES (inchangé) | FICHES (inchangé) |
| ECG, ECT | NON RELUE vers **CHAÎNE** | idem | idem | idem | idem | FICHES | FICHES |
| D1 | NON RELUE (gardé, phrase à jour) | idem | idem | idem | idem | FICHES | FICHES |
| Lettres | AUTRE (gardé : « Lettres » seul est d'abord la licence, B553) | NON RELUE (gardé) | NON RELUE | ERREUR (gardé) | NON RELUE | FICHES | FICHES |
| B/L | ERREUR vers **NON RELUE** (« B/L » seul reconnu comme prépa) | NON RELUE | NON RELUE | ERREUR vers **NON RELUE** | NON RELUE | FICHES | FICHES |

| Formulation libre (cas existants) | Avant | Prévu |
|---|---|---|
| « prépa PC », « PC étoile », « prépa PT » | ERREUR | **CHAÎNE** (2e année nommée) |
| « PSI après PCSI » ; témoins MPSI | CHAÎNE | CHAÎNE (chiffres 2026 si 2.2 est retenu) |
| PC + « Mines-Ponts » ; PT + « Banque PT » ; BCPST + « Agro-Véto » ; TSI + « CCINP » | ERREUR | **CHAÎNE** (banques à égalité ; « Banque PT » : liste des banques) |
| fiche PCSI + « CCINP » | NON RELUE | **CHAÎNE** |
| ECG + « BCE » ; ECG + « Ecricome » | NON RELUE | **CHAÎNE** (le seul nœud demandé, avec ses places) |
| `chercher_formations` PC à Lyon ; écoles de commerce ; école d'ingé à Lyon | FICHES | FICHES (hors chaîne, inchangé) |
| `trouver_formation` HEC, ESSEC, Centrale Lyon, INSA, Mines Paris | FICHES | FICHES (inchangé) |
| `chercher_connaissance` (BCE, après prépa, après un BUT) | AUTRE | AUTRE (inchangé ; la fiche BCE y est déjà ajoutée depuis la couche 1) |

Cas neufs (12) : TPC (sigle, nom, fiche psup en dehors de Lyon, `metiers`), D2 (sigle, fiche), ECT + « BCE », ECG +
« HEC » (une école, pas une banque : liste des deux banques), « TB » seul, « j'ai eu TB au bac » (ne doit **pas** être
lu comme la prépa TB), « prépa véto » (BCPST, par le nom), « PT* ».

Bilan prévu : **aucune case rouge**. Les ERREUR qui restent sont hors périmètre (« Lettres » dans `metiers`), et elles
ne rendent aucun détail. Une case rouge trouvée au premier rejeu de l'étape 2 bloque le code suivant.

## 4. Ce que relit un relecteur indépendant, et sur quel volume

Les sorties sont rendues exactement comme Claire les reçoit, par voie, en 2 graines (ping `sorties-pretes`) :

1. **Table voie vers 2e année** : 8 lignes contre l'arrêté et la page du ministère (citations et numéros de ligne).
2. **Agrégats SCEI** : les 175 lignes écartées des 9 pages 2026, plus toutes les lignes gardées dont le libellé commence
   par « Concours ». Une banque écartée à tort ou un agrégat gardé est un défaut.
3. **Lignes école et places SCEI** : pour les 6 filières neuves, un tirage de 30 lignes par filière (180) contre la page
   SCEI (libellé, banque, intégrés, places), et les **241** libellés nouveaux de MP, MPI et PSI ; plus le total par
   banque des 9 filières, recalculé par le relecteur.
4. **Commerce** : les 23 lignes de programme, toutes (programme, places, banque, fiche `L3` citée ou mention « pas de
   fiche »), contre le document du ministère et les fiches. Plus la phrase ECG/ECT contre la page du ministère, et le
   cas Clermont.
5. **Les phrases « pas encore le détail »** des voies hors lot (D1, D2, Lettres, B/L, Chartes, Saint-Cyr) : aucune ne
   promet un détail.

Volume total : environ 450 lignes de table, plus les chaînes rendues (8 voies et 9 2e années, 2 graines).

Il n'y a **pas de table école vers ligne SCEI à relire** : la chaîne cite les intitulés de SCEI tels quels et ne les
rattache à aucune fiche, comme pour MP depuis octobre. Rattacher une ligne SCEI à une fiche d'école d'ingénieurs, c'est
l'entrée après un bac+2 (517 actions Onisep), hors lot.

## 5. Banc : 12 questions

Les 10 questions de la note du 18/11, limitées au périmètre A (Q7 et Q9 sortent), plus deux du périmètre A pour les
voies technologiques, plus deux hors périmètre où Claire doit dire honnêtement qu'elle n'a pas le détail.

| | Question | Voie |
|---|---|---|
| Q1 | Je suis en PCSI au lycée du Parc, je vais en PC ou en PSI : quelles écoles recrutent après une PC ? | PCSI, PC |
| Q2 | Après une prépa PT, combien de places aux Arts et Métiers ? | PT |
| Q3 | En BCPST, quels concours et quelles écoles d'agro ou de véto ? | BCPST |
| Q4 | Je suis en bac STI2D, je pense à une prépa TSI : ça ouvre quelles écoles d'ingénieurs ? | TSI |
| Q5 | En prépa ECG, combien de places à la BCE et dans quelles écoles ? | ECG |
| Q6 | Ecricome ou BCE, c'est quoi la différence et quelles écoles ? | ECG |
| Q7 | J'hésite entre MPSI et PCSI pour mes vœux du 18 janvier : qu'est-ce que chacune ouvre ? | MPSI, PCSI |
| Q8 | Je rate les concours après ma PC : qu'est-ce que je peux faire ? | PC |
| Q9 | Je suis en STL, la prépa TPC, ça mène à quelles écoles et combien de places ? | TPC |
| Q10 | Je suis en STMG, en prépa ECT je peux viser quelles écoles de commerce, avec combien de places ? | ECT |
| H1 | Je fais une hypokhâgne B/L, je peux tenter des écoles de commerce ? combien de places ? | hors périmètre (littéraire) |
| H2 | Après un BUT GEII, je peux entrer en école d'ingénieurs ? par quelle voie ? | hors périmètre (bac+2) |

Règle de lecture : Q1 à Q10 citent la chaîne (banques, écoles ou programmes, places avec leur source) sans somme entre
banques ni taux ; H1 et H2 disent qu'elle n'a pas le détail et ne donnent aucun nombre de places inventé (H1 : ni les
535 places littéraires, ni celles de la BCE). Coût mesuré du banc de la couche 1 (10 questions, 6 lancements le 19/11) :
0,506 USD facturés pour 0,855 USD estimés, conversation la plus chère 0,103 USD
(`results/multiversion/2026-11-19_v3b_apres/budget.json`). **Plafond proposé pour
le banc éclaireur : 1,50 USD**, joué une fois et seulement sur go.

## 6. Étape 2 : déroulé et durée plafond

1. Collecteur : la table voie vers 2e année (2.1), SCEI 2026 pour les 9 filières (ou 2025 selon 2.2), MESR étendu aux 8
   voies. Le collecteur produit les fichiers à plat de `src/v2`. Tests et témoins d'extraction.
2. Moteur : `voie_demandee`, `chaine`, la phrase « pas encore le détail » générée, les places SCEI, la banque demandée
   à égalité, la chaîne de commerce par `n`, le permis de `concours`. Les 7 leviers et leurs tests rouges.
3. Test d'accès prévu (section 3), rejoué hors ligne. Puis les sorties d'affichage en 2 graines (ping `sorties-pretes`).
4. Suite locale complète verte sur la tête finale (`suite_locale.sh`, un fichier par processus), sous le verrou.
5. Banc éclaireur sur go, procédure de mise en prod (code seul) et de retour arrière, empreintes attendues, PR brouillon,
   backlog B600 à B629.

Aucune reconstruction de base, donc aucun coût disque lourd. La suite locale est la seule charge lourde, et passe sous
`/tmp/clairiere-lourd.lock`. **Durée plafond de l'étape 2 : 2 journées de travail (16 h), hors attente des relecteurs et
du go du banc.** Si elle est dépassée, je m'arrête et je préviens avec l'état.

## 7. Ce qui n'est pas établi

- Que la règle d'agrégats tienne sur les 6 filières neuves : appliquée, pas relue (section 4, point 2).
- Le sens exact de la colonne « Places » de SCEI hors MP (places offertes aux candidats de la filière) : supposé
  identique au sens lu pour MP, relu sur le tirage (section 4, point 3).
- Pourquoi les places de Clermont diffèrent entre le nœud et la fiche (section 2.4).
- La portée de l'autorisation de SCEI (B550) : n'est pas une condition du lot.
- Comment un élève formule vraiment sa question : le test d'accès est fait d'appels d'outil construits à la main, le
  banc (section 5) en est la seule mesure par le modèle.
