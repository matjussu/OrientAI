# Trace des appels d'outils (B844) : mesures du 03/12/2026

Ordre 2026-12-03-0949 (Jarvis), Claudette 2. Code : `src/api/trace_outils.py`, branché dans `_journal`
(`src/api/v2.py`) ; tests : `tests/api/test_trace_outils.py` ; lecteur : `scripts/lire_trace_outils.py`.

## 1. Taille et temps sur un tour large

`mesure_taille.py` (ce dossier) rejoue hors ligne 9 appels réels d'outils sur la base servie (fichier 06178b961537),
sans modèle ni réseau, dans la forme de `trace["outils"]` du pipeline : deux recherches de MPSI en Île-de-France, une
`trouver_formation`, deux `lire_fiche` en détail, `suites`, `comparer`, `chercher_masters`, `chercher_connaissance`.

| Mesure | Valeur |
|---|---|
| Appels | 9, aucun en erreur |
| Identifiants rendus par appel | 33, 20, 10, 3, 1, 0, 2, 20, 0 |
| Taille du champ `outils_detail` | 2 979 octets ; 3 003 avec les lieux en clair (ordre 2026-12-03-1055, rejoué le 03/12) |
| Temps de calcul de la trace | 0,177 ms par tour (moyenne de 100) ; 0,145 ms au rejeu du 03/12 après l'ordre 1055 |

Pour comparer, la ligne du tour telle qu'elle existe : 1 915 octets en médiane, 3 691 au plus, sur les 83 lignes de tour
du journal Railway du 01/12 (`~/projets/clairiere/ref/seance-simulee-2026-12-01/sortie/journal-moteur-railway-2026-12-01.txt`).

**Pire cas borné, calculé** (pas observé) : 11 appels exécutés (le pipeline en exécute au plus 6 recherches, 4 gratuits
et 1 lecture d'office : `PLAFOND_OUTILS`, `GRATUITS_MAX`, `src/v2/pipeline.py`) à 50 identifiants longs chacun, plus 40
appels refusés au plafond, plus 30 identifiants dans « Ma liste » : 31 entrées (30 et une marque `tronque`), 18 447
octets. **Depuis les lieux en clair (ordre 2026-12-03-1055)**, s'y ajoutent au plus 5 232 octets par appel exécuté
(trois listes de lieux à 20 valeurs de 80 caractères, et `pres_de`), 57 552 pour 11 appels : calculé par
`lieux_pire_cas()` du même script, pas observé. Mesure sur les traces archivées de `results/` (6 971 appels distincts
hors profil, relevé du 03/12) : 2 049 appels portent un lieu, 8 octets de lieux en médiane, 80 au plus ; listes de 13
valeurs au plus (`departements`), noms de 69 caractères au plus.

## 2. Ce qui en découle

- **Ligne à part.** La trace s'écrit sur une seconde ligne (`"trace": "outils"`, même `request_id`) : la ligne du tour
  garde sa forme et sa taille, et ses lecteurs, qui filtrent sur `route`, ne voient pas de ligne en plus.
- **Bornes** : 50 identifiants par appel (la `limite` la plus haute que le schéma permet aux recherches, `le=50`), 30
  appels par tour, avec le compte de ce qui dépasse (`n_ids`, `tronque`).
- **Pas d'interrupteur.** 0,18 ms sur un tour dont la médiane est de l'ordre de la minute, et une ligne de 3 Ko : aucun
  coût mesurable qui justifierait de pouvoir l'éteindre (consigne de l'ordre). Elle est allumée d'office.
- **Non établi** : la longueur au-delà de laquelle Railway ne lit plus une ligne comme du JSON. Aucune documentation
  trouvée le 03/12 (recherche web) ; un fil du forum Railway dit qu'un seuil existe sans le chiffrer. Mesure la moins
  chère, après la mise en prod : lire avec `railway logs` la ligne de trace d'un tour à 6 outils ou plus et vérifier
  qu'elle se relit entière (`scripts/lire_trace_outils.py`).

## 3. Ce qui est gardé, et ce qui ne l'est pas

Par appel : `nom`, `args` filtrés, `ids` (identifiants rendus), `n_ids`, `sortie` (12 premiers caractères du sha256 du
texte lu par le modèle), `car` (sa longueur), `s` (durée), `erreur` (booléen, ou `plafond`), et `execute: false` ou
`par_le_code: true` quand c'est le cas. Par tour : `liste_depart`, les identifiants de « Ma liste » reçus au début du
tour (None sans mémoire).

Arguments, par nom de champ (`CLASSES`, 42 noms de champs hors `mettre_a_jour_profil`, relevés sur le catalogue servi) :

| Classe | Champs | Ce qui est écrit |
|---|---|---|
| garde | énumérations, identifiants, nombres, booléens, termes du catalogue (`filieres`, `intitule_contient`, `mention_contient`, `secteurs`, `mention`, `metier`, `concours`, `champs`, `tri`) | la valeur ; un terme de plus de 80 caractères passe en empreinte, un `id` qui n'a pas la forme d'un identifiant aussi |
| lieu | `communes`, `commune`, `departements`, `departement`, `regions`, `regions_academiques`, `nom` (de `trouver_commune`), et dans `pres_de` | la valeur, en clair (ordre 2026-12-03-1055) ; une valeur de plus de 80 caractères passe en empreinte, une liste est coupée à 20 valeurs avec le compte du reste. Avant : le nombre de valeurs seulement |
| libre | `texte` (de `trouver_formation`), `question` (de `chercher_connaissance`), tout champ inconnu | empreinte et longueur |
| profil | tous les arguments de `mettre_a_jour_profil` | les noms des champs remplis |

Pourquoi les lieux sont en clair (ordre 2026-12-03-1055, décision de Matteo 16445 puis 16450) : la ville sert à
rejouer une recherche et dit peu de l'élève. Le contrôle réel du 03/12 (`ref/controle-trace-2026-12-03/`) a montré que
la règle d'avant ne tenait pas : `pres_de` arrivait en chaîne JSON, classé `garde`, et la ville passait telle quelle,
alors qu'elle était comptée dans `communes`. Une empreinte n'aurait rien protégé : elle se retrouve en hachant les
quelque 35 000 communes. Le lieu du profil (`mettre_a_jour_profil`) reste fermé : seuls les noms de champs passent.

Objets et listes envoyés en chaîne JSON (`NON_CHAINE`, 12 champs objet ou liste du catalogue servi hors profil) : la
trace les décode, comme le code des outils (`_objets_decodes`, `src/v2/outils.py`), et rend la même forme que pour un
objet ; une chaîne qui ne se décode pas passe en empreinte. Mesure du 03/12 sur les traces archivées de `results/`
(7 784 appels distincts) : `pres_de` en chaîne 1 156 fois sur 1 162, `tri` 220 sur 222, `communes` 2 sur 295 (envoyés
à `chercher_masters`, qui n'a pas ce champ), les 15 autres listes jamais. Sur la trace réelle du 03/12 : `pres_de`, 4
appels sur 4. Les arguments des appels refusés au plafond, eux, restent une chaîne entière (`illisible`) : le pipeline
les enregistre bruts, sans les décoder (`src/v2/pipeline.py`, branche du plafond) ; 6 appels sur 14 le 03/12 (B852).

Pourquoi les empreintes de texte libre ne sont pas salées : elles servent à reconnaître deux fois la même recherche
dans un tour ou d'un tour à l'autre, pas à la retrouver. Un texte court et devinable reste devinable : c'est pourquoi la
question de l'élève elle-même n'est jamais passée, seulement ce que le modèle met dans `texte` ou `question`.
