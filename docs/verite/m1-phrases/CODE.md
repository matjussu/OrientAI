# M1, code du moteur (ordre 2026-12-03-1124)

Les phrases validées par Matteo le 03/12 (16456 ; `CONCEPTION.md`, `RESUME-MATTEO.md` du même dossier), fabriquées une
fois par le code et rendues à l'identique à Claire et au site. Aucun appel payant. Le site n'est pas modifié dans ce lot.

## 1. Ce que le code fait

| Où | Ce qui change |
|---|---|
| `src/v2/insertion_m1.py` (neuf) | La table fermée des cas (courant, personne ne poursuit, tous poursuivent, sous le seuil), la précision en effectifs, le périmètre (master, plusieurs sites, deux promotions), les accords, la règle d'article ; la phrase et la note de l'apprentissage. Seul endroit où ces textes s'écrivent. |
| `src/v2/mentions_master.json`, `src/v2/mentions_licence.json` (neufs) | Libellé Onisep de 316 mentions de master et 41 de licence (sections 3 et 3 bis). |
| `src/v2/outils.py`, `lire_fiche`, bloc national | Le chiffre national de la mention s'écrit par la même fabrique, en-tête « Chiffre national de la mention, pas celui de cette formation » gardé, périmètre « France entière » (section 3 bis). Ses nombres écrits sont déclarés au vérificateur avec la portée nationale. |
| `src/v2/outils.py`, `lire_fiche` | Une ligne InserSup d'établissement s'écrit par ces phrases (taux à 6 et 18 mois et salaire gardés en complément, après « En plus : »). Les nombres écrits sont déclarés au vérificateur. La ligne « en recherche de contrat » d'une formation en apprentissage porte la phrase et la note à la place de la définition de la base. |
| `src/v2/pipeline.py`, secours | Le secours écrit la ligne de `lire_fiche` telle quelle (`texte_m1` pour l'établissement, `ligne_m1` pour le national), sans la recomposer. |
| `src/v2/sorties_v3b.py`, contrôle `emploi` | « 75 % des diplômés sont en emploi ; aucun ne poursuit ses études » n'est pas un taux isolé. |
| `src/v2/prepas.py` (C10) | « N voies d'école » au lieu de « N écoles ou voies d'école » ; l'explication (« une même école peut en avoir plusieurs : options, campus ») une fois, en tête de la ligne des regroupements. |
| `src/api/fiches.py`, `GET /v2/fiches` | Deux champs neufs : `insertion.phrases` {cas, phrase, precision, perimetre} et `apprentissage_phrases` {phrase, note}. Aucun champ retiré ni changé. |

Leviers (règle 9) : `insertion_m1_avant`, `apprentissage_m1_absent`, `national_m1_avant` (`ORIENTIA_SABOTAGE_V2`) ; `fiches_phrase_recomposee`
(`ORIENTIA_SABOTAGE_PROD`). Garde et témoins : `tests/test_insertion_m1.py`.

## 2. Écarts entre la conception, `main` et le code (relus avant de coder, arbitrés par Jarvis le 03/12)

Retenus tels que je les proposais : règle d'article (« de l'université X », « de l'ensemble de Sorbonne Université »,
« du Mans Université ») ; « p sur N » aux extrêmes (« 40 sur 41 » plutôt que « 10 sur 10 ») ; accords (« 1 sur 32
poursuit », « seul 1 diplômé a arrêté ses études », « dont aucun n'a d'emploi ») ; dans `suites`, forme en liste et
explication une fois ; phrase et note de l'apprentissage écrites par le code, base inchangée ; « aucune donnée » reste
côté site ; valeurs écrites déclarées au vérificateur. Les deux autres :

