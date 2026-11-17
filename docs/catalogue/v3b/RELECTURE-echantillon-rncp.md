# Relecture de l'échantillon Onisep vers RNCP (17/11/2026)

Échantillon : `mesures/m2_echantillon.json`, tiré par `mesures/m2_rncp.py` avec la graine 20261117 (une graine par
famille : `f"{GRAINE}-{famille}"`), 40 actions par famille ou toute la famille si elle est plus petite : 182 actions.
Relu à la main par Claudette 2 : intitulé Onisep contre intitulé RNCP, école contre certificateurs. Un contrôle
automatique de proximité des mots (seuil 0,34) a d'abord isolé 15 paires ; elles ont été relues une à une.

| Famille | Tirées | Même certification | Intitulé différent mais même certification | Lien faux |
|---|---|---|---|---|
| Titre RNCP (école spécialisée) | 40 | 39 | 1 | 0 |
| Diplôme visé (école spécialisée) | 40 | 40 | 0 | 0 |
| Grade de licence (école spécialisée) | 11 | 11 | 0 | 0 |
| Grade de master (école spécialisée) | 11 | 9 | 2 | 0 |
| École de commerce visé bac+4/5 | 40 | 37 | 3 | 0 |
| École d'ingénieurs | 40 | 40 | 0 | 0 |
| **Total** | **182** | **176** | **6** | **0** |

Les 6 intitulés différents sont des noms commerciaux de l'école devant un intitulé officiel :
- « manager en data marketing » (INSEEC) pour RNCP39592 « Manager de la communication et du marketing digital » ;
- « Master of Science and Technology » (Polytechnique, deux lieux) pour RNCP42015 « Diplôme de l'École polytechnique,
  science et technologie » ;
- trois « bachelor en sciences du management » (Excelia, NEOMA deux fois) pour leur intitulé RNCP (« Management global
  et coopérations interculturelles », « Diplôme d'études supérieures en développement international et
  entrepreneuriat »).

Les 12 paires « programme grande école de X » contre « Programme grande école » isolées par le contrôle automatique
sont conformes : le nom de l'école est simplement retiré de l'intitulé RNCP.

Ce que la relecture a vu en plus, sans le compter :
- des fiches RNCP **inactives** encore portées par l'Onisep (RNCP38131, échue le 18/10/2026, à My Digital School
  Nancy et Paris ; RNCP35989 à Ifocop ; RNCP38262 à e-artsup ; RNCP41209 côté ingénieurs, échue le 31/08/2026) ;
- dans la famille « titre RNCP », l'école qui enseigne est souvent **partenaire** d'un certificateur tiers
  (My Digital School sous IPAC et EDUSERVICES ; INSEEC sous MBA Institute ; Pigier sous La Compagnie de formation),
  ce que `m2_rncp.json` chiffre sur toute la famille (1 624 actions sur 2 821) ;
- les familles « grade de licence » et « grade de master » de l'Onisep sont surtout **publiques** (Dauphine,
  Polytechnique, Centrale, INA, CY) : 69 actions publiques sur 75 et 29 sur 32 (`m1_onisep_familles.json`).

Limite : la relecture établit que le code RNCP porté par l'Onisep désigne la bonne certification. Elle n'établit pas
que l'action est encore ouverte à la rentrée 2027, ni que l'école y est habilitée (voir les partenaires).
