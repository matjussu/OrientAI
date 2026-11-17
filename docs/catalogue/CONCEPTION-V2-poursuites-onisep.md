# Vague 2 : poursuites d'études nationales de l'Onisep, conception

Ordre 2026-11-16-1340, suite de la vague 2. Claudette 2, 16/11/2026. À valider par Jarvis avant construction, parce que
le moteur doit changer (`src_v2_sha`, v2x).

## 1. La donnée

Idéo-Fiches formations de l'Onisep : 2 349 fiches, licence ODbL, citée (décision D2 de Matteo). Brut :
`_orientai-ref/v2-milieu-2026-11-16/bruts/onisep_fiches_formations.zip`, sha 4fc73fba123e. Il entrera au verrou des
sources à la construction.

570 fiches ont un bloc `poursuites_etudes` : 2 664 liens d'une formation (FOR) vers une autre (FOR, avec son libellé).
Ces liens sont **nationaux**, de diplôme à diplôme. Par exemple : « BTS comptabilité et gestion » vers « licence pro
mention métiers de la gestion et de la comptabilité : comptabilité et paie ». Ils ne vont jamais d'une fiche vers une
autre fiche.

## 2. Raccord à la base (mesuré le 16/11 sur la base V2 construite)

- **Départ** : le nœud de diplôme national de la base qui porte l'identifiant `onisep_for`, déjà posé par le lot
  métiers (618 nœuds `dn:`). Les fiches de la base y sont reliées par `releve_de`.
- **Arrivée** : un nœud `dn:` par son `onisep_for`. Pour une licence pro, c'est la mention normée d'une licence pro née
  de SISE (« licence pro mention X » donne X). Sur les 439 arrivées en licence pro d'Onisep, 396 ont leur mention
  parmi les 1 086 licences pro neuves.
- **Liens dont les deux bouts sont en base : 632.** 287 vont d'un `dn:` vers un `dn:`, 345 d'un `dn:` vers une mention
  de licence pro. Les plus nombreux : BTS vers licence pro (230), BUT vers master (107), licence vers master.
  1 556 liens restent hors base, au départ ou à l'arrivée (écoles, DCG, titres non couverts).

**Tirage relu à la main** (`relecture/poursuites_onisep.py`, graine 20261118, 30 liens) : **30 sur 30 justes.** Le
départ et l'arrivée en base sont bien les formations nommées par Onisep (libellé identique, ou mention normée
identique pour les licences pro). Aucun raccord approché : le départ et l'arrivée `dn:` passent par l'identifiant
Onisep, la licence pro par une égalité exacte de la mention normée. Exemples :
- BTS SIO vers « licence pro métiers de l'informatique : administration et sécurité des systèmes et des réseaux », 11
  fiches en base ;
- licence de philosophie vers « master histoire et philosophie des sciences ».

## 3. Pourquoi le moteur doit changer

La seule suite de fiche à fiche que le moteur lit aujourd'hui, `poursuite_site` (`_suites_site`, `src/v2/outils.py`),
s'affiche comme « poursuites que l'université indique sur son site (pages lues le 22/10/2026) ». Y verser les liens
Onisep leur donnerait une **fausse attribution**. Il y a aussi deux autres obstacles :
- la nature `poursuite_possible` est réservée aux étapes génériques (T-METIER-NATURE l'exige vers un nœud `etape`) ;
- la table `lien` n'accepte qu'une liste fermée de natures (`src/base_c/__init__.py`).

## 4. Proposition

1. **Graphe.**
   - Des nœuds `dn:lp:<mention>` (diplôme national, licence pro), un par mention ; chaque licence pro née de SISE s'y
     relie par `releve_de`, règle exacte de mention normée.
   - Une nature neuve, `poursuite_onisep`, d'un `dn:` vers un `dn:`. Elle porte la preuve (les deux FOR et leurs
     libellés verbatim), la source Onisep (ODbL) et le statut `exact_code`.
   - Le contrôle T-ONISEP-POURSUITE refusera :
     - un lien dont un bout ne porte pas l'identifiant Onisep du lien ;
     - un lien absent du brut ;
     - une arrivée en licence pro sans mention égale.
     Il sera falsifié par des leviers.
2. **Moteur (v2x).** `lire_fiche` lit, pour la mention nationale de la fiche, une section
   « Poursuites d'études citées par l'Onisep après ce diplôme (au niveau national ; aucune n'est une garantie
   d'admission) ». Chaque arrivée vient avec son nombre de fiches en base, pour que Claire puisse les chercher, et la
   source est citée. Attribution « selon l'Onisep », jamais « l'université ». Aucune phrase forcée : c'est une donnée
   lue.
3. **Tests.**
   - Falsification des leviers.
   - Test d'accès hors ligne : sur 5 départs du tirage, un élève qui demande « après un BTS SIO je peux faire quoi »
     doit voir la section, que ce soit par `lire_fiche` ou par `trouver_formation` suivi de `lire_fiche`.
   - Le banc éclaireur avant le grand banc, sur go et avec un plafond annoncé.

## 5. À décider

- **Go pour la v2x**, c'est-à-dire un changement de `src_v2_sha` ; ou attendre le train 1 pour l'embarquer.
- **Où l'afficher** :
  - dans `lire_fiche` en mode `detail` seulement, comme les inscrits (choix prudent) ;
  - ou aussi en mode essentiel, en une ligne de compte (« 7 poursuites citées par l'Onisep, `detail=true` »).

## 6. État au 16/11, 19h40 (GO de Jarvis : développer maintenant, en prod seulement avec le train 1)

- Construit dans `src/collect/graphe_poursuites_onisep.py` : nœuds `dn:lp:`, nature `poursuite_onisep` (schéma de la
  table `lien` élargi), règles `onisep_poursuite` et `sise_lp_mention`, source au verrou (`onisep_ideo_fiches_formations`,
  URL de data.onisep.fr vérifiée par l'empreinte). T-FIL-NIVEAU admet les deux liens neufs. Base construite : 632 liens,
  contrôles verts sauf T-DERIVE (geste du train).
- T-ONISEP-POURSUITE vérifie le couple dans le brut, l'identifiant Onisep aux deux bouts, la mention exacte et le FOR posé
  sur un `dn:lp:`. Il est falsifié par trois leviers (`tests/test_poursuites_onisep.py`).
- Moteur : `src/v2/poursuites.py`, appelé par `lire_fiche`. En essentiel, une ligne de compte ; en détail, la liste par
  diplôme de départ, chaque arrivée avec son nombre de fiches en base. Levier `poursuites_sans_attribution`
  (`tests/test_v2_poursuites.py`). `src_v2_sha` change.
- Test d'accès hors ligne (`relecture/acces/`), mots d'un élève puis `trouver_formation` puis `lire_fiche` : **5 sur 5
  verts** (BTS comptabilité et gestion, BTS SIO, licence de droit, BUT MMI, BTS maintenance des systèmes). La section
  apparaît en essentiel et en détail.
