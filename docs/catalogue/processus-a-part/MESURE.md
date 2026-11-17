# Construction de la base C en deux processus : mesure avant/après (16-17/11/2026)

Ordre 2026-11-16-1340 (périmètre C avant le 18/01), demande de Matteo 15591 relayée par Jarvis : sortir les contrôles
de la construction dans un processus à part, pour que chaque commande tienne nettement sous les 10 min d'une commande
de session (au-delà, Claude Code la coupe).

## Ce qui change

`python -m src.collect.base_etape_c` garde sa forme en un seul processus (même résultat, même code de contrôle). Deux
drapeaux s'ajoutent :

```bash
python -m src.collect.base_etape_c --corpus <b2.json> --sortie DIR --sans-copie-resultats --sans-controles
python -m src.collect.base_etape_c --sortie DIR --sans-copie-resultats --controler-seulement [--ecrire-reference-derive]
```

- La première écrit `DIR/base_etape_c.sqlite.a_controler`. La méta y porte, sous `etat_construction`, ce que les
  contrôles lisent de la construction elle-même et non du fichier : les fautes du lot PASS/LAS (T-B31-PREFIXE,
  T-SANTE-BLOC), les alarmes de construction, les leviers `ORIENTIA_SABOTAGE_*` vus.
- La seconde relit ce fichier, retire `etat_construction`, joue les contrôles (`controler_et_promouvoir`, la même
  fonction que la commande en un seul processus), puis promeut la base ou la renomme en `.refusee`.
- Refus sans contrôle (code 2) : fichier absent, état de construction absent, leviers de sabotage différents entre
  les deux processus (`tests/test_base_c_deux_temps.py`).

## Mesures

Machine sur secteur (Win32_Battery BatteryStatus 2, 100 %), charge 0,5 au départ, verrou `clairiere-lourd` tenu,
`garde.sh 10240`, `timeout -s KILL 590` sur python, `/usr/bin/time -v`. Branche `feat/v2-milieu-des-etudes` à cd12b036
plus le découpage. Corpus `~/projets/_orientai-ref/catalogue-2026-11-16/temoin_branche/formations_etape_b2.json`.
Traces : `~/projets/_orientai-ref/v2-milieu-2026-11-16/processus-a-part/{avant,apres,falsif}/`.

| Commande | Durée (horloge) | Mesurée de l'intérieur | Pic mémoire |
|---|---|---|---|
| Avant : un seul processus (cd12b036) | 5 min 37 s | | 2,9 Go |
| Après : `--sans-controles` | 4 min 28 s | construction 227 s | 2,9 Go |
| Après : `--controler-seulement` | 1 min 40 s | contrôles 92 s | 170 Mo |

Ce soir la commande en un seul processus tenait déjà sous 10 min (5 min 37). Le 16/11 vers 19h30, PC sur batterie,
elle dépassait 590 s et était tuée. Le découpage ne rend pas la construction plus rapide : il retire environ 1 min 40
de la commande la plus longue, et les contrôles ne demandent plus que 170 Mo au lieu de 2,9 Go. Non mesuré : la durée
des deux commandes sur batterie.

Écart d'environ 40 s entre l'horloge (268 s) et la construction mesurée de l'intérieur (227 s) : imports et sortie du
processus. Non décomposé.

## Témoins

- **Identité** : les deux bases (un processus, deux processus) sont refusées par le seul T-DERIVE (7 922 faits sur
  49 152 hors référence, attendu sur la branche, le geste se fait avec le train). Elles ont la même empreinte
  canonique `2d23b5c4babd`, les mêmes comptes par table, les mêmes clés de méta (sans `etat_construction`) et le même
  bloc `controles_socle` à l'octet (sha256 `cbe711ccaa2f`).
- **Ce témoin est aveugle sur le transfert des fautes du lot PASS/LAS** : elles sont vides sur la vraie donnée.
  Falsification : construction avec `ORIENTIA_SABOTAGE_C=sante_bloc_h4_seul --sans-controles`, puis contrôle dans un
  second processus avec le même levier. Refus par T-SANTE-BLOC (5 fautes montrées, psup:26648, 26671, 26678...) en
  plus de T-DERIVE. T-SANTE-BLOC n'a qu'un producteur, `Constructeur.fautes_lot` pendant la construction
  (`grep -rn T-SANTE-BLOC src/`) : sans le transfert, cette faute ne pourrait pas apparaître.
- **Garde des leviers** : neutraliser `leviers_sabotage` par injection (conftest jetable) fait rougir deux des trois
  tests de `tests/test_base_c_deux_temps.py`. Le troisième (lecture des seules variables `ORIENTIA_SABOTAGE_*` non
  vides) n'a pas été falsifié séparément.

## Non changé

Le manifeste écrit à la promotion relit la méta dans la base : ses clés imbriquées sortent triées (la table `meta`
les stocke avec `sort_keys`). Contenu identique, ordre des clés différent de l'ancien manifeste. Non mesuré sur une
base promue, les trois bases de cette mesure ont été refusées.
