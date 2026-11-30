# Carte de couverture v1 : ce que Claire sait le 30/11, comparé au 16/11

Pour Matteo. Ordre 2026-11-30-1825, Claudette 1, 30/11/2026. C'est une remesure de la carte v0 (16/11,
`docs/couverture/carte_v0/RAPPORT.md`), pas une nouvelle étude. Tout a été mesuré sans rien payer, sans réseau et sans
toucher à la prod, sur deux bases :

- **avant** : `2e86c1b31161`, celle que servait la prod le 16/11 ;
- **après** : `9956b97769a3`, celle que sert la prod depuis le 30/11 à 13h37 (même empreinte que `/health`, relevée sur
  le fichier de `clairiere/ref/b733-construction-2026-11-29/`).

Le même instrument est joué sur les deux bases. Chaque chiffre renvoie à un script de `mesures/` ou de `banc_a_sec/`,
et à un fichier de sortie nommé par la base ; les comptes ponctuels cités hors des scripts de la v0 (fiches
d'écoles avec devenir des diplômés, liens de poursuite Onisep, sessions servies, licence professorat des écoles) sont
dans `mesures/sondes_*.json`. Les tableaux complets sont générés par `mesures/tableaux.py` dans
`mesures/tableaux.md` (aucun chiffre tapé à la main).

## En une page

**Pour un lycéen**

- Claire connaît maintenant **le catalogue Parcoursup 2026** (session de toutes les fiches Parcoursup : 2026), au lieu
  de celui de 2025. Elle a 25 329 des 25 793 formations du catalogue 2026. Il en manque 464 (des diplômes d'université,
  des prépas, des écoles d'architecture, des cursus master en ingénierie), refusées au classement et notées au backlog
  (B532).
- Le taux d'accès est connu pour 20 074 formations (14 220 le 16/11).
- Pour les écoles de commerce et les écoles à diplôme visé, Claire dit maintenant si le diplôme est **visé ou donne un
  grade**, ce qu'il vaut, combien il coûte et, pour 186 fiches, ce que deviennent les diplômés.

**Pour un étudiant**

- **Licences pro : le trou est fermé.** Il y en avait 4, il y en a 1 091, dont 1 018 avec insertion et salaire. Sur
  les 810 licences pro que recense l'Onisep, Claire en connaît 653 (81 %) ; elle n'en connaissait qu'une.
- **M2 : en partie.** 181 M2 neufs hors MonMaster. Une M2 dont le master existe déjà dans le même département n'a pas
  été recréée (règle du train 1). Aucune capacité ni condition d'entrée en M2 : aucune source nationale ne les publie.
- **L2 et L3 : toujours rien, par décision.** Tu as décidé le 16/11 (15573) de ne pas poser les années ouvertes : elles
  n'apprennent rien à un lycéen, et elles pourraient faire croire à une entrée possible.
- **Après une prépa** : Claire connaît maintenant les écoles et les intégrations des 9 filières scientifiques (3 le
  16/11 : MP, MPI, PSI), et 38 écoles de commerce qui recrutent après prépa, avec leurs places 2026.
- **« Après ce diplôme, vers quoi »** : Claire le sait pour 14 118 formations (1 194 le 16/11), parce que l'Onisep donne
  les poursuites de chaque diplôme national (un BTS mène à telles licences pro). C'est un renseignement national, par
  diplôme, pas par établissement.
- **Métiers** : Claire connaît les 1 124 métiers de l'Onisep (707 le 16/11), dont 885 avec le **salaire du débutant** et
  852 avec l'état du marché du travail, selon l'Onisep.
- **Banc de 30 questions d'étudiants, joué sans modèle** : la donnée est là pour **12** questions (8 le 16/11), en
  partie pour **12** (7), absente pour **6** (15). Dix questions ont progressé, aucune n'a reculé.

**Ce qui manque et quand ça arrive** (détail et sources : section 5)

1. **Le catalogue 2027** (toutes les formations de l'année où l'élève candidate) : ouverture le jeudi 17/12, date
   imposée. Au plan (V1b du 17 au 19/12, train 2 visé le 22/12).
2. **Le salaire après un BTS** : aucun pour les 14 625 BTS. Les jeux InserJeunes lus le 12/10 n'en portent pas ;
   aucune autre source n'a été cherchée. Pas au plan.
3. **L'alternance** : le rythme n'est connu pour aucune formation, et l'insertion pour 1 467 des 11 235 formations en
   apprentissage. Pas au plan.
4. **MonMaster 2026** : les 8 167 masters servis sont ceux de la session 2025. Au plan « s'il paraît » ; la date de
   parution n'est pas établie.
5. **Les écoles privées à titre RNCP** (Epitech par exemple) : 2 821 formations, aucune en base. Au plan sous V3b,
   mais seule la couche des diplômes visés ou à grade est partie (le 20/11).
6. **La réussite en licence par université** et **les admissions parallèles** (concours Passerelle, Tremplin, écoles
   d'ingénieurs sur titre) : rien. Pas au plan ; aucune source ouverte établie pour les admissions parallèles.
7. **L'avenir d'un métier** (« recrute-t-on encore en 2030 ») : un texte de l'Onisep, pas de projection chiffrée. La
   projection de la DARES attend une licence vérifiée (B448).

## 1. Les trois trous de la v0

| Trou du 16/11 | État au 30/11 | Mesure |
|---|---|---|
| **1. Le milieu des études** (L2, L3, licence pro, M2) | **en partie fermé** : licences pro fermé (1 091 fiches, 653 des 810 licences pro de l'Onisep) ; M2 en partie (181 neufs, plus les masters déjà en base) ; L2 et L3 ouverts **par décision** (15573), capacités et conditions sans source | `mesure_base_*.json`, `compare_onisep_*.json`, `mesure_publics_9956b97769a3.json` |
| **2. Les écoles hors Parcoursup** | **en partie fermé** : 154 fiches d'écoles hors Parcoursup ; écoles à diplôme visé connues 38 sur 76, à grade de licence 5 sur 75, à grade de master 4 sur 32 (contre 0 partout) ; écoles de commerce 97 % (84 %) ; entrées après prépa ou bac+2/3 en école de commerce : 114 fiches (0). **Ouvert** : les 2 821 formations à titre RNCP, les entrées en école d'ingénieurs après bac+2 (0) | `compare_onisep_*.json`, `mesure_publics_9956b97769a3.json` |
| **3. Les métiers** | **en partie fermé** : 1 124 métiers en base (707), salaire du débutant pour 885, marché du travail pour 852 ; « je veux devenir X » : 787 métiers sur 837 dont la formation requise est dans le supérieur (782). **Ouvert** : la projection d'avenir (DARES) ; les métiers restent attachés au diplôme national, pas à la formation (0 fiche avec un métier propre hors Dauphine, comme le 16/11) | `mesure_metiers_*.json`, `mesure_base_*.json` |

## 2. Ce que Claire sait, par famille

Tableau complet, avant et après, mêmes colonnes que la v0 : `mesures/tableaux.md`, section 1 (généré). Totaux :

| | 16/11 | 30/11 |
|---|---|---|
| Formations | 33 677 | 35 049 |
| Insertion chiffrée | 15 089 | 16 188 |
| Salaire | 8 549 | 9 565 |
| Sait vers quoi on poursuit | 1 194 | 14 118 |
| Métier (par le diplôme) | 23 956 | 24 690 |

À lire avec :
- La ligne « Licence pro » vaut 4 le 16/11 : ce sont des licences pro de Parcoursup que la v0 rangeait dans « Autres »
  (d'où « Autres » à 3 283 au lieu des 3 287 publiés). Le total, lui, est celui de la v0 à l'unité.
- Les familles de Parcoursup bougent un peu (BTS 14 900 → 14 625) : c'est le passage du catalogue 2025 au 2026, pas une
  perte.
- « Sait vers quoi on poursuit » : le saut vient des poursuites Onisep par diplôme national (632 liens, train 1). Une
  fiche compte si le diplôme dont elle relève a une poursuite nommée, comme dans la v0 pour les licences.

## 3. Ce qui existe et que Claire ne sait pas (référence Onisep)

`mesures/compare_onisep.py`, même fichier Onisep que la v0 (version du 20/10, sha `a0aa9c8070aa`, 28 499 formations).
Tableau complet : `mesures/tableaux.md`, section 2. Formations reconnues par l'État, toutes familles : **18 363 → 19 387
connues sur 25 682** (75 %). Ce qui manque encore entièrement : titres RNCP d'écoles privées (2 821), préparations aux
concours (592), mastères spécialisés et MSc (415), diplômes d'université (237), magistères (40). Les écoles
d'architecture ressortent à 0 sur 111 par cette méthode (rapprochement par établissement), alors que 4 fiches d'écoles
nationales sont en base (banc Q19).

Le 16/11 la méthode donnait 18 362 ; elle donne 18 363 rejouée sur la même base, l'écart d'une unité venant de
l'adaptation B2 (une licence pro rapprochée par sa mention). Contrôle de la méthode inchangé : BTS 94 %, BUT 96 %,
CPGE 97 %.

## 4. Banc à sec, 30 questions

`banc_a_sec/jouer.py`, mêmes questions que la v0 (`questions.json`, figées le 16/11, commit `dc15f261`). Tableau des
30 verdicts avec leur preuve : `mesures/tableaux.md`, section 3 ; preuves complètes : `banc_a_sec/resultats_*.json`.

| | oui | partiel | non |
|---|---|---|---|
| 16/11 (base `2e86c1b31161`, fichiers à plat de `dc15f261`) | 8 | 7 | 15 |
| 30/11 (base `9956b97769a3`, fichiers à plat de `ca577030`, le code servi) | **12** | **12** | **6** |

Ont progressé : Q03 (licences pro en alternance, non → partiel : une licence pro de logistique dans le Nord existe, sans
apprentissage renseigné sur sa fiche), Q04 (BTS SIO vers L3, non → partiel : poursuites nommées, pas d'entrée en L3), Q08
(M2, non → partiel), Q11 (PC, non → oui), Q12 (ECG et BCE, non → oui), Q15 (admission parallèle en école de
commerce, non → partiel), Q18 (bachelor ESSEC, partiel → oui), Q26 (ostéopathe, non → partiel : le métier, pas les
écoles), Q29 (développeur en 2030, non → partiel : texte Onisep, pas de projection), Q30 (salaire d'un infirmier
débutant, non → oui). Restent à « non » : Q01 (L2), Q05 (réussite), Q16 (écoles d'ingénieurs sur titre), Q17
(Epitech), Q20 (mastère spécialisé), Q22 (rythme d'alternance).

« Oui » veut dire que la donnée est dans la base ou les fichiers de Claire ; cela ne garantit pas que Claire la trouve
en conversation (test d'accès, à part).

## 5. Ce qui manque encore, par poids pour un élève

Poids = nombre de formations concernées, d'après la source citée. « Plan » = `docs/catalogue/PLAN-execution-18-01.md`
(écrit le 16/11 ; trois trains y sont passés plus tôt que prévu, ses dates sont celles du plan, pas des engagements
relus). Les lignes « au backlog » renvoient à `docs/couverture/BACKLOG.md` ; les propositions de lignes neuves sont dans
`BACKLOG-lignes.md` (aucune ligne du backlog n'est touchée ici).

| # | Ce qui manque | Formations concernées (source) | Au plan, et quand | Backlog | Date imposée |
|---|---|---|---|---|---|
| 1 | Catalogue Parcoursup 2027 | 25 793 au catalogue 2026, ordre de grandeur (`mesure_catalogue_9956b97769a3.json`) | oui : V1b 17-19/12, train 2 visé le 22/12 | B420 | **oui : ouverture le 17/12** |
| 2 | Salaire après un BTS | 14 625 BTS, 0 avec salaire (`mesure_base_9956b97769a3.json`) ; aucun salaire dans les jeux InserJeunes lus le 12/10 (B59) | non | aucune ligne : proposée (L1) | non |
| 3 | Insertion en alternance | 11 235 formations en apprentissage, 1 467 avec insertion (`mesure_publics_9956b97769a3.json`) | non | B192 (BTS), B226 | non |
| 4 | Rythme de l'alternance | 11 235 formations en apprentissage, aucun champ de rythme (banc Q22) ; source non identifiée | non | aucune ligne : proposée (L2) | non |
| 5 | MonMaster session 2026 | 8 167 masters servis en session 2025 (`derniere_session`, relevé le 30/11) | « s'il paraît » avec V1b | aucune ligne : proposée (L3) | **date de parution non établie** (le plan note « l'an dernier : 04/12 », non vérifié) |
| 6 | Capacités et conditions d'entrée en L2, L3, M2 | SISE 2024-25 : 2 059 L2, 1 909 L3, 3 527 M2 (**du 16/11, non remesuré** : `carte_v0/mesures/mesure_sise.json`, réseau) | non : aucune source nationale ; L2 et L3 écartés par décision (15573) | B422, B424 | non |
| 7 | Réussite en licence par université | 3 172 licences en base (`mesure_base_9956b97769a3.json`) ; source supposée (indicateurs de réussite du ministère), **non vérifiée** | non | aucune ligne : proposée (L4) | non |
| 8 | Écoles privées à titre RNCP | 2 821 formations Onisep, 0 connue (`compare_onisep_9956b97769a3.json`) | sous V3b (fin visée 08/01, train 3 le 13/01) ; couche 1 seule livrée le 20/11 ; périmètre des titres RNCP **à confirmer** (décision 15527) | B428 | non |
| 9 | Admissions parallèles (Passerelle, Tremplin, AST ; écoles d'ingénieurs sur titre) | Onisep : 536 diplômes d'ingénieur, 161 écoles de commerce visées bac+4/5 (`mesure_publics_9956b97769a3.json`) ; 0 entrée post-bac+2 en école d'ingénieurs | non (v0 : « des semaines ») | B429, B508 | non |
| 10 | Préparations aux concours de la fonction publique | 592 (Onisep) | non | aucune ligne | non |
| 11 | Vœux du catalogue 2026 refusés au classement | 464, dont 79 DU, 70 prépas, 52 CMI, 45 architecture (`mesure_catalogue_9956b97769a3.json`) | revient au 17/12 avec le 2027 | B532, B431 | **oui : 17/12** |
| 12 | Mastères spécialisés et MSc (labels CGE) | 415 (Onisep) ; Claire ne sait pas dire ce qu'est un MS (banc Q20) | non ; décision 4 de la v0 (labels CGE) ouverte | aucune ligne : proposée (L5, la définition seule) | non |
| 13 | Diplômes d'université | 237 (Onisep) | non | B267 (en partie) | non |
| 14 | Écoles visées ou à grade non rapprochées | 136 sur 183 (Onisep : 38/76, 5/75, 4/32 connues) ; le rapprochement par établissement peut sous-compter (limite de la méthode, section 6) | V3b | B428 | non |
| 15 | Écoles d'architecture | 111 (Onisep) ; 4 fiches en base, 45 vœux du catalogue 2026 refusés | « vient avec B420 » | B431 | 17/12 |
| 16 | Avenir d'un métier (projection) | 1 124 métiers ; 852 avec un texte de marché du travail Onisep (`mesure_metiers_9956b97769a3.json`) | non ; licence DARES non établie | B448 | non |
| 17 | Métiers sans aucune formation en base | 50 métiers (55 le 16/11), dont 15 par concours de la fonction publique (`metiers_sans_formation_9956b97769a3.json`) | non | B432 (en partie) | non |
| 18 | DSCG et DEC (expert-comptable), écoles d'ostéopathie | 0 fiche chacun (banc Q26, Q27) | non | B130 (DSCG) ; ostéopathie : aucune ligne | non |

Fermé depuis le 16/11 (pour mémoire) : licences pro (B423), poursuites nommées (B425, au niveau national), licence
professorat des écoles (B426 : 31 → 149 fiches de licence), intégrations après prépa des autres filières (B430),
métiers absents et salaires de début (B432, B433 pour sa part salaire).

## 6. Ce qui rend ces chiffres fiables, et leurs limites

- **Témoin de l'instrument, joué** : rejoué sur la base du 16/11, `mesure_base.py` v1 redonne les totaux publiés par la
  v0 à l'unité (33 677, 15 089, 8 549, 1 194, 23 956) ; `mesure_metiers.py`, 782 ; le banc v1, les 30 verdicts de la
  v0, 0 écart (8, 7, 15). Les adaptations ne changent donc les chiffres que par ce que la base a gagné.
- **Entrées identiques à la v0**, empreintes relues : Onisep `a0aa9c8070aa`, carto 2026 `72592af36ee4`, fiches métiers
  `cf5da2471987`, RNCP `2ded34fa8962`, `07d084c98ada`, `116dd7cc1882`, ROME `875b30daee85` (les exports RNCP et ROME,
  effacés avec un ancien scratchpad, ont été réextraits de `clairiere/ref/metiers/bruts-2026-10-05/` : mêmes empreintes).
- **Non remesuré** : `mesure_sise.py` (appel réseau ; le volume SISE ne dépend pas de la base) ; ses chiffres sont du
  16/11. La référence Onisep est celle du 20/10 (B435 : à retélécharger avant une vague qui s'appuie dessus).
- **Limites de la méthode Onisep** (v0, inchangées) : elle surestime au niveau de l'établissement et sous-estime licences
  et masters à cause des noms ; nouvelle limite v1 : les 225 fiches d'écoles de Parcoursup qui portent leur visa depuis
  V3b ne comptent pas pour les familles « école spécialisée » (les rapprocher par établissement de toute fiche « autre »
  serait trop lâche).

### Adaptations des scripts, chacune dite

Copiés de `carte_v0/` le 30/11 ; chaque adaptation est décrite en tête du script qui la porte.

| Script | Adaptation | Pourquoi |
|---|---|---|
| `mesure_base.py` | A1 familles des fiches `univ` par l'identifiant source (licence pro et M2 SISE, écoles V3b, Dauphine) ; licences pro de Parcoursup rangées en licence pro | l'espace `univ` ne portait que Dauphine le 16/11 |
| | A2 `ecole_devenir_12m` compte comme insertion | valeur neuve de V3b |
| | A3 lien `poursuite_onisep` compte comme poursuite nommée | lien neuf du train 1 |
| `compare_onisep.py` | B1 équivalences vers les familles neuves ; B2 licences pro rapprochées aussi par (département, mention) | familles neuves ; UAI d'université contre UAI de composante |
| `mesure_publics.py` | C1 lit le JSON de sa base ; C2 SCEI 2026 (le 2025 n'existe plus) ; C3 entrées après prépa comptées (la v0 écrivait 0 en dur) | forme du code servi |
| `banc_a_sec/jouer.py` | D1 **verdicts calculés** : 16 verdicts sur 30 étaient écrits en dur en v0, et n'auraient vu aucun train passer ; D2 fichiers à plat lus à une référence git ; D3 SCEI 2026 ; D4 catalogue en argument ; D5 sortie par base | rejouer sur deux bases avec le même instrument |
| tous | sortie nommée par l'empreinte de la base | deux bases, aucune sortie écrasée |

### Rejouer

Depuis `docs/couverture/carte_v1/mesures/`, avec `B` = la base, `R` = `~/projets/clairiere/ref/carte-v0-2026-11-16/bruts`,
`S` = les exports RNCP et ROME extraits de `ref/metiers/bruts-2026-10-05/` :

```
python3 -I mesure_base.py $B
python3 -I compare_onisep.py $R/ideo_es_2026-10-20.csv $B
python3 -I mesure_publics.py $R/ideo_es_2026-10-20.csv $B          # après mesure_base
python3 -I mesure_metiers.py --onisep-metiers $R/Onisep_Ideo_Fiches_Metiers_15092026.xml --onisep-es $R/ideo_es_2026-10-20.csv \
  --rncp-standard $S/export_fiches_CSV_Standard_2026_10_04.csv --rncp-rome $S/export_fiches_CSV_Rome_2026_10_04.csv \
  --rncp-certif $S/export_fiches_CSV_Certificateurs_2026_10_04.csv --rome-codes $S/unix_referentiel_code_rome_v461_utf8.csv --base $B
python3 -I metiers_sans_formation.py $R/Onisep_Ideo_Fiches_Metiers_15092026.xml $R/ideo_es_2026-10-20.csv $B
python3 -I mesure_catalogue.py $R/carto_2026.csv $B
python3 -I ../banc_a_sec/jouer.py $B $R/carto_2026.csv <ref git : dc15f261 pour le 16/11, ca577030 pour le 30/11>
python3 -I sondes.py $B        # comptes ponctuels cités (186, 225, 632, 149, sessions)
python3 -I tableaux.py
```

Durée mesurée pour `mesure_base.py` : 10 s et 0,45 Go par base (30/11, sous le verrou `/tmp/clairiere-lourd.lock`) ;
les autres scripts n'ont pas été chronométrés.
