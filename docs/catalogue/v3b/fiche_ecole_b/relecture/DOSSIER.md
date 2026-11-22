# Relecture de l'affichage, fiche d'école variante B
Base `6c6761484548`, 30 fiches (graines 1 et 2 : les 20 de la première relecture ; graine 3 : 10 neuves), version 2. Pour chaque fiche : ce que le site affiche en haut (titre, intitulé, quatre chiffres), puis le bloc `ecole` en entier, puis les phrases d'aujourd'hui (`selon_ecole`).
Question au relecteur : un élève comprend-il d'un coup d'œil quel diplôme c'est, combien il coûte, combien de places et ce que deviennent les diplômés ? Un chiffre est-il faux, trompeur, ou contredit par la phrase ?

## univ:eb2f3a5e429 (graine 1) : repli, sans_prix_chiffre, peu_suivi, plusieurs_campus
**Diplôme d'école visé par l'État, NEOMA Business School**  
Diplôme d'études supérieures spécialisées en management international  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 19 500 à 33 500 € (le cursus, selon le parcours) | 90 (places au concours propre, après un bac+3) | Devenir mal connu (70 % dans une situation non détaillée)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, NEOMA Business School",
  "intitule": "Diplôme d'études supérieures spécialisées en management international",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP37684",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "fourchette",
  "total_eur": null,
  "annees": null,
  "par_an_eur": null,
  "min_eur": 19500,
  "max_eur": 33500,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "entre 19 500 et 33 500 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 90,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 320,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 266,
  "parts_pct": {
   "emploi_salarie_fr": 27,
   "poursuite_etudes": 3,
   "autre": 70
  },
  "promotion": "2024",
  "salaire_median_net_eur": 2640,
  "salaire_promotion": "2022"
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP37684).
- Prix : entre 19 500 et 33 500 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026).
- Places offertes en 2026 (ministère) : Concours propre : 90 places ; admission sur titres (concours propre de l'école) : 320 places en 2e année du programme (entrée après un bac+4). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 266 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 27 % ont un emploi salarié en France ; 3 % continuent leurs études en France ; 70 % sont dans une autre situation que la source ne détaille pas. La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel. Salaire net mensuel médian des salariés en France : 2 640 euros (promotion 2022, la plus récente publiée).

## univ:e264d66baf4 (graine 1) : repli, sans_prix_chiffre, sans_devenir, plusieurs_campus
**Diplôme d'école visé par l'État, Institut Supérieur de Commerce**  
Diplôme d'études avancées en management international des entreprises  
Étiquette : Visé, sans valeur de master
Bac+5 (en 2 ans, après un bac+3) | 13 850 à 22 000 € (le cursus, selon le parcours) | Plusieurs voies (d'entrée, voir Places) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, Institut Supérieur de Commerce",
  "intitule": "Diplôme d'études avancées en management international des entreprises",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP42666",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "fourchette",
  "total_eur": null,
  "annees": null,
  "par_an_eur": null,
  "min_eur": 13850,
  "max_eur": 22000,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "entre 13 850 et 22 000 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 150,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": null,
    "nombre": 150,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "International",
    "nombre": 50,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 150,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "International",
    "nombre": 50,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP42666).
- Prix : entre 13 850 et 22 000 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026).
- Places offertes en 2026 (ministère) : Concours propre : 150 places ; admission sur titres (concours propre de l'école) : 150 places en 1re année du programme (entrée après un bac+3), 50 en 1re année du programme (entrée après un bac+3) (International), 150 en 2e année du programme (entrée après un bac+4), 50 en 2e année du programme (entrée après un bac+4) (International). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).

## psup:26009 (graine 1) : sans_devenir
**Programme grande école, ESDES LYON BUSINESS SCHOOL**  
Diplôme en management et gestion des entreprises (PGE) de l'ESDES  
Étiquette : Grade de master
Bac+5 (en 5 ans, après le bac) | 12 600 € (par an en moyenne) | 120 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Programme grande école",
  "type_source": "rncp",
  "libelle": "Programme grande école, ESDES LYON BUSINESS SCHOOL",
  "intitule": "Diplôme en management et gestion des entreprises (PGE) de l'ESDES",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP42396",
  "rncp_fin": "31/08/2031"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 5,
  "duree_ans": 5
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 62900,
  "annees": 5,
  "par_an_eur": 12600,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "62 900 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 13 000 euros par an en moyenne (le total divisé par 5)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "ACCES",
    "nombre": 70,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 25,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": null,
    "nombre": 400,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Voie internationale",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Voie nationale",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "Voie internationale",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": "Voie internationale",
    "nombre": 120,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 5 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP42396).
