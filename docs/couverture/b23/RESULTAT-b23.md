# B23 : fréquence mesurée sur les archives des bancs (08/10/2026, ordre 2026-10-08-1350)

Mesure hors ligne, aucun appel de modèle, aucun correctif (pas de correctif sans go).

- Script : `docs/couverture/b23/mesure_b23.py`, lancé sur la base servie en prod (`data/processed/base_etape_c.sqlite`,
  fichier `0174aadc8313`) :
  `PYTHONPATH=. python3 docs/couverture/b23/mesure_b23.py data/processed/base_etape_c.sqlite > docs/couverture/b23/mesure_b23.json`
- Sortie : `docs/couverture/b23/mesure_b23.json` (sha256 `56cb00165519`).

## Ce que le script compte

1. Il lit tous les `.json` et `.jsonl` de `results/` qui contiennent un appel `trouver_formation`, soit 88 fichiers du
   25/09 au 08/10 : les bancs multiversion, les rebancs et les témoins de prod. Chaque tour n'est compté qu'une fois,
   avec le texte de la réponse comme clé, parce qu'un même tour est souvent recopié dans plusieurs exports.
2. Pour chaque appel, il prend N, le nombre de candidats, dans la sortie archivée de l'outil (`N candidat(s), les 10
   plus proches`). Quand l'archive ne garde que les événements du flux (témoins de prod, passes du 04 et du 05/10), il
   rejoue l'appel sur la base passée en argument.
3. Il cherche N, écrit en chiffres, dans le texte de la réponse.
4. Il rejoue l'appel pour obtenir le **groupe au meilleur score**, c'est-à-dire les fiches qui correspondent à toute la
   requête. Si N vaut ce groupe, le nombre dit est un vrai compte. Si N le dépasse, des correspondances partielles ont
   été comptées : c'est la faute B23. Le groupe n'est retenu que si le rejeu redonne le même N que l'archive, sinon la
   base a changé et le cas reste indéterminé.
5. Un N que rend aussi un autre outil du même tour, par exemple « 20 formation(s) trouvée(s) » de `chercher_masters`,
   est marqué comme une coïncidence.

## Résultat

| | tours |
|---|---|
| Tours uniques avec au moins un `trouver_formation` | 242 |
| dont au moins un appel tronqué (N > montrés) | 156 |
| dont exposés à B23 (appel tronqué ET correspondances partielles, N > groupe) | 126 |
| dont N repris dans la réponse | 8 |
| dont N > groupe | 3 |
| **dont faute B23 selon le script** | **2** |

Les 8 tours, un par un :

| Archive | Question | N / groupe | Phrase | Lecture |
|---|---|---|---|---|
| `demo/2026-10-08-lot4-prod-temoins/reponses.json` | BTS SIO, quels métiers | 985 / 416 | « ma base recense 985 BTS SIO en France » | **faute B23**, le cas d'origine |
| `multiversion/2026-09-26_v2e4/palier1b/v2e4r__gatef.jsonl` | Poitiers, PASS ou LAS maths | 16 / 13 | « une recherche par mot-clé « Parcours d'accès santé » à Poitiers a listé 16 formations, dont je n'en ai vu que 10 » | faute selon le script ; **limite** à la lecture : le nombre est attribué à la recherche, il n'est pas présenté comme un compte de PASS |
| `demo/2026-10-05-metiers/reponses_v2h_passe2.json` | métiers avec une MPSI | 124 / 124 | « ma base recense 124 classes de MPSI en France » | juste (toutes les fiches correspondent) |
| `demo/2026-10-06-metiers-v05/reponses_passe1.json` | métiers avec une MPSI | 124 / 124 | « ma base Parcoursup recense 124 prépas MPSI » | juste |
| `multiversion/2026-09-26_v2e4/.../v2e4__vertical` (4 copies) | PASS Lille | 13 / 13 | « 13 options différentes » | juste |
| `multiversion/2026-09-26_v2e4/.../v2e4__gatef` (3 copies) | PASS Lille | 13 / 13 | « **13 options différentes** » | juste |
| `multiversion/2026-09-26_v2e4/palier1b/v2e4r__gatef.jsonl` | PASS Lille | 13 / 13 | « une seule des 13 formations PASS » | juste |
| `multiversion/2026-09-26_v2e4/.../v2e4__vertical` (4 copies) | Toulouse, licence plan B | 20 / 6 | « j'ai trouvé 20 masters en informatique » | coïncidence : 20 est le compte exact de `chercher_masters` dans le même tour |

**Fréquence** : 1 faute nette et 1 cas limite sur 126 tours exposés, soit 0,8 % (1,6 % avec le cas limite). Sur les
8 fois où le nombre de candidats est repris, 5 sont des comptes justes, ceux où toutes les fiches correspondent à la
requête.

## Limites de la mesure

- **Paraphrases** : la recherche porte sur N écrit en chiffres. Une reprise arrondie (« près de 1 000 ») lui échappe.
  Contrôle fait : les phrases de compte des tours tronqués, c'est-à-dire un verbe de compte, un nom de formation et un
  nombre supérieur à 10, sont listées par le même script (`tours_tronques_phrases_de_compte`, 10 tours). Je les ai
  relues : aucune ne reprend un nombre de candidats.
- **Appels illisibles** : 32 appels n'ont pas de compte lisible (sortie non archivée, appel en erreur ou coupé par le
  plafond). Ils ne sont pas comptés dans les 126.
- **Groupe rejoué sur la base actuelle** : il n'est retenu que si le rejeu redonne le N archivé (point 4). Sur les
  8 tours, il le redonne partout où l'archive porte N.
- **Portée** : la mesure ne couvre que `trouver_formation`. Le même tour de Poitiers dit aussi « la liste nationale des
  PASS compte 287 formations, dont seules les 10 premières m'ont été montrées », un nombre qui vient de
  `chercher_formations` (287 trouvées, 10 montrées). Je n'ai pas mesuré si `chercher_formations` compte lui aussi des
  correspondances partielles. Relevé par Jarvis le 08/10.
- **Témoin positif** : le cas d'origine (985 BTS SIO) est retrouvé et classé faute par le script, sans traitement
  particulier.

## Conséquence pour la suite (pas de correctif sans go)

La faute est rare : 1 réponse nette sur 126 tours exposés. Elle vient d'un mécanisme : l'outil rend un nombre de
candidats que rien ne distingue d'un compte. Le correctif proposé dans le BACKLOG ne demande aucune phrase insérée dans
la réponse, il porte sur le texte de l'outil : rendre le nombre au meilleur score à côté du nombre de candidats, ou ne
plus rendre ce dernier. Il n'est utile que si Matteo juge que le cas mérite un correctif.
