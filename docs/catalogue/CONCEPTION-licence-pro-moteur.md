# Licence pro à part entière : partie moteur (17/11/2026)

Matteo 15610 (relayé par Jarvis) : « une licence pro est une licence à part, c'est important ». Jarvis, 17/11 (décision
par délégation, annoncée à Matteo, renversable) : une recherche « licence » ne montre JAMAIS les licences pro ; elles
sortent quand on les demande (type licence pro, « licence pro », « LP ») ou par les poursuites après un BTS, un BUT ou
une L2. Se pose sur la branche d'intégration du train 1 (le moteur y change déjà ; `src_v2_sha` relevé sur le code
assemblé). Partie données faite : 406adb87 (année de graphe « LP », T-LP-A-PART).

## 1. Ce qui a été mesuré (base du 17/11, catalogue 2026 + V2, outils du moteur hors ligne)

| Outil, formulation | Rendu | Verdict |
|---|---|---|
| `lire_fiche` d'une licence pro (univ:s0021e93f4e6) | « Licence professionnelle Tourisme et loisirs sportifs », inscrits « dans cette licence professionnelle », insertion InserSup | bon |
| `trouver_formation` « licence pro tourisme et loisirs sportifs », « LP métiers du notariat Brive » | la licence pro en tête (score 0,8 et 0,75) | bon |
| `chercher_formations` types licence, Brive-la-Gaillarde | 3 licences, PUIS 2 licences pro sous « Formations lues sur le site d'une université (source : le site de l'université) » | **faux deux fois** : mêlées aux licences (année de graphe « L3 ») ; source fausse (elles viennent de SISE) |
| `lire_fiche` détail du BTS SIO psup:10118 | « Poursuites citées par l'Onisep » : « licence pro mention métiers de l'informatique : administration et sécurité des systèmes et des réseaux (11 fiches en base) »... | bon : nommées comme des diplômes distincts ; reste à les rendre listables (section 2) |

Le site ne place une fiche sur la frise que par son type (`placer`, `src/lib/panneau/durees.ts`) : `autre` sans barre,
aucune « 3e année » affichée. Rien à changer côté site.

## 2. Changements

1. **Type calculé `licence_pro`** (`src/base_c/outils.py`, `TYPES_CALCULES`, comme `cs` et `dcg`) :
   `f.type_libelle = 'Licence professionnelle'`. Couvre les 1 088 licences pro nées de SISE et les 3 de Parcoursup
   (type `autre`). Filtrable seulement quand le lot V2 est actif (`activer_lot_v2`) : les versions antérieures gardent
   leur énumération et leur catalogue d'outils à l'octet.
2. **Recherche** (`_avec_fiches_site`) : les fiches de site d'année « LP » ne sont jointes que si `licence_pro` est
   demandé (ou un intitulé qui contient « licence pro » / « licence professionnelle ») ; jamais à une recherche
   `licence`. Mêmes filtres que les autres fiches de site (commune, département, région, rayon, domaine, apprentissage).
3. **Libellé de source par nature** (attribut `nature` du nœud) : `site_universite` garde « lues sur le site d'une
   université ... (selon l'université) » ; `sise` dit « formations recensées par le ministère (SISE, inscrits 2024-25) ;
   ni Parcoursup ni MonMaster ne les portent ; capacité et conditions d'entrée non publiées dans les jeux nationaux »,
   sans « selon l'université ». Même règle dans `src/api/forme.py` et `src/api/fiches.py` (`RAISON_UNIV`), prévue par la
   conception V2 (section 7) et oubliée à la V2 (constaté le 17/11).
4. **Alternance non renseignée** : une fiche née de SISE porte `apprentissage = 0` parce que SISE ne dit rien de
   l'alternance, pas parce qu'elle n'est pas en alternance. Un filtre « en apprentissage » ne doit ni la lister comme
   telle ni la dire hors alternance : elle est rendue à part, « alternance non renseignée par la source ». Q03 du banc
   « avant » (licences pro en alternance) était FAIBLE : c'est la question que ce point touche. À mesurer au test
   d'accès ; la réponse durable est une source de l'alternance des licences pro (InserSup par régime, à étudier).
5. **Leviers** : `lp_avec_licences` (les licences pro rejointes à une recherche « licence ») et `source_site_pour_sise`
   (le libellé du site rendu pour une fiche SISE) ; chacun fait rougir son test.

## 3. Test d'accès gratuit, avant tout banc (règle des lots de couverture)

| Formulation d'élève | Outil attendu | Attendu |
|---|---|---|
| « licence pro tourisme à Brive » | chercher_formations types licence_pro, commune | la licence pro de Brive |
| « LP métiers du notariat » | trouver_formation | la licence pro, en tête |
| « c'est quoi une licence pro ? » | connaissance ou fiche | aucune durée ni condition d'accès hors d'une source lue : diplôme national de 180 crédits, parcours de 60 à 180 crédits (arrêté du 6/12/2019, art. 2), accès selon le parcours (art. 5) ; jamais « un an après un bac+2 » en général |
| « licence pro en alternance à Lyon » | chercher_formations licence_pro, apprentissage | licences pro en apprentissage, ou dit qu'aucune n'est connue comme telle |
| « licence à Brive » | chercher_formations types licence | les licences, AUCUNE licence pro |
| « que faire après un BTS SIO ? » | lire_fiche détail du BTS, puis chercher_formations licence_pro et intitulé | les licences pro citées par l'Onisep, puis leurs fiches |
| « après un BUT GEA », « après une L2 de droit » | même chemin | idem |

Une case rouge bloque le code. Puis banc éclaireur sur la base du train 1, sur go.

## 4. Ce que dit le texte (arrêté du 6 décembre 2019 portant réforme de la licence professionnelle, JORFTEXT000039481561, lu le 17/11)

Articles 2, 5 et 7 lus mot pour mot (Légifrance, article par article ; le texte entier n'a été lu qu'en résumé, l'outil
de lecture limitant les citations) :
- art. 2 : la licence professionnelle sanctionne 180 crédits européens, « à l'issue de parcours ... qui correspondent à
  l'acquisition d'un nombre de crédits compris entre 60 et 180 » ; dans un IUT, elle « prend le nom d'usage de
  "bachelor universitaire de technologie" ». **Une licence pro n'est donc pas toujours une formation d'un an, et le BUT
  est juridiquement une licence professionnelle.**
- art. 5 : accès avec le baccalauréat (ou un titre de niveau 4) pour les parcours organisés en 180 crédits ; pour les
  autres, avec 30 à 120 crédits validés en premier cycle (ou une validation des articles L. 613-3 à L. 613-5) ; accueil
  prévu des titulaires d'un BTS, d'un BTSA ou d'un diplôme de niveau 5.
- art. 7 : alternance possible, y compris sur 180 crédits ; un parcours de 180 crédits délivre le DEUST à 120 crédits,
  ou le DUT en IUT.

Conséquences : (a) ni la base ni le moteur n'affirment une durée ou un accès de licence pro sans cette source ; (b) le
type calculé `licence_pro` sépare dans la recherche les fiches que Parcoursup et SISE appellent « Licence
professionnelle » des BUT, comme le font ces sources ; le moteur ne dit jamais qu'un BUT n'est pas une licence
professionnelle ; (c) SISE classe 60 lignes en « Licence professionnelle en 2 ou 3 ans » (niveau « Sans précision »
pour toutes les licences pro) : cette mention de la source se garde sur la fiche, elle ne se déduit pas ailleurs.