- **Écoles privées : hors du lot** (Jarvis, point 6, puis 03/12 : B853). Le bloc national, d'abord hors du lot, y est
  entré le 03/12 sur la mesure de la section 3 bis (Jarvis : « dans #390, pas en PR suivante »).
- **Consigne v12 l. 7 et l. 8 : non touchée** (Jarvis, point 9). Elle ne parle pas des trois parts (relu le 03/12) :
  leur retrait n'impose aucune retouche. Ses deux exemples poussent vers d'autres formes que la phrase M1 ; la mesure du
  choix 10 les compte à part (section 6), item au backlog.

Deux cas de la conception à 0 ligne dans la base servie ont un repli écrit : taux absent avec 20 sortis ou plus
(« Taux d'emploi non publié. ») ; taux présent sans effectif de poursuivants, ou sortis inconnus (la ligne d'avant M1).
`test_toute_la_base_comptes_de_la_conception` rougit si une ligne de la base tombe dans l'un d'eux.

## 3. Nom du master (point 1 de Jarvis)

Mesure du 03/12 (`libelles_mentions.py`, `libelles_mentions.json`) : sur les 291 noms de mention des lignes InserSup de
master, 267 ont un libellé Onisep « master mention X » au rapprochement exact (accents, casse et espaces mis à part) et
unique, 0 ambigu, 24 sans correspondant. Ils couvrent 5 914 des 6 506 masters. Le code prend le libellé Onisep, première
lettre en capitale (« Marketing, vente ») ; les 24 autres gardent le nom de la source en majuscules. Matteo avait validé
« master Marketing, vente » : c'est la forme rendue.

## 3 bis. Bloc national de la mention (Jarvis 03/12)

Mesure du 03/12 sur la base servie : les 9 594 fiches qui portent le chiffre national ont ses trois valeurs (taux des
sortis en emploi, sortis, poursuivants), promotion 2024, et le lien vers le noeud national (`lien`, règle
`insersup_national_mention`), qui donne le nom de la mention et le nombre d'établissements (au moins 5 par noeud). La
fabrique s'applique telle quelle : 9 594 sur 9 594 dans le cas courant (9 523 « k sur 10 », 71 « p sur N »).

Théo (`psup:2032`), mot pour mot (`test_national_theo_mot_pour_mot`) :

> - Chiffre national de la mention, pas celui de cette formation (InserSup, promotion 2024, S2) : 59 % de ceux qui
> arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent. Un an après le diplôme, sur 2 411 diplômés suivis : 676
> ont arrêté leurs études, dont 397 ont un emploi salarié en France. Chiffres du BUT INFORMATIQUE, France entière (37
> établissements).

Nom de la mention, même règle qu'en section 3 (exact et unique), les noms des noeuds étant passés par `norme_libelle`
des deux côtés, puisque c'est elle qui les a faits (`libelles_mentions_national.json`) : licences 41 noms sur 41
(2 005 fiches sur 2 005), masters 179 sur 187 (6 133 fiches sur 6 632 ; 499 gardent le nom de la source) ; BUT : aucun
libellé Onisep sans parcours, nom de la source (957 fiches). Comptes gardés par `test_national_toute_la_base`.

78 fiches ont une phrase nationale identique à celle de l'établissement, arrondis compris (Théo : 58,73 % et 59,09 %).
L'en-tête « pas celui de cette formation », la précision et le périmètre les distinguent
(`test_national_identique_a_l_etablissement_reste_distinguable`).

Séparateur des milliers (Jarvis 03/12) : « 2 411 » partout où la fabrique écrit un effectif. **Espace ordinaire, pas
insécable** : mesure du 03/12, `verificateur._EFFECTIF` lit « 2 411 diplômés » comme 2 411, mais « 2\u00a0411 » et
« 2\u202f411 » comme 411 (`test_effectif_milliers_espace_ordinaire`, témoin compris). La garde à l'octet Claire / site
tient : les deux passent par la même fonction.

## 4. Comptes, remesurés sur la base servie (06178b961537) et comparés à la conception

Tous égaux à la conception (`tests/test_insertion_m1.py`, 03/12) :

| Cas | Lignes | Conception |
|---|---|---|
| courant | 8 004 (5 232 « k sur 10 », 2 772 « p sur N ») | 8 163 avec taux - 159 ; 2 757 à moins de 10 poursuivants + 15 extrêmes |
| personne ne poursuit | 159 | 159 |
| tous poursuivent | 13 | 13 |
| sous le seuil | 1 194 | 1 194 |
| périmètre master / licence / BUT / école d'ingénieurs | 6 506 / 269 / 158 / 74 | idem |
| deux promotions (dont avec taux) | 3 208 (2 111) | idem |
| apprentissage : phrase / note | 9 493 / 4 241 | 4 241 + 5 252 / 4 241 |

Ce qui garde les trois parts (B853, reste ouvert) : le devenir des écoles privées, sur 191 fiches. Le bloc national
(9 594 fiches) passe par la fabrique depuis le 03/12 (section 3 bis). Requête : `valeur_lue`, champs `insertion_nationale_*` ; `valeur`, champ `ecole_devenir_12m` disponible (03/12).

## 5. Garde et non-régression

- Même texte, à l'octet, pour Claire et pour le site : `test_garde_claire_et_site_meme_texte`, sur les cas réels et un id
  par cas et forme de périmètre tiré de la base ; rouge sous `fiches_phrase_recomposee` et sous `insertion_m1_avant`.
- Rien ne casse tant que le site n'a pas suivi : sonde du 03/12, hors de l'arbre de travail (`git archive` de 6c8f86cc
  contre la branche), `fiches.lire` sur les 20 605 fiches qui ont une ligne InserSup ou sont en apprentissage :
  0 écart une fois les deux champs neufs retirés ; champs neufs sur 9 370 et 9 493 fiches.
- Chiffres écrits adossés au vérificateur sur les cas réels ; témoin : sans les valeurs déclarées par M1, les effectifs
  ne sont plus adossés.

## 6. Mesure du choix 10 (prête, à jouer sur la prochaine séance)

`mesure_choix10.py` : les identifiants lus par `lire_fiche`, `suites` et `comparer` viennent de la trace B844 (lignes
`"trace": "outils"` du journal) ; leurs phrases sont recalculées depuis la base ; chaque réponse de Claire (format de
`docs/verite/lot3-seances-01-12/reponses.py`) est classée : `m1_mot_pour_mot`, `m1_reprise` (les deux chiffres et leurs
mots), `consigne_l7` (« 7 diplômés sur 10 ont un emploi »), `consigne_l8` (« Part des diplômés en emploi salarié »),
`ancienne` (trois parts), `taux_seul`.

Mesure d'avant, jouée le 03/12 sur les 65 réponses du 01/12 (sans journal, code d'avant M1) : 16 parlent d'insertion ;
0 forme M1, 10 ancienne forme, 2 exemple de la l. 7 (« 8 sur 10 sont en emploi »), 11 taux seul. Rejouée après le bloc national
(18 964 phrases candidates : 9 370 d'établissement et 9 594 nationales) : mêmes comptes.

```
python docs/verite/lot3-seances-01-12/reponses.py > reponses.json      # adapter SORTIE à la séance
python docs/verite/m1-phrases/mesure_choix10.py --reponses reponses.json --journal railway.jsonl
```

## 7. `src_v2_sha` et mise en prod

`src_v2_sha` change (le nouveau module et les JSON sont dans `src/v2`) : 52851797606f (`git archive` de 9b665fdb, bloc
national compris ; témoin : 6c8f86cc rend b7c935009469, et 39e0e805, avant le bloc national, 37e9a414a097), avant
b7c935009469. Consigne, base et corpus inchangés ; aucune variable.

**La fusion de la PR est le geste de prod** : CI verte et `src/` touché, Railway redéploie seul (CLAUDE.md, section 7).
Aucune mise en prod de ma main.

Témoins après la fusion :
1. `/health` : `src_v2_sha` = 52851797606f, base 06178b961537 et consigne 4e8134864012 inchangées ; canary vert.
2. Lignes de démarrage sans garde ni erreur.
3. Critère sur toute la réponse d'avant : `GET /v2/fiches?ids=psup:2032,mm:1801081AVB4N,psup_app:46220,mm:1402045MUZX6`
   lu AVANT la fusion et après. Après, chaque fiche, champs `insertion.phrases` et `apprentissage_phrases` retirés, est
   égale à celle d'avant ; ces champs portent les textes de `tests/test_insertion_m1.py` (`REELS`). Rouge avant
   (champs absents), vert après.
4. Facultatif, payant, sur go seulement : un tour réel « que deviennent les diplômés du BUT informatique de
   Bourg-en-Bresse ? » (environ 0,07 USD, prix réaliste du 24/11), pour lire la trace et le texte de Claire.

Retour arrière : revert du commit de fusion (à CI verte, il redéploie seul) ; ou `railway up` d'un `git archive` de
6c8f86cc (`sha_src_v2` b7c935009469) avec `--path-as-root`. Le site ne lit pas encore les champs neufs : rien à défaire
côté site.
