# BTS à deux séries : ce que distinguent les deux codes

Ordre 2026-12-10-2010 (Jarvis), décision de Matteo 16570 : les 62 fiches sont en ligne avec « Première / Deuxième des
deux séries de chiffres publiées pour ce BTS » (prod du 10/12, #394) ; lire les codes, puis nommer chaque série si on
apprend ce qui les distingue. **Aucun code dans ce lot** : les textes de la section 4 sont à valider.

Base lue : la base servie 06178b961537 (`ref/train-verite-2026-12-01/base/`), code de `main` 8d128b2c.

## 1. Sources lues (10/12/2026)

- **BCN** (`infocentre.pleiade.education.fr`) : **injoignable depuis ce PC**, « No route to host » sur le port 443. Ce
  n'est pas un refus 403 : la page n'a pas répondu du tout. Les tables N_MEF_STAT_11 et N_FORMATION_DIPLOME n'ont donc
  pas été lues.
- **Liste des diplômes professionnels de l'Éducation nationale** (data.education.gouv.fr, jeu
  `fr-en-liste-diplomes-professionnels`, modifié le 09/10/2026) : pour chaque diplôme en vigueur, la date de première
  session et un commentaire « Remplace le n°320-xxxxx ». Il y a 109 BTS dans la liste. Extrait recopié par script :
  `remplacements.json`.
- **Effectifs de lycée par MEF** (data.education.gouv.fr, jeu `fr-en-lycee_pro-effectifs-niveau-sexe-mef`, modifié le
  10/06/2026) : libellé officiel de chaque MEFSTAT11 et de ses 6 premiers chiffres. Extrait : `mef_libelles.json`.
- **Fichiers InserJeunes eux-mêmes** (lycée et CFA) : colonnes `duree_formation`, `diplome_renove_ou_nouveau`, `annee`.

### Ce que vaut chaque position qui diffère

| Position | Lue où | Valeurs rencontrées |
|---|---|---|
| MEFSTAT11, chiffres 1 à 6 | libellés `mef_bcp_6` | 321110 « BTS en 1 an » ; 322110 « BTS en 2 ans : 1re année » ; 322210 « BTS en 2 ans : 2e année » |
| MEFSTAT11, chiffres 7 à 11 | libellés `mef_bcp_11`, comparés aux codes diplôme | les 5 derniers chiffres du code du diplôme (320-xxxxx). Vérifié sur 5 diplômes : 31408, 33107, 34502, 33001 et 33002 |
| Code apprentissage (8 chiffres) | liste des diplômes | c'est le code du diplôme lui-même |

`duree_formation` confirme la durée : 1 pour les codes 3211..., 2 pour les autres. En revanche,
`diplome_renove_ou_nouveau` vaut « oui » **des deux côtés** pour l'ancien et le nouveau programme : il ne les distingue
pas.

## 2. Classement des 62 fiches

Il est produit par `classer.py` à partir de `groupes.json` (lui-même sorti de `groupes.py`). Le résultat est dans
`classes.json`.

| Classe | Fiches | Ce qui distingue les deux séries | Exemples |
|---|---|---|---|
| Ancien et nouveau programme | 56 | Le nouveau diplôme « remplace » l'ancien, première session 2024 : SP3S (33001 vers 33002, 30 fiches), maintenance des systèmes option A (25010 vers 25014, 25 fiches) et option B (25011 vers 25015, 1 fiche) | `psup:10975`, `psup_app:12192` |
| BTS en un an et BTS en deux ans | 4 | Même diplôme ; une série pour le cursus en 1 an (321110), une pour la 2e année du cursus en 2 ans (322210) : comptabilité et gestion (3 fiches), collaborateur juriste notarial (1 fiche) | `psup:4317`, `psup:20909` |
| 1re et 2e année | 1 | Même diplôme, même cursus en 2 ans ; une série pour la 1re année (322110), une pour la 2e (322210) : opticien lunetier | `psup:10270` |
| Non établi | 1 | Communication en CFA : le nouveau code 32032003 a sa première session en **2025** selon la liste, mais il a déjà 3 lignes dans le cumul 2023-2024 d'InserJeunes. Les deux sources ne s'accordent pas | `psup_app:34050` |

