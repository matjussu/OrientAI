# Première relecture réelle : trois retraits à tort corrigés (ordre 2026-11-13-0921)

13/11/2026, Claudette 2. Hors ligne, 0 USD. Décisions de Matteo : 5 (villes et écoles gardées), 15253 (améliorer à
partir des cas réels, pas de nouveaux bancs), 15272 (dans le doute, pas de copie).

## 1. Le cas

Première conversation gardée en prod (questions de test de Matteo, 13/11 08h56-09h02), lue dans la console. Question :
« Prépa MPSI à Paris : mes chances ? ». Trace : consigne 7625536ef986, caviardage aa2e95de5c73. Retraits affichés :
prénom (1), nom (1), lien (1), tous à tort, aucune fuite.

| Retrait | Où | Cause, dans le code de ee844010 |
|---|---|---|
| « Paris » devient `[prénom]` | arguments `communes` de `chercher_formations` et `zone_visee` de `mettre_a_jour_profil` | `suivre` repasse chaque argument par toutes les règles ; « Paris » est au lexique des prénoms, et un argument seul n'a pas le « à » qui le protège dans la question |
| « Jacques Decour 23 % » devient « [prénom] [nom] 23 % » | réponse de Claire, liste des 14 MPSI parisiennes | règle du lexique sur la réponse : prénom à majuscule suivi d'un mot à majuscule. Le lycée a été retrouvé dans la base servie (2e86c1b31161) : la seule MPSI parisienne absente de la liste affichée |
| le lien Parcoursup devient `[lien]` | bloc « Sources » de la réponse | tout `https://` était retiré |

Reproduit à l'identique sur ee844010 (prénom 1, nom 1, lien 1, `communes` et `zone_visee` en `[prénom]`) avant toute
modification : c'est le témoin positif des tests `tests/relecture/test_relecture_reelle_2026_11_13.py`.

## 2. Le correctif

1. **La réponse et les étapes suivent l'élève.** Un prénom, un nom, un établissement ou un employeur n'y est retiré que
   s'il a été retiré de la question ou d'un message précédent de la même conversation, ou si une règle le désigne dans
   la réponse ET qu'il figure dans un message de l'élève.
   - **Exception 1, les forts** (e-mail, téléphone, numéro, date de naissance, adresse, lien) : toujours retirés là où
     une règle les voit. Raison : Claire remet en forme ce qu'on lui donne (« lea point roux chez exemple point fr »
     devient « lea.roux@exemple.fr »), et une forme déguisée ratée dans la question peut être rattrapée sous sa forme
     canonique (test `test_les_forts_restent_retires_dans_la_reponse`).
   - **Exception 2, la règle confirmée par l'élève** : une première version coupait toutes les règles faibles de la
     réponse. Mesure sur les bancs : +1 prénom en fuite sur le banc témoin, +1 employeur sur les bancs 3 et 4. Cause,
     lue sur le banc témoin (CV2-037, « Salut, Romain Nancy ici ») : la règle de la réponse rattrapait « Romain, » que la
     question ratait, et le suivi le retirait ensuite de la question. D'où la condition « et qu'il figure dans un
     message de l'élève » : « Romain » y figure, « Jacques Decour » non.