- Prix : 62 900 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 13 000 euros par an en moyenne (le total divisé par 5).
- Places offertes en 2026 (ministère), le document donnant ce programme sur 2 lignes sans dire en quoi elles diffèrent : Ligne de la page 11 : ACCES : 70 places ; admission sur titres (concours propre de l'école) : 25 places en 3e année du programme (entrée après un bac+2), 400 en 4e année du programme (entrée après un bac+3). Ligne de la page 23 : admission sur titres (concours propre de l'école) : 10 places en 1re année du programme (entrée après le bac) (Voie internationale), 10 en 2e année du programme (entrée après un bac+1) (Voie nationale), 5 en 3e année du programme (entrée après un bac+2) (Voie internationale), 120 en 4e année du programme (entrée après un bac+3) (Voie internationale). Claire ne connaît ni les épreuves ni les dates (voir l'école ou le concours commun ACCÈS).

## psup:27122 (graine 1) : repli, sans_prix_chiffre, peu_suivi
**Diplôme d'école visé par l'État, 3IS Institut International de l'Image et du Son**  
Option Son, Diplôme d'études supérieures en techniques de l'image et du son  
Étiquette : Visé, sans valeur de licence
Bac+3 (en 3 ans, après le bac) | 28 200 à 34 500 € (le cursus, selon le parcours) | 100 (places sur Parcoursup en 2025) | Devenir mal connu (51 % dans une situation non détaillée)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, 3IS Institut International de l'Image et du Son",
  "intitule": "Diplôme d'études supérieures en techniques de l'image et du son",
  "precision": "Option Son"
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP40327",
  "rncp_fin": "31/08/2028"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "fourchette",
  "total_eur": null,
  "annees": null,
  "par_an_eur": null,
  "min_eur": 28200,
  "max_eur": 34500,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "entre 28 200 et 34 500 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 200,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 60,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 190,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 60,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 205,
  "parts_pct": {
   "emploi_salarie_fr": 29,
   "poursuite_etudes": 20,
   "autre": 51
  },
  "promotion": "2024",
  "salaire_median_net_eur": 1810,
  "salaire_promotion": "2022"
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP40327).
- Prix : entre 28 200 et 34 500 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026).
- Places offertes en 2026 (ministère) : Concours propre : 200 places ; admission sur titres (concours propre de l'école) : 60 places en 1re année du programme (entrée après le bac) (Internationaux), 190 en 2e année du programme (entrée après un bac+1), 60 en 3e année du programme (entrée après un bac+2). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 205 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 29 % ont un emploi salarié en France ; 20 % continuent leurs études en France ; 51 % sont dans une autre situation que la source ne détaille pas. La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel. Salaire net mensuel médian des salariés en France : 1 810 euros (promotion 2022, la plus récente publiée).

## univ:e929419899e (graine 1) : repli, plusieurs_campus
**Diplôme d'école visé par l'État, École Émile Cohl**  
Dessinateur praticien  
Étiquette : Visé, sans valeur de licence
Bac+3 (en 3 ans, après le bac) | 9 100 € (par an en moyenne) | 220 (places au concours propre, après le bac) | 63 % (poursuivent leurs études en France, 22 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, École Émile Cohl",
  "intitule": "Dessinateur praticien",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP40341",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "total",
  "total_eur": 27180,
  "annees": 3,
  "par_an_eur": 9100,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "27 180 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 100 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 220,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": "egalite",
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": null,
    "nombre": 220,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": "egalite_partie",
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 154,
  "parts_pct": {
   "emploi_salarie_fr": 15,
   "poursuite_etudes": 63,
   "autre": 22
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP40341).
- Prix : 27 180 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 100 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 220 places ; admission sur titres (concours propre de l'école) : 220 places en 1re année du programme (entrée après le bac) (le document ne dit pas si elles s'ajoutent à la voie principale ; les deux cases du document portent le même nombre, 220). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 154 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 15 % ont un emploi salarié en France ; 63 % continuent leurs études en France ; 22 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## univ:e622e70ead2 (graine 1) : repli, plusieurs_campus, petit_effectif
**Diplôme d'école visé par l'État, Rennes School of Business**  
Diplôme supérieur en finance internationale  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 14 500 € (par an en moyenne) | Plusieurs voies (d'entrée, voir Places) | 58 % (en emploi salarié en France, 28 % non détaillés, sur 43 diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, Rennes School of Business",
  "intitule": "Diplôme supérieur en finance internationale",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP41231",
  "rncp_fin": "31/08/2030"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 28900,
  "annees": 2,
  "par_an_eur": 14500,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "28 900 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 14 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 500,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": "egalite",
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": null,
    "nombre": 200,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": "egalite_partie",
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 300,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": "egalite_partie",
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 43,
  "parts_pct": {
   "emploi_salarie_fr": 58,
   "poursuite_etudes": 14,
   "autre": 28
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP41231).
- Prix : 28 900 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 14 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : Concours propre : 500 places ; admission sur titres (concours propre de l'école) : 200 places en 1re année du programme (entrée après un bac+3), 300 en 2e année du programme (entrée après un bac+4) (le document ne dit pas si elles s'ajoutent à la voie principale ; leur somme fait aussi 500). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 43 diplômés suivis (InserSup, promotion 2024), 12 mois après : 58 % ont un emploi salarié en France ; 14 % continuent leurs études en France ; 28 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## univ:ec482b62dcc (graine 1) : repli, sans_devenir
**Diplôme d'école visé par l'État, ESSEC Business School**  
Diplôme en gestion du luxe  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 22 900 € (par an en moyenne) | 40 (places sur dossier, après un bac+3) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, ESSEC Business School",
  "intitule": "Diplôme en gestion du luxe",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP41182",
  "rncp_fin": "31/08/2028"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 45830,
  "annees": 2,
  "par_an_eur": 22900,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "45 830 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 23 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Admission sur dossier",
    "nombre": 40,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP41182).
- Prix : 45 830 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 23 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : Admission sur dossier : 40 places. Claire ne connaît ni les épreuves ni les dates (voir l'école).

## psup:39130 (graine 1) : aucun cas particulier
**Bachelor, EDC Paris Business School**  
Bachelor en management  
Étiquette : Grade de licence
Bac+3 (en 3 ans, après le bac) | 10 300 € (par an en moyenne) | 20 (places sur Parcoursup en 2025) | 83 % (poursuivent leurs études en France, 11 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, EDC Paris Business School",
  "intitule": "Bachelor en management",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP39442",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 30900,
  "annees": 3,
  "par_an_eur": 10300,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2025",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "30 900 euros pour les 3 ans (selon l'Onisep, tarif 2025), soit environ 10 000 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 80,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 100,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 240,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 211,
  "parts_pct": {
   "emploi_salarie_fr": 6,
   "poursuite_etudes": 83,
   "autre": 11
  },
  "promotion": "2023, 2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP39442).
- Prix : 30 900 euros pour les 3 ans (selon l'Onisep, tarif 2025), soit environ 10 000 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 80 places ; admission sur titres (concours propre de l'école) : 100 places en 1re année du programme (entrée après le bac) (Internationaux), 10 en 2e année du programme (entrée après un bac+1), 240 en 3e année du programme (entrée après un bac+2). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 211 diplômés suivis (InserSup, promotion 2023, 2024), 12 mois après : 6 % ont un emploi salarié en France ; 83 % continuent leurs études en France ; 11 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## psup:45550 (graine 1) : sans_devenir
**Bachelor, ECOLE CENTRALE LYON**  
Bachelor science des données pour une entreprise responsable  
Étiquette : Grade de licence
Bac+4 (en 4 ans, après le bac) | 15 200 € (par an en moyenne) | 60 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, ECOLE CENTRALE LYON",
  "intitule": "Bachelor science des données pour une entreprise responsable",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP42300",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 4,
  "duree_ans": 4
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 60600,
  "annees": 4,
  "par_an_eur": 15200,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "60 600 euros pour les 4 ans (selon l'Onisep, tarif 2026), soit environ 15 000 euros par an en moyenne (le total divisé par 4)"
 },
 "places": null,
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 4 ans ; on en sort à bac+4.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP42300).
- Prix : 60 600 euros pour les 4 ans (selon l'Onisep, tarif 2026), soit environ 15 000 euros par an en moyenne (le total divisé par 4).

## univ:e55ce016b97 (graine 1) : sans_devenir, plusieurs_campus
**MSc, Excelia**  
Diplôme d'études supérieures spécialisées en management global - MSc en Business Management  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 12 600 € (par an en moyenne) | 360 (places après un bac+3, sur titres) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "MSc",
  "type_source": "onisep",
  "libelle": "MSc, Excelia",
  "intitule": "Diplôme d'études supérieures spécialisées en management global - MSc en Business Management",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP39434",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 25150,
  "annees": 2,
  "par_an_eur": 12600,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "25 150 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 13 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "ast_1re_annee",
    "voie": "Admission France",
    "nombre": 360,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Admissions internationales",
    "nombre": 100,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Admission France",
    "nombre": 85,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Admissions internationales",
    "nombre": 40,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP39434).
- Prix : 25 150 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 13 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : admission sur titres (concours propre de l'école) : 360 places en 1re année du programme (entrée après un bac+3) (Admission France), 100 en 1re année du programme (entrée après un bac+3) (Admissions internationales), 85 en 2e année du programme (entrée après un bac+4) (Admission France), 40 en 2e année du programme (entrée après un bac+4) (Admissions internationales). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).

## psup:26443 (graine 2) : repli, petit_effectif
**Diplôme d'école visé par l'État, ESRA - Paris**  
Diplôme d'études supérieures du film d'animation  
Étiquette : Visé, sans valeur de licence
Bac+3 (en 3 ans, après le bac) | 9 300 € (par an en moyenne) | 30 (places sur Parcoursup en 2025) | 39 % (en emploi salarié en France, 47 % non détaillés, sur 28 diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, ESRA - Paris",
  "intitule": "Diplôme d'études supérieures du film d'animation",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP41244",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "total",
  "total_eur": 27900,
  "annees": 3,
  "par_an_eur": 9300,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "27 900 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 300 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 100,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 20,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 20,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 28,
  "parts_pct": {
   "emploi_salarie_fr": 39,
   "poursuite_etudes": 14,
   "autre": 47
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP41244).
- Prix : 27 900 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 300 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 100 places ; admission sur titres (concours propre de l'école) : 30 places en 1re année du programme (entrée après le bac) (Internationaux), 20 en 2e année du programme (entrée après un bac+1), 20 en 3e année du programme (entrée après un bac+2). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 28 diplômés suivis (InserSup, promotion 2024), 12 mois après : 39 % ont un emploi salarié en France ; 14 % continuent leurs études en France ; 47 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## univ:eadd19d174b (graine 2) : repli, sans_prix_chiffre, sans_devenir
**Diplôme d'école visé par l'État, ESCP Business School**  
Diplôme d'études avancées en management international des entreprises  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 17 500 à 33 000 € (le cursus, selon le parcours) | 1 500 (places au concours propre, après un bac+3) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, ESCP Business School",
  "intitule": "Diplôme d'études avancées en management international des entreprises",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP42807",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "fourchette",
  "total_eur": null,
  "annees": null,
  "par_an_eur": null,
  "min_eur": 17500,
  "max_eur": 33000,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "entre 17 500 et 33 000 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 1500,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP42807).
- Prix : entre 17 500 et 33 000 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026).
- Places offertes en 2026 (ministère) : Concours propre : 1500 places. Claire ne connaît ni les épreuves ni les dates (voir l'école).

## univ:eb39fbd029e (graine 2) : sans_devenir, plusieurs_campus
**Bachelor, GEM Alpine Business School**  
Bachelor en sciences du management - diplôme supérieur en développement digital et commercial  
Étiquette : Grade de licence
Bac+3 (en 3 ans, après le bac) | 8 900 € (par an, 2 années sur 3 publiées) | 200 (places après le bac, sur titres) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, GEM Alpine Business School",
  "intitule": "Bachelor en sciences du management - diplôme supérieur en développement digital et commercial",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP38755",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "partiel",
  "total_eur": 17800,
  "annees": 2,
  "par_an_eur": 8900,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "8 900 euros par an (selon l'Onisep, tarif 2026) ; le total publié, 17 800 euros, ne couvre que 2 années sur les 3 du cursus"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "ast_1re_annee",
    "voie": null,
    "nombre": 200,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 25,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 280,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP38755).
- Prix : 8 900 euros par an (selon l'Onisep, tarif 2026) ; le total publié, 17 800 euros, ne couvre que 2 années sur les 3 du cursus.
- Places offertes en 2026 (ministère) : admission sur titres (concours propre de l'école) : 200 places en 1re année du programme (entrée après le bac), 25 en 2e année du programme (entrée après un bac+1), 280 en 3e année du programme (entrée après un bac+2). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).

## psup:26163 (graine 2) : repli, peu_suivi, plusieurs_campus
**Diplôme d'école visé par l'État, Ecole Camondo**  
Architecte d'intérieur - designer  
Étiquette : Grade de master
Bac+5 (en 5 ans, après le bac) | 10 800 € (par an en moyenne) | 70 (places sur Parcoursup en 2025) | Devenir mal connu (68 % dans une situation non détaillée)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, Ecole Camondo",
  "intitule": "Architecte d'intérieur - designer",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP39543",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 5,
  "duree_ans": 5
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 53800,
  "annees": 5,
  "par_an_eur": 10800,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "53 800 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 11 000 euros par an en moyenne (le total divisé par 5)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 104,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 12,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 21,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": null,
    "nombre": 12,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 63,
  "parts_pct": {
   "emploi_salarie_fr": 27,
   "poursuite_etudes": 5,
   "autre": 68
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 5 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP39543).
- Prix : 53 800 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 11 000 euros par an en moyenne (le total divisé par 5).
- Places offertes en 2026 (ministère) : Concours propre : 104 places ; admission sur titres (concours propre de l'école) : 12 places en 2e année du programme (entrée après un bac+1), 21 en 3e année du programme (entrée après un bac+2), 12 en 4e année du programme (entrée après un bac+3). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 63 diplômés suivis (InserSup, promotion 2024), 12 mois après : 27 % ont un emploi salarié en France ; 5 % continuent leurs études en France ; 68 % sont dans une autre situation que la source ne détaille pas. La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel. Salaire : non publié pour ce diplôme.

## psup:26125 (graine 2) : plusieurs_campus
**Bachelor, NEOMA Business School - Campus de Reims**  
Bachelor en sciences du management - diplôme d'études supérieures en développement international et entrepreneuriat  
Étiquette : Grade de licence
Bac+4 (en 4 ans, après le bac) | 14 000 € (par an en moyenne) | 110 (places sur Parcoursup en 2025) | 81 % (poursuivent leurs études en France, 13 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, NEOMA Business School - Campus de Reims",
  "intitule": "Bachelor en sciences du management - diplôme d'études supérieures en développement international et entrepreneuriat",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP42261",
  "rncp_fin": "31/08/2031"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 4,
  "duree_ans": 4
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 56000,
  "annees": 4,
  "par_an_eur": 14000,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "56 000 euros pour les 4 ans (selon l'Onisep, tarif 2026), soit environ 14 000 euros par an en moyenne (le total divisé par 4)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "SESAME",
    "nombre": 770,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Concours international",
    "nombre": 70,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Concours international",
    "nombre": 20,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "Concours international",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 378,
  "parts_pct": {
   "emploi_salarie_fr": 6,
   "poursuite_etudes": 81,
   "autre": 13
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 4 ans ; on en sort à bac+4.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP42261).
- Prix : 56 000 euros pour les 4 ans (selon l'Onisep, tarif 2026), soit environ 14 000 euros par an en moyenne (le total divisé par 4).
- Places offertes en 2026 (ministère) : SESAME : 770 places ; admission sur titres (concours propre de l'école) : 70 places en 1re année du programme (entrée après le bac) (Concours international), 20 en 2e année du programme (entrée après un bac+1) (Concours international), 10 en 3e année du programme (entrée après un bac+2) (Concours international). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école ou le concours commun Sésame).
- Que deviennent les 378 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 6 % ont un emploi salarié en France ; 81 % continuent leurs études en France ; 13 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## univ:e5564447f07 (graine 2) : repli, plusieurs_campus, petit_effectif
**Diplôme d'école visé par l'État, Rennes School of Business**  
Diplôme supérieur en logistique et gestion de la chaîne d'approvisionnement  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 14 500 € (par an en moyenne) | Plusieurs voies (d'entrée, voir Places) | 63 % (en emploi salarié en France, 26 % non détaillés, sur 27 diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, Rennes School of Business",
  "intitule": "Diplôme supérieur en logistique et gestion de la chaîne d'approvisionnement",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP41232",
  "rncp_fin": "31/08/2030"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 28900,
  "annees": 2,
  "par_an_eur": 14500,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "28 900 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 14 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 200,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": "egalite",
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": null,
    "nombre": 100,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": "egalite_partie",
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 100,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": "egalite_partie",
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 27,
  "parts_pct": {
   "emploi_salarie_fr": 63,
   "poursuite_etudes": 11,
   "autre": 26
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP41232).
- Prix : 28 900 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 14 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : Concours propre : 200 places ; admission sur titres (concours propre de l'école) : 100 places en 1re année du programme (entrée après un bac+3), 100 en 2e année du programme (entrée après un bac+4) (le document ne dit pas si elles s'ajoutent à la voie principale ; leur somme fait aussi 200). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 27 diplômés suivis (InserSup, promotion 2024), 12 mois après : 63 % ont un emploi salarié en France ; 11 % continuent leurs études en France ; 26 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## univ:ea785331ae9 (graine 2) : plusieurs_campus
**Programme grande école, TBS Education**  
Diplôme du programme grande école de TBS Education  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 17 000 € (par an en moyenne) | 380 (places après un bac+3, sur titres) | 51 % (en emploi salarié en France, 34 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Programme grande école",
  "type_source": "onisep",
  "libelle": "Programme grande école, TBS Education",
  "intitule": "Diplôme du programme grande école de TBS Education",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP36421",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 34000,
  "annees": 2,
  "par_an_eur": 17000,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "34 000 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 17 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "prepa",
    "voie": "BCE",
    "nombre": 360,
    "debut_programme": 2,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "prepa",
    "voie": "Littéraires",
    "nombre": 30,
    "debut_programme": 2,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Concours propre AST1",
    "nombre": 40,
    "debut_programme": 2,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Concours propre AST2",
    "nombre": 380,
    "debut_programme": 2,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Concours international",
    "nombre": 80,
    "debut_programme": 2,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 1066,
  "parts_pct": {
   "emploi_salarie_fr": 51,
   "poursuite_etudes": 15,
   "autre": 34
  },
  "promotion": "2024",
  "salaire_median_net_eur": 2680,
  "salaire_promotion": "2022"
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP36421).
- Prix : 34 000 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 17 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : admission sur titres : Concours propre AST2 : 380 places en 2e année du programme (entrée après un bac+3) ; Concours international : 80 places en 2e année du programme (entrée après un bac+3). Ce programme a aussi d'autres entrées, plus tôt (après une prépa ; après un bac+2) : leurs places ne sont pas comptées ici. Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 1066 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 51 % ont un emploi salarié en France ; 15 % continuent leurs études en France ; 34 % sont dans une autre situation que la source ne détaille pas. Salaire net mensuel médian des salariés en France : 2 680 euros (promotion 2022, la plus récente publiée).

## psup:23906 (graine 2) : plusieurs_campus
**Bachelor, ICD International Business School - Campus de Paris**  
Option Event Management, Bachelor en sciences du management - diplôme de responsable du développement commercial et marketing  
Étiquette : Grade de licence
Bac+3 (en 3 ans, après le bac) | 9 000 € (par an en moyenne) | 30 (places sur Parcoursup en 2025) | 73 % (poursuivent leurs études en France, 15 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, ICD International Business School - Campus de Paris",
  "intitule": "Bachelor en sciences du management - diplôme de responsable du développement commercial et marketing",
  "precision": "Option Event Management"
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP39556",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 26850,
  "annees": 3,
  "par_an_eur": 9000,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "26 850 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 000 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 125,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 40,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 43,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 40,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 129,
  "parts_pct": {
   "emploi_salarie_fr": 12,
   "poursuite_etudes": 73,
   "autre": 15
  },
  "promotion": "2023, 2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP39556).
- Prix : 26 850 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 000 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 125 places ; admission sur titres (concours propre de l'école) : 40 places en 1re année du programme (entrée après le bac) (Internationaux), 43 en 2e année du programme (entrée après un bac+1), 40 en 3e année du programme (entrée après un bac+2). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 129 diplômés suivis (InserSup, promotion 2023, 2024), 12 mois après : 12 % ont un emploi salarié en France ; 73 % continuent leurs études en France ; 15 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## psup:26268 (graine 2) : sans_devenir
**Bachelor, Ecole management Strasbourg**  
Bachelor en sciences du management - diplôme d'affaires internationales  
Étiquette : Grade de licence
Bac+3 (en 3 ans, après le bac) | 8 500 € (par an, gratuit en apprentissage) | 160 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, Ecole management Strasbourg",
  "intitule": "Bachelor en sciences du management - diplôme d'affaires internationales",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP42405",
  "rncp_fin": "31/08/2031"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 25500,
  "annees": 3,
  "par_an_eur": 8500,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": "en_apprentissage",
  "texte": "25 500 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 8 500 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Ecricome Bachelor",
    "nombre": 160,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Post Bac International",
    "nombre": 80,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Concours propre",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Bac+ 1  International",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "Bac+ 2  International",
    "nombre": 20,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP42405).
- Prix : 25 500 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 8 500 euros par an en moyenne (le total divisé par 3) ; gratuit en apprentissage (selon l'école).
- Places offertes en 2026 (ministère) : Ecricome Bachelor : 160 places ; admission sur titres (concours propre de l'école) : 80 places en 1re année du programme (entrée après le bac) (Post Bac International), 10 en 1re année du programme (entrée après le bac) (Concours propre), 10 en 2e année du programme (entrée après un bac+1) (Bac+1 International), 20 en 3e année du programme (entrée après un bac+2) (Bac+2 International). Claire ne connaît ni les épreuves ni les dates (voir l'école ou le concours commun Ecricome).

## psup:51917 (graine 2) : plusieurs_campus
**Bachelor, Institut Supérieur de Commerce de Paris**  
Parcours Sport-Etudes (Football), Bachelor en sciences du management - diplôme d'études supérieures en management  
Étiquette : Grade de licence
Bac+3 (en 3 ans, après le bac) | 9 500 € (par an en moyenne) | Non publié (places de ce parcours) | 75 % (poursuivent leurs études en France, 17 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, Institut Supérieur de Commerce de Paris",
  "intitule": "Bachelor en sciences du management - diplôme d'études supérieures en management",
  "precision": "Parcours Sport-Etudes (Football)"
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP41008",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 28600,
  "annees": 3,
  "par_an_eur": 9500,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "28 600 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 500 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 300,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": "egalite",
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Campus Paris",
    "nombre": 200,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": "egalite_partie",
    "internationale": false,
    "campus": "Paris"
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 75,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Voie de la diversité",
    "nombre": 40,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 50,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "International",
    "nombre": 20,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 200,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "International",
    "nombre": 50,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 287,
  "parts_pct": {
   "emploi_salarie_fr": 8,
   "poursuite_etudes": 75,
   "autre": 17
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP41008).
- Prix : 28 600 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 500 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 300 places pour les deux campus, dont 200 à Paris ; admission sur titres (concours propre de l'école) : 75 places en 1re année du programme (entrée après le bac) (Internationaux), 40 en 1re année du programme (entrée après le bac) (Voie de la diversité), 50 en 2e année du programme (entrée après un bac+1), 20 en 2e année du programme (entrée après un bac+1) (International), 200 en 3e année du programme (entrée après un bac+2), 50 en 3e année du programme (entrée après un bac+2) (International). Autres places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 287 diplômés suivis (InserSup, promotion 2024), 12 mois après : 8 % ont un emploi salarié en France ; 75 % continuent leurs études en France ; 17 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## univ:e81fb08057b (graine 3) : repli, sans_devenir
**Diplôme d'école visé par l'État, Brassart Paris**  
Expert en conception, réalisation et animation 3D  
Étiquette : Visé, sans valeur de master
Bac+5 (en 2 ans, après un bac+3) | 8 300 € (par an en moyenne) | Non publié (places) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, Brassart Paris",
  "intitule": "Expert en conception, réalisation et animation 3D",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP39557",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "total",
  "total_eur": 16580,
  "annees": 2,
  "par_an_eur": 8300,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "16 580 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 8 300 euros par an en moyenne (le total divisé par 2)"
 },
 "places": null,
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP39557).
- Prix : 16 580 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 8 300 euros par an en moyenne (le total divisé par 2).

## psup:39082 (graine 3) : sans_prix_chiffre, plusieurs_campus
**Bachelor, EDHEC Nice**  
Bachelor en sciences du management - diplôme supérieur de management international de l'entreprise  
Étiquette : Grade de licence
Bac+4 (en 4 ans, après le bac) | 50 000 à 95 600 € (le cursus, selon le parcours) | 20 (places sur Parcoursup en 2025) | 69 % (poursuivent leurs études en France, 22 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, EDHEC Nice",
  "intitule": "Bachelor en sciences du management - diplôme supérieur de management international de l'entreprise",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP40715",
  "rncp_fin": "31/08/2030"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 4,
  "duree_ans": 4
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "fourchette",
  "total_eur": null,
  "annees": null,
  "par_an_eur": null,
  "min_eur": 50000,
  "max_eur": 95600,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "entre 50 000 et 95 600 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 1040,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": null,
    "nombre": 325,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 831,
  "parts_pct": {
   "emploi_salarie_fr": 9,
   "poursuite_etudes": 69,
   "autre": 22
  },
  "promotion": "2024",
  "salaire_median_net_eur": 2310,
  "salaire_promotion": "2022"
 }
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 4 ans ; on en sort à bac+4.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP40715).
- Prix : entre 50 000 et 95 600 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026).
- Places offertes en 2026 (ministère) : Concours propre : 1040 places ; admission sur titres (concours propre de l'école) : 325 places en 1re année du programme (entrée après le bac), 30 en 3e année du programme (entrée après un bac+2). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 831 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 9 % ont un emploi salarié en France ; 69 % continuent leurs études en France ; 22 % sont dans une autre situation que la source ne détaille pas. Salaire net mensuel médian des salariés en France : 2 310 euros (promotion 2022, la plus récente publiée).

## psup:48969 (graine 3) : sans_devenir
**Bachelor, Ecole Supérieure de Gestion et Finance**  
Diplôme de finance  
Étiquette : Visé, sans valeur de licence
Bac+3 (en 3 ans, après le bac) | 9 600 € (par an, gratuit en apprentissage) | 30 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "parcoursup",
  "libelle": "Bachelor, Ecole Supérieure de Gestion et Finance",
  "intitule": "Diplôme de finance",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP41197",
  "rncp_fin": "31/08/2028"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "total",
  "total_eur": 28900,
  "annees": 3,
  "par_an_eur": 9600,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": "en_apprentissage",
  "texte": "28 900 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 600 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours Propre",
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Voie FR",
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Voie",
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "Voie FR",
    "nombre": 15,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "Voie",
    "nombre": 15,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP41197).
- Prix : 28 900 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 9 600 euros par an en moyenne (le total divisé par 3) ; gratuit en apprentissage (selon l'école).
- Places offertes en 2026 (ministère) : Concours Propre : 30 places ; admission sur titres (concours propre de l'école) : 30 places en 1re année du programme (entrée après le bac) (Internationaux), 30 en 2e année du programme (entrée après un bac+1) (Voie FR), 30 en 2e année du programme (entrée après un bac+1) (Voie), 15 en 3e année du programme (entrée après un bac+2) (Voie FR), 15 en 3e année du programme (entrée après un bac+2) (Voie). Claire ne connaît ni les épreuves ni les dates (voir l'école).

## univ:e4816c74972 (graine 3) : repli, sans_prix_chiffre, peu_suivi, plusieurs_campus
**Diplôme d'école visé par l'État, Montpellier Business School**  
Diplôme d'études supérieures spécialisées en management des organisations  
Étiquette : Visé, sans valeur de master
Bac+5 (en 2 ans, après un bac+3) | 17 200 à 27 200 € (le cursus, selon le parcours) | 150 (places au concours propre, après un bac+3) | Devenir mal connu (58 % dans une situation non détaillée)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, Montpellier Business School",
  "intitule": "Diplôme d'études supérieures spécialisées en management des organisations",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP42669",
  "rncp_fin": "31/08/2029"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "fourchette",
  "total_eur": null,
  "annees": null,
  "par_an_eur": null,
  "min_eur": 17200,
  "max_eur": 27200,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "entre 17 200 et 27 200 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 150,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 90,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Rentrée décalée",
    "nombre": 30,
    "debut_programme": 3,
    "entree_bac_plus": 4,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "diplome",
  "suivis": 81,
  "parts_pct": {
   "emploi_salarie_fr": 15,
   "poursuite_etudes": 27,
   "autre": 58
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP42669).
- Prix : entre 17 200 et 27 200 euros pour le cursus, selon le parcours (selon l'Onisep, tarif 2026).
- Places offertes en 2026 (ministère) : Concours propre : 150 places ; admission sur titres (concours propre de l'école) : 90 places en 2e année du programme (entrée après un bac+4), 30 en 2e année du programme (entrée après un bac+4) (Rentrée décalée). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 81 diplômés suivis (InserSup, promotion 2024), 12 mois après : 15 % ont un emploi salarié en France ; 27 % continuent leurs études en France ; 58 % sont dans une autre situation que la source ne détaille pas. La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel. Salaire : non publié pour ce diplôme.

## psup_app:48141 (graine 3) : sans_devenir, plusieurs_campus
**Bachelor, ASCENCIA Business School**  
Bachelor gestion et développement commercial  
Étiquette : Visé, sans valeur de licence
Bac+3 (en 3 ans, après le bac) | Gratuit (pour l'apprenti) | 50 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, ASCENCIA Business School",
  "intitule": "Bachelor gestion et développement commercial",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": null,
  "rncp": "RNCP39135",
  "rncp_fin": "31/08/2027"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide.",
 "valeur_reference": "Code de l'éducation, D. 613-38 à D. 613-45",
 "prix": {
  "statut": "total",
  "total_eur": 19900,
  "annees": 3,
  "par_an_eur": 6600,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": "pour_l_apprenti",
  "texte": "19 900 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 6 600 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 270,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "International",
    "nombre": 30,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 350,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45) (RNCP39135).
- Prix : gratuit pour l'apprenti (selon la fiche) ; hors apprentissage, pour le même diplôme dans ce lieu : 19 900 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 6 600 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 270 places ; admission sur titres (concours propre de l'école) : 30 places en 1re année du programme (entrée après le bac) (International), 350 en 3e année du programme (entrée après un bac+2). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).

## univ:e8df36cfabf (graine 3) : repli, plusieurs_campus, petit_effectif
**Diplôme d'école visé par l'État, ICN Business School**  
Diplôme d'études supérieures spécialisées en management par l'innovation  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 12 000 € (par an en moyenne) | 300 (places au concours propre, après un bac+3) | 57 % (en emploi salarié en France, 33 % non détaillés, sur 30 diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, ICN Business School",
  "intitule": "Diplôme d'études supérieures spécialisées en management par l'innovation",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP42682",
  "rncp_fin": "31/08/2028"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 24000,
  "annees": 2,
  "par_an_eur": 12000,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "24 000 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 12 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 300,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Internationaux",
    "nombre": 400,
    "debut_programme": 3,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 30,
  "parts_pct": {
   "emploi_salarie_fr": 57,
   "poursuite_etudes": 10,
   "autre": 33
  },
  "promotion": "2024",
  "salaire_median_net_eur": null,
  "salaire_promotion": null
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP42682).
- Prix : 24 000 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 12 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : Concours propre : 300 places ; admission sur titres (concours propre de l'école) : 400 places en 1re année du programme (entrée après un bac+3) (Internationaux). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 30 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 57 % ont un emploi salarié en France ; 10 % continuent leurs études en France ; 33 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.

## psup:52144 (graine 3) : sans_devenir
**Programme grande école, ESDES LYON BUSINESS SCHOOL**  
Programme Grande Ecole Parcours Sciences et Technologies, Diplôme en management et gestion des entreprises (PGE) de l'ESDES  
Étiquette : Grade de master
Bac+5 (en 5 ans, après le bac) | 12 600 € (par an en moyenne) | Non publié (places de ce parcours) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Programme grande école",
  "type_source": "parcoursup",
  "libelle": "Programme grande école, ESDES LYON BUSINESS SCHOOL",
  "intitule": "Diplôme en management et gestion des entreprises (PGE) de l'ESDES",
  "precision": "Programme Grande Ecole Parcours Sciences et Technologies"
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP42396",
  "rncp_fin": "31/08/2031"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 5,
  "duree_ans": 5
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 62900,
  "annees": 5,
  "par_an_eur": 12600,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "62 900 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 13 000 euros par an en moyenne (le total divisé par 5)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "ACCES",
    "nombre": 70,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 25,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": null,
    "nombre": 400,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Voie internationale",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": "Voie nationale",
    "nombre": 10,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": "Voie internationale",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": "Voie internationale",
    "nombre": 120,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 5 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP42396).
- Prix : 62 900 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 13 000 euros par an en moyenne (le total divisé par 5).
- Places offertes en 2026 (ministère), le document donnant ce programme sur 2 lignes sans dire en quoi elles diffèrent : Ligne de la page 11 : ACCES : 70 places ; admission sur titres (concours propre de l'école) : 25 places en 3e année du programme (entrée après un bac+2), 400 en 4e année du programme (entrée après un bac+3). Ligne de la page 23 : admission sur titres (concours propre de l'école) : 10 places en 1re année du programme (entrée après le bac) (Voie internationale), 10 en 2e année du programme (entrée après un bac+1) (Voie nationale), 5 en 3e année du programme (entrée après un bac+2) (Voie internationale), 120 en 4e année du programme (entrée après un bac+3) (Voie internationale). Claire ne connaît ni les épreuves ni les dates (voir l'école ou le concours commun ACCÈS).

## univ:e00ac5f1a9c (graine 3) : repli, plusieurs_campus
**Diplôme d'école visé par l'État, NEOMA Business School**  
Diplôme d'études supérieures en tech et management - programme TEMA  
Étiquette : Grade de master
Bac+5 (en 2 ans, après un bac+3) | 11 500 € (par an en moyenne) | 5 (places après un bac+3, sur titres) | 60 % (en emploi salarié en France, 30 % non détaillés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, NEOMA Business School",
  "intitule": "Diplôme d'études supérieures en tech et management - programme TEMA",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP42260",
  "rncp_fin": "31/08/2031"
 },
 "niveau": {
  "entree_bac_plus": 3,
  "sortie_bac_plus": 5,
  "duree_ans": 2
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 23000,
  "annees": 2,
  "par_an_eur": 11500,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "23 000 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 12 000 euros par an en moyenne (le total divisé par 2)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "SESAME",
    "nombre": 220,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Concours international",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": "Concours international",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": "Concours France",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": {
  "portee": "ecole_tous_campus",
  "suivis": 57,
  "parts_pct": {
   "emploi_salarie_fr": 60,
   "poursuite_etudes": 10,
   "autre": 30
  },
  "promotion": "2024",
  "salaire_median_net_eur": 2640,
  "salaire_promotion": "2022"
 }
}
```
Phrases d'aujourd'hui :
- On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP42260).
- Prix : 23 000 euros pour les 2 ans (selon l'Onisep, tarif 2026), soit environ 12 000 euros par an en moyenne (le total divisé par 2).
- Places offertes en 2026 (ministère) : admission sur titres (concours propre de l'école) : 5 places en 4e année du programme (entrée après un bac+3) (Concours international), 5 en 4e année du programme (entrée après un bac+3) (Concours France). Ce programme a aussi d'autres entrées, plus tôt (après le bac) : leurs places ne sont pas comptées ici. Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école).
- Que deviennent les 57 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12 mois après : 60 % ont un emploi salarié en France ; 10 % continuent leurs études en France ; 30 % sont dans une autre situation que la source ne détaille pas. Salaire net mensuel médian des salariés en France : 2 640 euros (promotion 2022, la plus récente publiée).

## psup:26128 (graine 3) : repli, sans_devenir, plusieurs_campus
**Diplôme d'école visé par l'État, NEOMA Business School - Campus de Reims**  
Diplôme d'études supérieures en tech et management - programme TEMA  
Étiquette : Grade de master
Bac+5 (en 5 ans, après le bac) | 11 500 € (par an en moyenne) | 50 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": null,
  "type_source": null,
  "libelle": "Diplôme d'école visé par l'État, NEOMA Business School - Campus de Reims",
  "intitule": "Diplôme d'études supérieures en tech et management - programme TEMA",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "master",
  "rncp": "RNCP42260",
  "rncp_fin": "31/08/2031"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 5,
  "duree_ans": 5
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'un master.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 57500,
  "annees": 5,
  "par_an_eur": 11500,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "57 500 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 12 000 euros par an en moyenne (le total divisé par 5)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": true,
  "voies": [
   {
    "colonne": "principale",
    "voie": "SESAME",
    "nombre": 220,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_1re_annee",
    "voie": "Concours international",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": "Concours international",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": true,
    "campus": null
   },
   {
    "colonne": "ast_4e_annee",
    "voie": "Concours France",
    "nombre": 5,
    "debut_programme": 0,
    "entree_bac_plus": 3,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 5 ans ; on en sort à bac+5.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP42260).
- Prix : 57 500 euros pour les 5 ans (selon l'Onisep, tarif 2026), soit environ 12 000 euros par an en moyenne (le total divisé par 5).
- Places offertes en 2026 (ministère) : SESAME : 220 places ; admission sur titres (concours propre de l'école) : 5 places en 1re année du programme (entrée après le bac) (Concours international), 5 en 4e année du programme (entrée après un bac+3) (Concours international), 5 en 4e année du programme (entrée après un bac+3) (Concours France). Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus). Claire ne connaît ni les épreuves ni les dates (voir l'école ou le concours commun Sésame).

## psup:18079 (graine 3) : sans_devenir
**Bachelor, Brest Business School**  
Bachelor en sciences du management - diplôme d'études supérieures en management  
Étiquette : Grade de licence
Bac+3 (en 3 ans, après le bac) | 8 400 € (par an en moyenne) | 40 (places sur Parcoursup en 2025) | Non publié (devenir des diplômés)
```json
{
 "version": "2",
 "mode": "reference",
 "titre": {
  "type": "Bachelor",
  "type_source": "onisep",
  "libelle": "Bachelor, Brest Business School",
  "intitule": "Bachelor en sciences du management - diplôme d'études supérieures en management",
  "precision": null
 },
 "reconnaissance": {
  "vise": true,
  "grade": "licence",
  "rncp": "RNCP40727",
  "rncp_fin": "31/08/2028"
 },
 "niveau": {
  "entree_bac_plus": 0,
  "sortie_bac_plus": 3,
  "duree_ans": 3
 },
 "valeur": "Il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école.",
 "valeur_reference": null,
 "prix": {
  "statut": "total",
  "total_eur": 25200,
  "annees": 3,
  "par_an_eur": 8400,
  "min_eur": null,
  "max_eur": null,
  "premiere_annee_eur": null,
  "annee_tarif": "2026",
  "suite": null,
  "gratuit_apprentissage": null,
  "texte": "25 200 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 8 400 euros par an en moyenne (le total divisé par 3)"
 },
 "places": {
  "portee": "programme",
  "session": 2026,
  "toute_ecole": false,
  "voies": [
   {
    "colonne": "principale",
    "voie": "Concours propre",
    "nombre": 60,
    "debut_programme": 0,
    "entree_bac_plus": 0,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_2e_annee",
    "voie": null,
    "nombre": 60,
    "debut_programme": 0,
    "entree_bac_plus": 1,
    "role": null,
    "internationale": false,
    "campus": null
   },
   {
    "colonne": "ast_3e_annee",
    "voie": null,
    "nombre": 50,
    "debut_programme": 0,
    "entree_bac_plus": 2,
    "role": null,
    "internationale": false,
    "campus": null
   }
  ]
 },
 "devenir": null
}
```
Phrases d'aujourd'hui :
- On y entre après le bac, pour 3 ans ; on en sort à bac+3.
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP40727).
- Prix : 25 200 euros pour les 3 ans (selon l'Onisep, tarif 2026), soit environ 8 400 euros par an en moyenne (le total divisé par 3).
- Places offertes en 2026 (ministère) : Concours propre : 60 places ; admission sur titres (concours propre de l'école) : 60 places en 2e année du programme (entrée après un bac+1), 50 en 3e année du programme (entrée après un bac+2). Claire ne connaît ni les épreuves ni les dates (voir l'école).