Ordre d'affichage actuel (rang de la source), sur les 56 fiches « programme » : l'ancien programme vient en premier sur
31 fiches, le nouveau sur 26. « Première série » ne désigne donc pas toujours la même chose d'une fiche à l'autre.

### Promotions couvertes par chaque série

- **Nouveaux codes : établi.** 33002, 25014 et 25015 n'apparaissent que dans le cumul 2023-2024 ; aucun cumul antérieur
  ne les contient. C'est cohérent avec une première session en 2024.
- **Anciens codes : déduit, non établi.** On les trouve dans tous les cumuls depuis 2018-2019. Dans le cumul 2023-2024,
  ils portent donc surtout la promotion 2023. La source ne publie pas d'année seule, donc la part de 2024 (par exemple
  des redoublants restés sur l'ancien programme) ne se mesure pas.
- **Anciens programmes absents de la liste.** 32033001, 32025010, 32025011 et 32032002 ne figurent pas dans la liste des
  diplômes en vigueur, interrogée par code le 10/12. Leur date de dernière session n'y est pas publiée.

## 3. Faut-il n'afficher qu'une des deux séries ?

| Classe | Proposition | Mesure ou raison |
|---|---|---|
| Ancien et nouveau programme (56) | **Garder les deux, nommées, le programme actuel en premier.** | L'ancien programme ne se prépare plus (absent de la liste), mais sa série est la seule à couvrir la promotion 2023. La source ne publie pas d'effectifs : aucun poids ne permet de les fusionner, ni de dire laquelle représente le mieux la formation. |
| Un an et deux ans (4) | **À trancher.** Ne garder que la série en deux ans si la fiche Parcoursup est le cursus en deux ans. | **Non établi** : rien dans l'intitulé des 4 fiches ne dit la durée (« BTS - Services - Comptabilité et gestion »), et je n'ai pas lu Parcoursup pour savoir si un BTS en un an s'y demande. |
| 1re et 2e année (1) | **À trancher.** Ne garder que la 2e année, celle qui mesure la sortie du BTS. | Libellé officiel de la 1re série : « 1BTS2 », 1re année d'un BTS en deux ans. La série de 1re année n'a pas de taux d'emploi (84 % de poursuite). **Non établi** : si un passage en 2e année compte comme une « poursuite d'études », cette série ne mesure presque rien de l'insertion. La documentation InserJeunes n'a pas été lue. |
| Non établi (1) | Garder « Première / Deuxième série » tel qu'en ligne. | Les deux sources se contredisent (section 2). |

## 4. Textes de périmètre proposés (à valider, rien n'est codé)

Ils gardent la forme du périmètre en ligne (« ..., promotions 2023 et 2024 réunies, diplômés ou non. ») et ne changent
que sa tête.

**Ancien et nouveau programme, variante A (sans promotion, sûre) :**
- « Chiffres du programme actuel de ce BTS, en place depuis la session 2024, promotions 2023 et 2024 réunies, diplômés
  ou non. »
- « Chiffres de l'ancien programme de ce BTS, remplacé à la session 2024, promotions 2023 et 2024 réunies, diplômés ou
  non. »