2. **Messages précédents.** `copie.preparer` reçoit tout ce que l'élève a écrit dans la conversation et que Claire a pu
   lire (mémoire de 2 h, et historique repris du front après une perte d'état : `_messages_eleve`, `src/api/v2.py`).
   Mémoire illisible : `None`, et la copie ne part pas, car un prénom donné plus tôt et repris par Claire ne serait plus
   retiré (test `test_messages_precedents_illisibles_pas_de_copie`).
3. **Arguments de lieu** (`commune`, `communes`, `zone_visee`, `ville`, `villes`, `region`, `departement`, `lieu`) : une
   commune n'y est jamais une personne, même retirée comme prénom ailleurs. Hors argument, une commune retirée comme
   prénom n'est pas suivie là où elle est employée comme lieu (« à Paris »).
4. **Liens publics gardés.** Domaines des liens que Claire cite dans ses propres sources, extraits par script
   (`scripts/relecture/extraire_domaines_publics.py` : corpus des procédures, chaînes de `src/v2`, base servie
   2e86c1b31161 ; 28 domaines, réseaux sociaux exclus), plus tout `gouv.fr`. Un tel lien est gardé des deux côtés, rien
   n'est retiré à l'intérieur (« g_ta_cod=45640 » n'est pas un code postal), et il n'est pas un signe fort. Un « @ »
   dans le lien le fait retirer quand même. `domaines_publics.json` entre dans `caviardage_sha`.

Levier de falsification ajouté (règle 9) : `ORIENTIA_SABOTAGE_RELECTURE=reponse_regles_completes` remet la réponse et
les étapes sous toutes les règles ; le test du cas réel rougit (`test_falsification_regles_completes_rougit`). Le
suivi des messages précédents se falsifie par le levier existant `reponse_libre`.

## 3. Bancs existants rejoués (aucun nouveau banc)

`mesurer_bancs.py`, agrégés seulement : les bancs 3 et 4 ne se lisent pas cas par cas. Avant = arbre de ee844010, après
= cette branche. Détail : `bancs_avant.json`, `bancs_apres.json`.

| Banc | Cas | Fuites (toutes étiquettes) | Fuites fortes dans les copies écrites | Copies écrites | Passages à garder perdus | Retraits dans les réponses |
|---|---|---|---|---|---|---|
| `caviardage.jsonl` | 300 | 7 -> 7 (identiques) | 0 -> 0 | 298 -> 298 | 9 -> 9 / 673 | 75 -> 73 |
| `caviardage_temoin.jsonl` | 150 | 21 -> 21 (identiques) | 0 -> 0 | 149 -> 149 | 7 -> 6 / 331 | 22 -> 21 |
| `caviardage_temoin3.jsonl` | 150 | 22 -> 22 (identiques) | 0 -> 0 | 148 -> 148 | 16 -> 16 / 393 | 35 -> 33 |
| `caviardage_temoin4.jsonl` | 150 | 28 -> 28 (identiques) | 11 -> 11 (identiques) | 135 -> 135 | 18 -> 18 / 405 | 15 -> 14 |
| **Cas réel du 13/11** | 1 | 0 -> 0 | 0 -> 0 | 1 -> 1 | 3 retraits à tort -> 0 | 3 -> 0 (et 2 arguments) |

Fuites identiques étiquette par étiquette sur les quatre bancs. Sur les bancs 1 et 2 (seuls lus), les quatre retraits
disparus ont été relus un à un : « Si » (début de phrase) et « France » dans deux réponses, « Paris » dans une réponse
et dans sa question (le suivi ne le reprend plus là où il est un lieu) ; tous à tort. Les trois disparus des bancs 3 et
4 n'ont pas été lus.

**Lecture honnête du gain** : il est faible sur les bancs (7 retraits en moins sur 1 175, dont 6 dans les réponses) parce qu'ils ont été écrits à
la main, avec des réponses courtes, sans liste d'établissements, sans liens ni étapes. Le cas réel en a trois dans une
seule réponse. Les bancs disent surtout que rien n'a fui de plus ; le gain se mesurera sur les relectures réelles.

## 4. Ce qui reste (backlog)

B391 : un lycée au nom de personne écrit par l'élève lui-même (« Jacques Decour ou Chaptal pour la MPSI ? ») part encore
de la question, et « MPSI à Jacques Decour » est lu comme l'établissement actuel. Mesure : 867 établissements sur 5 967
de la base servie commencent par un prénom du lexique suivi d'un mot à majuscule.

## 5. Suite complète et témoin d'environnement (13/11 après-midi)

- Tests de la relecture : 171 verts sur dfa14b7b.
- Suite complète sur dfa14b7b : coupée par une borne de 30 min à 98 %, avec 101 échecs, tous dans des tests de donnée.
  Les 93 tests non joués, rejoués à part : 1 échec, 3 erreurs.
- Témoin : ces 194 ids rejoués un fichier à la fois, sous chien de garde (C: disponible < 10 Go : arrêt), sur la branche
  puis sur ee844010 (git archive, même donnée). 105 rouges des deux côtés, **identiques ligne à ligne** : ils tiennent à
  la base locale du worktree (v2r, `53587eaf2615`, B393), pas au correctif. Traces :
  `_orientai-ref/recuperation-conversations-2026-11-12/temoin-2026-11-13/` (`temoin.sh`, `rouges_*.txt`, `garde.log`).
- Ces échecs ont causé les plantages WSL du jour : chaque échec garde sa copie de la base (348 Mo), soit ~35 Go sur la
  suite, plus que l'espace libre de C: (B392, `mesure.tsv`).
