# Construction de la base v2t (lot Dauphine), 30/10/2026

Commande : `python -m src.collect.base_etape_c --sans-copie-resultats`, au tour de Jarvis, au premier plan, sous `ulimit -v`
de 5 Go. Code : `ad949fca` (branche `feat/dauphine-lot`). Corpus 8b4c63e7f491, le même que celui de la v2s.

| Essai | Résultat | Durée, pic mémoire |
|---|---|---|
| 1 (872f03d3) | refusée : T-FIL-PERIMETRE, T-ECO-PERIMETRE, T-METIER-NATURE, T-METIER-RELU, T-METIER-NOMS | 227 s, 2,86 Go |
| 2 (ba94200f) | refusée : T-COHERENCE, T-PRINCIPAL | 238 s, 2,87 Go |
| 3 (ad949fca) | **acceptée**, 0 faute ; base `66c2ea16553c` (fichier), empreinte canonique `a94997066ee9` | 302 s, 3,43 Go |

Corrections entre les essais : contrat, sections 9 et 10. Aucun contrôle n'a été assoupli.

## Diff contre la v2s (a54f69f9a042), table par table

Fichier : `diff_v2s_vers_v2t_2026-10-30.txt` (`docs/v2/mesures/diff_bases.py`, 24 s, 1,77 Go). Il ne montre que des
ajouts, sauf dans `meta`.

| Table | Ajoutées | Retirées | Lecture |
|---|---|---|---|
| formation | 130 | 0 | les fiches neuves (99 `autre`, 31 `master`) |
| lieu | 130 | 0 | 128 à Paris, 2 à Tunis sans coordonnées |
| valeur | 1 302 | 0 | champs `site_*` |
| source | 532 | 0 | une ligne par page citée |
| lien | 314 | 0 | 182 `poursuite_site`, 130 `rangee_dans` vers `dom:site:universite`, 1 `sous_domaine_de`, 1 `affiche_comme` |
| noeud | 133 | 0 | 130 fiches, plus la racine, le poste et le libellé de `dom:site` |
| identifiant | 394 | 0 | url du site, UAI et clés (`cle_insersup_site`, `cle_mention_site`) |
| champ | 11 | 0 | `site_*` |
| regle | 2 | 0 | `site_dauphine_2026`, `site_dauphine_affichage_2026` |
| meta | 3 | 2 | `controles_socle` et `entrees` changent (voir ci-dessous) ; `site_dauphine` est nouvelle |

`meta.entrees` : le corpus et la table d'inclusion ont le même sha (seul le chemin change). `table_champs`, `regles.csv`
et `sources_statut.csv` ont été changés volontairement, et `site_dauphine` est une nouvelle entrée.
`meta.controles_socle` : 0 faute. 533 alarmes de plus : 532 « source au statut de licence SUPPOSÉ », une par page du
site (U8 = A), et « libellés d'affichage à relire : 1 » (B330). Aucune alarme ne disparaît.

## Effets annoncés (contrat, section 10)

- 0 fiche `univ:` dans `rangement_lu`.
- Phrase de périmètre, rattachements et domaines couverts identiques à ceux de la v2s (`Perimetre.depuis_base`).
- `connaissance.compte_base` : 33 501 avant comme après.
- Alarme « libellés d'affichage à relire (P12) : 1 ».

## Comptes du module (meta `site_dauphine`)

130 fiches neuves (117 par InserSup, 13 par le M1 de leur mention). Domaine de la clé, écrit seulement dans
`domaine_regle` : 78 éco-gestion, 18 droit, 17 informatique, 8 lettres-communication, 5 sciences fondamentales,
3 sciences humaines, 1 arts. 182 poursuites, dont 4 vers une formation restée dehors, non liées, et 21 vers une page qui
n'est pas une fiche. Valeurs ambiguës, non écrites (B328) : le M1 Mathématiques appliquées.

## Témoin B324 sur la base v2t, outils encore ceux de la v2s

`b324_base_v2t_outils_v2s_2026-10-30.json` : les outils se construisent (4,1 s, 241 Mo). `suites` psup:25821 donne
toujours 0, attendu tant que `outils.py` ne lit pas `poursuite_site` ; le contrôle psup:10001 donne 59 suites et
78 métiers, sans changement.

## Tests qui lisent la base locale

`tests/test_v2r_p1.py` et `tests/test_eco_gestion_lot1.py` : 58 réussis, 0 ignoré, 106 s, 3,7 Go,
`-o tmp_path_retention_policy=failed`, basetemp dans le scratchpad.