**Variante B (avec promotion : établie pour le nouveau, déduite pour l'ancien, section 2) :**
- « Chiffres du programme actuel de ce BTS, première promotion : 2024, diplômés ou non. »
- « Chiffres de l'ancien programme de ce BTS, remplacé en 2024 : surtout la promotion 2023, diplômés ou non. »

**BTS en un an et en deux ans** (si les deux restent affichés) :
- « Chiffres du BTS préparé en deux ans, promotions 2023 et 2024 réunies, diplômés ou non. »
- « Chiffres du BTS préparé en un an, promotions 2023 et 2024 réunies, diplômés ou non. »

**1re et 2e année** (si les deux restent affichés) :
- « Chiffres des élèves sortis en fin de deuxième année, promotions 2023 et 2024 réunies, diplômés ou non. »
- « Chiffres des élèves sortis après la première année, promotions 2023 et 2024 réunies. »

**Non établi** : inchangé.

Le code suivrait la même fabrique : la classe se lit dans le code de formation (`perimetre_json`), donc sans toucher
à la base.

## 5. Reproduire

```bash
.venv/bin/python docs/verite/m1-phrases/series/groupes.py    # base servie -> groupes.json (62)
.venv/bin/python docs/verite/m1-phrases/series/classer.py    # -> classes.json {programme 56, un_an_deux_ans 4, ...}
```

`classer.py` échoue (assertion) si le compte n'est pas 62. Les deux extraits de source (`remplacements.json`,
`mef_libelles.json`) portent la date de lecture et la date de modification du jeu.

## 6. Code (ordre 2026-12-10-2040, B860)

Matteo a refusé les textes longs de la section 4 (16580) et validé des textes courts (16581, 16582), seuls sur la ligne
de périmètre. Jarvis a confirmé l'ordre d'affichage (option a, 10/12).

| Classe | Fiches | Périmètre affiché, dans cet ordre |
|---|---|---|
| Ancien et nouveau programme | 56 | « Nouveau programme de ce BTS, depuis 2024. » puis « Ancien programme de ce BTS, jusqu'en 2023. » |
| BTS en un an et en deux ans | 4 | « BTS préparé en deux ans. » puis « BTS préparé en un an. » |
| 1re et 2e année, non établi | 2 | inchangé : « Première / Deuxième des deux séries de chiffres publiées pour ce BTS, ... » |

- **Table** : `src/v2/bts_series_noms.json`, écrite par `table_noms.py` à partir des fichiers de cette mesure (id de
  fiche, puis code de formation, puis nom). Une fiche absente de la table, ou dont une série n'y figure pas, garde la
  numérotation.
- **Ordre** : la source plaçait l'ancien programme en tête sur 30 fiches, et le BTS en un an sur 2 (`psup:4317`,
  `psup:20909`). Sur ces **32 fiches**, la série de tête change, et avec elle les chiffres d'`insertion.chiffres` de la
  route. Exemple, `psup_app:13774`, maintenance des systèmes option A en CFA :
  - prod de #394 : en tête « Taux d'emploi non publié ; 39 % poursuivent leurs études. », périmètre « Première des deux
    séries de chiffres publiées pour ce BTS, des apprentis de ce CFA, ... », chiffres : poursuite 39 % ;
  - après : en tête « 91 % de ceux qui arrêtent leurs études sont en emploi ; 34 % poursuivent. », périmètre « Nouveau
    programme de ce BTS, depuis 2024. », chiffres : emploi 91 %, poursuite 34 % ; puis l'ancien programme en
    `autres_phrases`.
- **Claire** : `lire_fiche` rend les mêmes lignes dans le même ordre que le site. Avant le correctif de l'ordre dans
  `outils.py`, la garde B859 relevait 32 écarts.
- **Témoins** : sur les 9 fiches du relevé de prod (`ref/m1-bts-prod-2026-12-10/apres.json`), 8 sont rendues à l'octet
  près et seule `psup_app:13774` change.
- **Garde** : les tests B860 de `tests/test_insertion_m1_bts.py` couvrent la table rejouée par le script, les noms et
  l'ordre, les fiches hors table et le levier `bts_series_numerotees`. Ce levier fait rougir le test des noms (vu le
  10/12).
- **Empreinte** : `src_v2_sha` eaa9c4fb6c80. Consigne, base et corpus inchangés.
