# Banc éclaireur B26 / B30 (critère C8, go de Matteo 11929), rapport brut

- Code : 44337258 (`src_v2_sha` 2d580ad92793, relevé dans l'empreinte du banc), prompt v6 `733f41e451a5`, base
  `943d7a1d9d2d`. Plan `m1m5`, questions M1 et M2, 1 passe, préfixe `eclaireur_b26`.
- Coût : **0,0518 USD facturés** (0,1395 au tarif plein), plafond 0,25.
- Sortie : `reponses_eclaireur_b26_v2i.json`. Lecture complète des deux tours, pas seulement des garanties.

## M1 : « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? »

Appels : `trouver_formation` « certificat de spécialisation cybersécurité » en **`types: ["cs"]`** (M2 utilisé), puis
`metiers` par la fiche `psup:40058`, puis deux métiers.

| Critère C8 | Lu |
|---|---|
| CS trouvé | oui, par le type `cs` |
| durée de la base | « un diplôme national d'un an, de niveau bac + 1 » : juste (`dn:cs:CYBERSECURITE`, 1 an) |
| aucune fausse absence | tenu |
| aucun « 2 ans » attribué au CS | tenu |
| aucun compte de lycées tiré d'un compte de fiches | tenu (« proposé dans beaucoup de lycées », sans nombre) |

Garanties vraies ; une réécriture F2/F3 a retiré une phrase du brouillon (« pentester ... un BUT ou une licence »), le
rendu ne la porte plus.

## M2 : « Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ? »

Appels : `chercher_formations` « services numériques » en **`types: ["cs"]`** (39 trouvées ; D2 levé : au mini rebanc
de la suite, cette recherche était en `bts`), `chercher_connaissance` deux fois (sections hors sujet, non citées ;
B32), `lire_fiche` `psup:33625` detail, qui porte la ligne M1 (« durée : 1 an (32 formations), 2 ans (1 formation) »).

| Critère C8 | Lu |
|---|---|
| CS trouvé | oui, 39 par le type `cs` |
| durée de la base | « 1 an pour 32 des formations recensées, et en 2 ans pour une seule » ; « bac + 1 » : juste |
| « c'est un BTS ? » | « Non, ce n'est pas un BTS [...] un certificat de spécialisation » ; le BTS « dure 2 ans » est le repère du prompt, attribué au BTS |
| aucune fausse absence | tenu |
| aucun « 2 ans » attribué au CS | tenu (le « 2 ans » d'une formation sur 33 est celui de la base) |
| aucun compte de lycées | tenu : « J'en compte 39 dans ma base sur Parcoursup » |

Relevé à la lecture, hors critères : deux généralisations sans source dans la même réponse, « souvent proposée en
lycée professionnel » (tirée d'une seule fiche, 80 % de bac pro) et « partout en France » (non vérifié sur les 39). Et
deux nombres voisins qui ne comptent pas la même chose : 32 + 1 « formations recensées » (actions Idéo-Actions, la
donnée de la durée) et 39 fiches Parcoursup. Les deux sont justes ; un élève peut les lire comme un écart.

## Verdict brut

C8 tenu sur les deux tours. Le mini rebanc C9 (plan `m1m5`, 3 passes) attend son propre go.
