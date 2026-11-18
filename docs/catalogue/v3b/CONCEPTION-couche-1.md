# V3b, couche 1 : diplômes visés et à grade des écoles privées, conception (18/11/2026)

Ordre 2026-11-16-1340, cadrage arrêté par Matteo (messages 15662 à 15686, relayés par Jarvis le 18/11). Claudette 2.
**Conception seulement** : rien n'est construit, la base et le moteur n'ont pas été touchés. Gratuit, sources ouvertes,
aucun site d'école lu. Part de `main` (6f0c6b1a). Règle 13 : chaque chiffre cite sa mesure.

- Mesures : `MESURES-cadrage.md` (sections 1 à 7) et, pour cette conception, `mesures/m7_perimetre_couche1.py` (sortie
  `m7_perimetre_couche1.json`, détail par action `m7_detail.json`), `RELECTURE-doublons-couche1.md`.
- Base mesurée : celle du train 1 servie en prod, fichier `0cf2d76283bc` (`_orientai-ref/train1-2026-11-17-d`), lue en
  immuable. Sonde du moteur sur une **copie en mémoire vive** (`/dev/shm`), jamais sur la base servie.
- Test d'accès « avant » : `acces/spec_couche1.json`, sortie `acces/acces_avant.json`.
- Les 10 questions, figées avant la construction : `banc/banc_couche1.json`.

## 1. Ce que fait la couche 1, en deux gestes

La mesure change la forme du lot : **la moitié du périmètre est déjà en base**, par Parcoursup, sans sa valeur.
Le bachelor de l'ESSEC est la fiche `psup:26156` (concours Sésame, 290 places en 2025, taux d'accès 12 %). Elle ne dit
ni ce que vaut le diplôme, ni son prix : « Coût : non disponible (aucune formation Onisep de ce lieu ne correspond à cet
intitulé) ». Même raison pour 223 des 276 fiches « École de commerce, recrutement post-bac » de la base.

1. **Enrichir** les fiches Parcoursup des écoles (bachelors et programmes post-bac) : ce que vaut le diplôme, prix,
   places 2026 par porte d'entrée, emploi et salaire quand InserSup les publie.
2. **Créer** une fiche pour ce que Parcoursup ne porte pas : les entrées en cours d'études (programme grande école après
   prépa, admissions après un bac+2 ou un bac+3) et les quelques écoles post-bac absentes de Parcoursup.

## 2. Périmètre exact compté

Source de départ : Onisep Idéo-Actions (une ligne = une formation dans un lieu), familles « école de commerce » (visé
bac+3 et bac+4/5), « école spécialisée, diplôme visé », « école spécialisée, grade de licence » et « grade de master ».
La reconnaissance se lit au **RNCP** (export du 17/11), jamais à l'étiquette Onisep (cadrage, point 2 ; B500).

| Étape | Actions | Ce que c'est |
|---|---|---|
| Départ | **467** | commerce 284, visé 76, grade de licence 75, grade de master 32 (le « environ 470 » du cadrage) |
| Sort a : établissement public hors école de commerce, diplôme non visé | 99 | lycées des CPES, PSL, Mines-Télécom, ENS, INSA : grades d'établissements publics, autre question. Restent les écoles de commerce publiques (EM Strasbourg, IMT-BS, cadrage « écoles de commerce comprises ») et les visés publics (CentraleSupélec, UTC, ITEEM, EUR arts et humanités) |
| Sort b : aucun code RNCP | 22 | Kedge 8, IPAG 5, SKEMA 3, Éklore 2... reconnaissance non lisible au RNCP (B520) |
| Sort c : fiche RNCP échue | 4 | EMLV, Audencia SciencesCom, École de design Nantes, ESILV |
| **Retenues** | **342** | **191 diplômes RNCP distincts, 185 lieux ; 338 actions Onisep** (erratum du 18/11, B524 : 4 actions sont listées à deux lieux) |

Les 342 lignes (une par action et par lieu ; « actions » ci-dessous compte ces lignes, donc 4 lieux partenaires deux fois : ESRA Nice et EUR de Cannes pour deux diplômes, NEOMA et École Fauchon, SKEMA et ITEEM ; une action à deux lieux n'a jamais deux fiches, `RELECTURE-tables-couche1.md`, section 1) : commerce 266, visé spécialisé 72, grade de master 3, grade de licence 1. Types RNCP : visé 138, visé grade de
master 123, visé grade de licence 74, grade de master 4, grade de licence 3. Entrée : après le bac 198, bac+2 39,
bac+3 102, bac+1 1, bac+4 2. Les écoles d'ingénieurs n'y sont pas (lot « après prépa » de Claudette 1).

## 3. Doublons avec la base : règle mesurée

Classe de chaque action contre la base servie (même UAI) :

| Classe | Actions | Geste |
|---|---|---|
| D1 : après le bac, une fiche Parcoursup du même lieu et du même niveau | 101 | enrichir, après relecture |
| D2 : après le bac, plusieurs candidates | 72 | enrichir les fiches retenues à la relecture |
| N1 : après le bac, lieu en base, aucune fiche du même niveau | 6 | créer, après relecture |
| N2 : après le bac, lieu absent de la base | 19 | créer, après relecture (7 ont un nom d'établissement proche sur Parcoursup sous un autre UAI : TBS, IDRAC, ISIT, deux EGC, Fauchon, ITEEM) |
| N3 : entrée en cours d'études | 144 | créer : Parcoursup ne recrute pas à ce niveau, et aucune n'a de fiche MonMaster au même lieu (0 sur 144, mesure du 18/11) |

Relecture de 20 actions D1 et D2 tirées au hasard (`RELECTURE-doublons-couche1.md`) : 12 justes par le nom, **7
seulement « probables »** (la fiche Parcoursup ne nomme pas le programme), 1 juste mais en conflit (Excelia Orléans :
la fiche 32466 est aussi la seule candidate d'un autre diplôme du lieu). Un premier tirage avait montré deux faux
rattachements à Orléans et à Tours, par le lieu et le niveau seuls. 4 actions sur 20 couvrent plusieurs vœux du même
diplôme. Et **16 couples (lieu, niveau) portent plusieurs diplômes** (38 actions, 45 fiches Parcoursup) : au même lieu, les deux
fiches Sésame de l'ESSEC (`psup:26156`, 290 places ; `psup:26157`, 180 places) ont le même intitulé, la même filière
et la même banque ; l'Onisep y a deux diplômes post-bac de 4 ans (Global BBA, RNCP40810, et le diplôme avec
CentraleSupélec, RNCP38068).

**Règle** : proposition automatique (lieu, niveau, mots de l'intitulé), puis **table relue ligne à ligne**
(`data/reference/v3b_rattachements.csv`, une ligne par action, fiches retenues ou « aucune », motif, relecteur) pour les
198 actions post-bac. Un « probable » sans nom n'est rattaché que si aucun autre diplôme du lieu et du niveau ne le réclame. Un couple que les jeux ouverts ne départagent pas reste **non rattaché** (raison écrite), sauf si
la fiche publique Parcoursup, déjà relevée par OrientAI pour d'autres chiffres (source S2 de la base), nomme le
programme. Une fiche Parcoursup ne reçoit jamais deux diplômes ; une fiche neuve ne double jamais une fiche enrichie
(même lieu, même diplôme, même entrée). Les deux sont des contrôles bloquants (section 8).

Cas d'un couple non départagé dont **tous les diplômes candidats ont le même type** (10 des 16 couples, dont l'ESSEC :
Global BBA et diplôme avec CentraleSupélec, tous deux visés grade de licence) : la valeur du diplôme est posée sur les
fiches, puisqu'elle est vraie quel que soit le diplôme ; le prix, les places et l'emploi ne le sont pas tant que le
rattachement n'est pas levé.

## 4. Déjà fait ailleurs ?

**Sources officielles** (`MESURES-cadrage.md`, section 3) :

| Source | Pris ? | Pourquoi |
|---|---|---|
| RNCP, export ouvert (France compétences) | **pris** | seule source ouverte qui porte le type exact (visé, grade) et la date de fin pour chaque diplôme ; lien Onisep vers RNCP juste sur 182 actions tirées sur 182 |
| Onisep Idéo-Actions | **pris** | lieu, durée, niveau de sortie, prix ; jamais pour la reconnaissance (sous-déclare le grade, B500) |
| Places 2026 du ministère (PDF du 20/02/2026) | **pris, ligne par ligne relue** | seule source des places par porte d'entrée ; sans identifiant de diplôme (B508) |
| InserSup | **pris** | emploi et salaire des visés et grades (123 des 204 INF du BO n° 28 y sont, 59 avec un salaire) |
| BO n° 28 (arrêté du 25/06/2026) et n° 10 (arrêté du 12/02/2026) | **contrôle seulement** | dates de visa et de grade relues contre le RNCP : ESSEC Global BBA, visa et grade du 01/09/2025 au 31/08/2030, comme RNCP40810 ; EDC bachelor, jusqu'au 31/08/2027 des deux côtés. Non pris comme base : PDF sans tableau lisible, et la gestion seulement |
| BO spécial du 16/01/2025, annexes épreuves | **non pris** | 403 ; si Matteo les dépose, je mesure ce qu'elles ajoutent (épreuves), la conception n'en dépend pas |
| Arrêté CTI, EESPIG, CEFDG, data.gouv | non pris | ingénieurs hors lot ; pas de fichier ; rien à prendre |

**Mécanismes déjà dans le dépôt**, réutilisés :
- le coût Onisep des fiches Parcoursup (`src/collect/couts.py`, champ `cout.*`) : on lui donne le rattachement relu au
  lieu de son appariement par intitulé, qui échoue sur les noms génériques de Parcoursup ;
- l'insertion InserSup par nœud de diplôme d'établissement (vague 2, licences pro) : même mécanisme pour les visés ;
- les fiches hors plateformes nationales, espace `univ` (lot Dauphine, vague 2) : section 5 ;
- le filtre « grade de licence » de la recherche (D-R1-2, `GRADE_PAR_LIBELLE`) : il lit l'intitulé, pas une donnée de
  reconnaissance. Il reste tel quel : la liste des licences ne change pas, et les diplômes d'école de même valeur
  viennent dans un bloc à part (décision D4 de Matteo, sections 6 et 9).

## 5. Espace et type de fiche, et la sonde

**Choix** : les fiches neuves vont dans l'espace `univ`, nature `ecole` (conception V2, choix 2 A : un espace commun,
un attribut `nature` qui choisit libellés et raisons). Identifiant `univ:e` + 10 caractères tirés de
`action Onisep|RNCP`, déterministe. Type `autre`, libellé de type « École de commerce, admission après le bac / après une
prépa ou un bac+2 / après un bac+3 », ou « École spécialisée, diplôme visé » (ou « à grade »). Attribut `annee` = la porte d'entrée
(`L1`, `L3`, `M1`, `M2`). Les enrichissements de fiches Parcoursup ne créent aucun espace : des champs neufs.

**Ce que l'espace `univ` fait déjà, relevé dans le code de `main`** (`src/v2/outils.py`, `src/api/fiches.py`) :
- recherche : ses fiches ne sont jointes qu'aux années `L2`, `L3` (`chercher_formations`), `M1`, `M2`
  (`chercher_masters`) et `LP` ; **un filtre `statut: prive` les écarte toutes** (« les fiches du site sont publiques ») ;
- libellé de source : « lues sur le site d'une université » sauf nature `sise` ;
- panneau du site (`GET /v2/fiches`) : `plateforme: universite`, et chaque rubrique absente, **coût compris**, dit
  « non publié : formation propre à l'université, hors Parcoursup et MonMaster » ;
- harnais du test d'accès : `MOTIF_ID` ne reconnaît que `psup`, `psup_app`, `mm` ; une fiche `univ` rendue ne compte
  jamais (B512).

**Sonde du 18/11** (`sonde.py` dans mon brouillon, copie en `/dev/shm`) : une fiche `univ:eSONDE00001` « Programme
Grande École de l'ESSCA » (Bordeaux, privé, nature `ecole_reconnue` dans la sonde ; nommée `ecole` dans la conception, « reconnue » étant un mot interdit) et un champ neuf « Ce que vaut le diplôme » posé
aussi sur `psup:26156`. Résultats :

| Appel | Résultat |
|---|---|
| `trouver_formation` « ESSCA Bordeaux », « programme grande école ESSCA » | **trouvée** (score 1.0) |
| `chercher_formations` « grande école », privé ; « école de commerce », Bordeaux ; éco-gestion, Bordeaux, privé | **jamais rendue** (années, filtre privé) |
| `lire_fiche` de la fiche neuve | en-tête juste ; le champ neuf sort en détail ; en mode court, seulement « 1 autre chiffre » |
| `lire_fiche` de `psup:26156`, mode court | le champ neuf n'est pas dans l'essentiel (`ESSENTIEL`) |
| `comparer` ESSEC et fiche neuve | places et taux d'accès « sans objet pour cette formation » |
| route du panneau | `plateforme: universite`, six absences « formation propre à l'université », coût compris |
| champ neuf, sa « Définition » | une seule par champ : la phrase par fiche doit vivre dans la valeur, pas dans la définition |

**Conséquence** : réutiliser `univ` est juste pour l'identité (désignation, mémoire de l'élève, route des fiches, motif
d'identifiant), mais il faut changer, avec un levier de sabotage chacun : la jointure de recherche pour la nature `ecole`
(porte `L1` comprise, filtre privé respecté, libellé « selon l'Onisep et le RNCP »), l'essentiel de `lire_fiche`
(reconnaissance, prix, places par porte), la raison des absences et la plateforme au panneau, le motif du harnais, et
les deux blocs « même valeur qu'une licence » et « même valeur qu'un master » des recherches (D4).
`src_v2_sha` et l'empreinte du moteur bougent.

## 6. Texte exact rendu, cinq cas réels

Texte de `lire_fiche` en mode court, ce que le modèle lit. Les phrases du « ce que vaut le diplôme » sont celles de la
fiche type validée par Matteo ; le mot officiel et la date de fin du visa suivent, marqués « à ne donner que si l'élève le demande » (date lue au RNCP, décision D2 de Matteo). Les chiffres
viennent des mesures citées ; les `univ:e…` sont calculés à la construction.

**Cas 1, bachelor de l'ESSEC** (enrichi, `psup:26156` ; rattachement levé le 18/11 : 26156 et 26157 sont les deux voies du Global BBA, catalogue Parcoursup 2026 et InserSup ; le diplôme avec CentraleSupélec a sa fiche `psup:40511`, `RELECTURE-tables-couche1.md`)
```
[fiche psup:26156] Formation des écoles de commerce et de management | ESSEC Business School | Cergy (Val-d'oise) | Privé | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/...g_ta_cod=26156...
- Diplôme préparé : bachelor en sciences du management, diplôme d'études supérieures de management international (Global BBA) (Onisep, S1).
- On y entre après le bac, pour 4 ans (Onisep, S1).
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en master, à l'université comme en école (RNCP40810, S2). Mot officiel et date, à ne donner que si l'élève le demande : diplôme visé, conférant le grade de licence, visa et grade accordés jusqu'au 31 août 2030.
- Prix : 72 253 euros pour les 4 ans (selon l'Onisep, tarif 2026, S1), soit environ 18 000 euros par an en moyenne (calcul de Claire : le total divisé par 4).
- Places de la session 2026 par porte d'entrée, pour ce programme (document du ministère du 20/02/2026, qui ne précise pas le campus, S3) : après le bac, concours Sésame, 620 places ; candidats internationaux, 265 places ; admission sur titres, 10 places. Claire ne connaît ni les épreuves ni les dates : elles sont publiées par la banque Sésame ou par l'école.
- Places : 290 places pour ce vœu Parcoursup (session 2025, S4) ; Taux d'accès : 12 % (session 2025, S4).
- Que deviennent les diplômés, 12 mois après (InserSup, promotion 2024, 596 diplômés, S5) : 64 % continuent leurs études en France ; 8 % ont un emploi salarié en France ; 28 % sont dans une autre situation que la source ne détaille pas (par exemple un emploi à l'étranger ou à son compte, ou une recherche d'emploi). Salaire : non publié pour ce diplôme.
```

**Cas 2, programme grande école de l'ESSEC, après prépa** (fiche neuve, classe N3, RNCP41200)
```
[fiche univ:e…] Programme grande école de l'ESSEC, entrée après une prépa ou un bac+2 | ESSEC Business School | Cergy (Val-d'Oise) | Privé | hors Parcoursup
- On y entre après une classe prépa ou un bac+2, pour 3 ans ; on en sort à bac+5 (Onisep, S1).
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'un master (RNCP41200, S2). Mot officiel et date, à ne donner que si l'élève le demande : diplôme visé, conférant le grade de master, jusqu'au 31 août 2030.
- Prix : 66 940 euros pour les 3 ans (selon l'Onisep, tarif 2026, S1), soit environ 22 000 euros par an en moyenne.
- Places de la session 2026 par porte d'entrée (document du ministère du 20/02/2026, S3) : après une prépa, banque BCE, 445 places ; admission sur titres en 2e année : AST France 175, AST International 355, One Year Intensive Track 15. Claire ne connaît ni les épreuves ni les dates : elles sont publiées par la banque BCE ou par l'école.
- Que deviennent les diplômés, 12 mois après (InserSup, promotion 2024, 867 diplômés, S5) : 56 % ont un emploi salarié en France ; 6 % continuent leurs études en France ; 38 % sont dans une autre situation que la source ne détaille pas (par exemple un emploi à l'étranger ou à son compte, ou une recherche d'emploi). Salaire net mensuel médian de ceux qui ont un emploi salarié en France : 3 450 euros (promotion 2022, la plus récente publiée).
```

**Cas 3, Strate, Sèvres** (enrichi, `psup:26224`, RNCP38670, diplôme visé sans grade)
```
[fiche psup:26224] Formation des écoles supérieure d'art Bac + 5 - Designer | Strate - Ecole de design | Sèvres (Hauts-de-Seine) | Privé | formation sélective | ...
- Diplôme préparé : designer industriel (Onisep, S1).
- On y entre après le bac, pour 5 ans (Onisep, S1).
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des études à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (RNCP38670, S2 ; Code de l'éducation, D. 613-38 à D. 613-45). Mot officiel et date, à ne donner que si l'élève le demande : diplôme visé, sans grade, jusqu'au 31 août 2028.   [D3, Matteo 15702]
- Prix : 54 760 euros pour les 5 ans (selon l'Onisep, tarif 2025, S1), soit environ 11 000 euros par an en moyenne.
- Places de la session 2026 par porte d'entrée (document du ministère du 20/02/2026, S3) : après le bac, concours propre, 150 places à Sèvres ; candidats internationaux, 15 ; admission sur titres : 30 en 2e année, 30 en 3e, 30 en 4e. Claire ne connaît ni les épreuves ni les dates : elles sont publiées par l'école.
- Places : 135 places pour ce vœu Parcoursup (session 2025) ; Taux d'accès : 63 % (session 2025).
- Que deviennent les diplômés, 12 mois après (InserSup, Strate Sèvres, promotion 2024, 109 diplômés, S5) : 26 % ont un emploi salarié en France ; 9 % continuent leurs études en France ; 65 % sont dans une autre situation que la source ne détaille pas. La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel. Salaire net mensuel médian de ceux qui ont un emploi salarié en France : 2 380 euros (promotion 2022, la plus récente publiée).
```

**Cas 4, un visé sans grade en commerce : EST Troyes, management du tourisme** (enrichi, `psup:29429`, RNCP41049)
```
[fiche psup:29429] Formation des écoles de commerce et de management Bac + 3 - Bachelor Management du Tourisme (BMT) | École Supérieure de Tourisme - Troyes (Y SCHOOLS) | Troyes (Aube) | Privé | formation sélective | ...
- Diplôme préparé : diplôme en management du tourisme (Onisep, S1).
- On y entre après le bac, pour 3 ans (Onisep, S1).
- Ce que vaut le diplôme : il est contrôlé par l'État, au niveau bac+3, mais il n'a pas la valeur d'une licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide (RNCP41049, S2 ; Code de l'éducation, D. 613-38 à D. 613-45). Mot officiel et date, à ne donner que si l'élève le demande : diplôme visé, sans grade, jusqu'au 31 août 2030.   [D3, Matteo 15702]
- Prix : 25 000 euros pour les 3 ans (selon l'Onisep, tarif 2026, S1), soit environ 8 300 euros par an en moyenne.
- Places de la session 2026 par porte d'entrée (document du ministère du 20/02/2026, S3) : après le bac, concours propre, 60 places ; candidats internationaux, 10 ; admission sur titres en 2e année : 30 (France), 15 (international). Claire ne connaît ni les épreuves ni les dates : elles sont publiées par l'école.
- Places : 35 places pour ce vœu Parcoursup (session 2025) ; Taux d'accès : 67 % (session 2025).
- Que deviennent les diplômés, 12 mois après (InserSup, promotion 2024, 37 diplômés, S5) : 46 % ont un emploi salarié en France ; 35 % continuent leurs études en France ; 19 % sont dans une autre situation que la source ne détaille pas. Salaire : non publié pour ce diplôme.
```
Aujourd'hui la même fiche dit « Frais de scolarité par an : 8000 euros », lu dans « 8000 euros par an en 1re et 2e
années, 9000 euros en 3e année » : un « par an » partiel rendu comme annuel (B510, 35 fiches de la base par motif).

**Cas 5, diplôme délivré par un autre organisme, visa qui finit avant la fin d'un cursus commencé en 2027** : Sports Management School
Paris, « bachelor en management (EDC) » (fiche neuve, N2, RNCP39442, visé grade de licence jusqu'au 31/08/2027 au RNCP
comme au BO n° 28 ; certificateur : EDC Paris Business School)
```
[fiche univ:e…] Bachelor en management (EDC), préparé à Sports Management School | Sports Management School | Paris | Privé | hors Parcoursup
- On y entre après le bac, pour 3 ans (Onisep, S1).
- Le diplôme est délivré par EDC Paris Business School ; la formation a lieu à Sports Management School (Onisep et RNCP39442, S1, S2).
- Ce que vaut le diplôme : il est contrôlé par l'État et il a la même valeur qu'une licence (RNCP39442, S2). Mot officiel et date, à ne donner que si l'élève le demande : diplôme visé, conférant le grade de licence, visa et grade accordés jusqu'au 31 août 2027.   [décision D2 : aucune alerte]
- Prix : 29 700 euros pour les 3 ans (selon l'Onisep, tarif 2026, S1), soit environ 9 900 euros par an en moyenne.
- Places : le document du ministère publie les places d'EDC Paris Business School pour ce diplôme, sans dire combien sont ouvertes à Sports Management School ; Claire ne les connaît pas pour ce lieu.   [décision D5]
```

**Dans les recherches**, une fiche neuve sort dans le bloc propre à sa nature, après les fiches nationales :
```
Formations d'écoles hors Parcoursup qui passent les mêmes filtres : 2 (source : Onisep et RNCP ; à lire avec lire_fiche).
- [univ:e…] Programme grande école de l'ESSEC, entrée après une prépa ou un bac+2 | ESSEC Business School | Cergy | même valeur qu'un master
- [univ:e…] ...
```
**Blocs « même valeur qu'une licence » et « même valeur qu'un master »** (décision D4 de Matteo, 15706). Une recherche
de licences (filtre de types `licence`, ou intitulé demandé qui contient « licence ») rend, sous la liste des licences et
jamais mêlé à elle, un bloc des diplômes d'école qui ont la valeur d'une licence et passent les mêmes filtres, avec le
prix sur chaque ligne :
```
Formations d'écoles de même valeur qu'une licence qui passent les mêmes filtres : 1 (ce ne sont pas des licences : diplômes d'école contrôlés par l'État ; source RNCP et Onisep ; à lire avec lire_fiche).
- [psup:26156] Bachelor de l'ESSEC (Global BBA), après le bac, 4 ans | ESSEC Business School | Cergy | prix : environ 18 000 euros par an en moyenne
```
Sans rattachement levé, la ligne garde la valeur du diplôme et dit « prix : à lire sur la fiche » (section 3). Même
logique pour une recherche de masters (`chercher_masters`), **avec une condition mesurée** : sur 127 actions à valeur de
master, 31 ne s'ouvrent qu'après le bac et 31 après une prépa ou un bac+2 ; les montrer sous une recherche de master
enverrait un étudiant de L3 vers une porte qu'il ne peut pas prendre. Le bloc master ne rend que les portes d'entrée à
bac+3 ou bac+4 (64 actions) :
```
Formations d'écoles de même valeur qu'un master, accessibles après un bac+3 ou un bac+4, qui passent les mêmes filtres : 1 (ce ne sont pas des masters ; source RNCP et Onisep ; à lire avec lire_fiche).
- [univ:e…] Diplôme finance de l'ESSEC, entrée après un bac+3, 2 ans | ESSEC Business School | Cergy | prix : entre 30 140 et 43 830 euros pour le cursus, selon le parcours
```
Règles des deux blocs : seuls les diplômes à grade (visé grade de licence ou grade de licence ; visé grade de master ou
grade de master) y entrent, jamais un visé sans grade ni un titre RNCP ; un filtre propre aux plateformes nationales
(secteur MonMaster, capacité, taux d'accès, tri sur un chiffre national) écarte le bloc et le dit ; un intitulé demandé se
compare, sans le mot « licence » ou « master », au nom du diplôme et aux mots de discipline de la fiche (B72) ; le bloc
n'entre pas dans le bornage d'ensemble des formations nationales ; aucun bloc quand aucun diplôme d'école ne passe les
filtres.

Une fiche enrichie garde sa ligne de recherche ; s'y ajoute « même valeur qu'une licence » ou « contrôlé par l'État »,
et le bornage d'ensemble (`_bornes_ensemble`) gagne le prix moyen par an et le salaire médian à 12 mois, avec sa promotion (Q3, Q10).

**La ligne « Que deviennent les diplômés »** (forme validée par Matteo, 15704 ; retour de Jarvis du 18/11 : « 23,36 % en emploi salarié en France » se
lit « 23 % trouvent un emploi »). Mesure `mesures/m8_insersup_lisibilite.py`, sur l'export InserSup du 18/11 des
diplômes visés et à grade d'écoles (2 864 lignes, 700 couples établissement et diplôme), et la note méthodologique du
jeu, lue en entier :
- le taux porte sur les seuls **sortants** : les diplômés qui ne poursuivent pas d'études, repérées dans des fichiers
  français seulement (Sise, Sifa, BPBac, DSN des apprentis). Il ne compte ni l'emploi à l'étranger (mesuré seulement par
  l'enquête des universités), ni l'emploi à son compte (taux à part). Les études à l'étranger tombent, par
  construction, parmi les sortants (inférence de la liste des fichiers, la note ne l'écrit pas) ;
- sur 339 diplômes publiables (dernière promotion avec un taux), la part qui poursuit ses études a pour médiane 15 % et
  dépasse 50 % pour 87 diplômes (26 %), surtout les bac+3 (médiane 61 à 63 %) ; la part en « autre situation » a pour
  médiane 32 % et atteint 50 % pour 62 diplômes (18 %). Le taux brut dépasse la part réelle des diplômés en emploi
  salarié en France de 8,6 points en médiane, jusqu'à 52 ;
- le taux d'emploi non salarié vaut 0,0 pour 519 lignes des promotions 2023 et suivantes contre 28 positives (320 contre
  528 avant 2023) : la base des non-salariés s'arrête à 2023 (description du jeu). Il n'est jamais affiché pour ces
  promotions ;
- le salaire médian à 12 mois n'est publié que jusqu'à la promotion 2022 (145 couples) : il se dit avec sa promotion ;
- la forme retenue est celle que le ministère expose lui-même sur Parcoursup (note méthodologique) : trois parts qui
  font 100 % des diplômés, emploi salarié en France, poursuite d'études, autre situation ; pourcentages entiers ; jamais
  le taux brut seul. Quand l'autre situation atteint 50 %, la ligne ajoute « la source ne suit pas plus de la moitié des
  diplômés : ces chiffres disent peu de leur emploi réel ». Sous 20 diplômés, InserSup ne publie pas de taux (361
  couples sur 700) : rien n'est dit ;
- rattachement : 139 des 342 actions ont au moins une ligne InserSup plausible au même UAI et au même niveau (approché,
  non relu). L'ESSEC n'en fait pas partie (UAI 0951214D dans InserSup, 0951266K à l'Onisep) : la table relue du
  rattachement porte aussi la ligne InserSup (B504).

## 7. Test d'accès (gratuit, hors ligne, cases rouges bloquantes)

Joué AVANT sur la base du train 1, 23 cas tirés des 10 questions et de la décision D4 (`acces/acces_avant.json`). Témoins tirés de la base :
ESSEC `psup:26156`, Strate `psup:26224`, prépa ECG `psup:31267`, BTS MCO `psup:10032`.

| Type | Outil | Formulation d'élève | Avant | Attendu après |
|---|---|---|---|---|
| bachelor d'école | trouver_formation | « bachelor ESSEC » | **ROUGE** (intitulé Parcoursup sans « bachelor ») | VERT : nom Onisep et RNCP versés dans l'enrichissement de recherche |
| bachelor d'école | trouver_formation | « Global BBA ESSEC » | VERT (Audencia, pas l'ESSEC) | VERT et ESSEC rendue |
| bachelor d'école | lire_fiche | « c'est quoi » | VERT, sans valeur ni prix | VERT et contient « Ce que vaut le diplôme » |
| bachelor d'école | chercher_formations | « ça vaut une licence » (types licence) | ROUGE | VERT dans le bloc « même valeur qu'une licence » (D4) |
| bloc licence (D4) | chercher_formations | « licence éco-gestion à Cergy » (types licence, éco-gestion, Cergy) ; « licence économie gestion Cergy » (intitulé) | ROUGE (5 et 4 licences, aucune école) | VERT : bloc avec l'ESSEC, licences inchangées |
| bloc licence (D4) | chercher_formations | témoin d'absence : « licence de maths à Clermont-Ferrand » | 7 licences | aucun bloc (aucun diplôme d'école ne passe les filtres) |
| bloc master (D4) | chercher_masters | « master finance dans le Val-d'Oise » | ROUGE (7 masters, aucune école) | VERT : bloc avec le diplôme finance de l'ESSEC, entrée bac+3 |
| bloc master (D4) | chercher_masters | témoin d'absence : « master de maths dans le Puy-de-Dôme » | 4 masters | aucun bloc |
| bachelor d'école | chercher_formations | « école de commerce », « bachelor » privé | VERT (21 fiches du type rendues) | VERT |
| bachelor d'école | metiers | « ça mène où » | pas encore relié | accepté (codes ROME du RNCP : couche suivante) |
| concours | trouver_formation | « concours Sésame » | **ROUGE** | VERT : banque d'épreuves versée dans l'enrichissement |
| programme grande école | trouver_formation | « programme grande école HEC », « PGE ESSEC » | **ROUGE** | VERT (fiches neuves) |
| programme grande école | chercher_formations | « grande école » | **ROUGE** | VERT (jointure `ecole`) |
| programme grande école | suites | « après une prépa ECG » | **ROUGE** (« pas encore relue ») | VERT, par le lot « après prépa » (section 11) |
| admission parallèle | suites | « après un BTS » | **ROUGE** | VERT ou accepté, à décider avec Claudette 1 (section 11) |
| admission parallèle | chercher_formations | « école de commerce » privé | **ROUGE** pour les fiches neuves | VERT (porte `L3`) |
| école de design visée | trouver_formation, chercher_formations, lire_fiche | « Strate », « design » privé | VERT (fiches Parcoursup) | VERT et valeur du diplôme |
| salaire | metiers | « école de commerce » (mention) | erreur (niveau et mention exigés) | hors outil : bornes de recherche (salaire médian) |

Ajouts au harnais avant le test « après » : motif d'identifiant `univ:`, et une vérification de texte (`doit_contenir`)
pour les cases « contient la valeur du diplôme », et son contraire (`ne_doit_pas_contenir`) pour les témoins d'absence du
bloc. Falsifiés : le test doit rougir si la jointure `ecole` est éteinte, et si le bloc sort sans diplôme d'école.

## 8. Contrôles, leviers, sources qui se taisent

| Contrôle (bloquant à la construction) | Levier de sabotage |
|---|---|
| T-V3B-RECO : toute valeur de diplôme vient d'un code RNCP présent dans l'export daté, de type visé ou grade, avec sa date de fin | `reco_sans_rncp` |
| T-V3B-ECHEANCE (D2) : chaque valeur de diplôme porte sa date de fin en base ; dans la sortie des outils, la date n'apparaît que dans la partie « à ne donner que si l'élève le demande », jamais dans une autre ligne ni comme alerte | `echeance_affichee` |
| T-V3B-RATTACHE : rattachement seulement par la table relue ; une fiche Parcoursup reçoit au plus un diplôme | `rattache_par_lieu` |
| T-V3B-DOUBLON : aucune fiche neuve au même lieu, même diplôme, même porte qu'une fiche enrichie | `doublon_neuve` |
| T-V3B-MOTS : aucune sortie d'outil ne contient « reconnue par l'État », « école reconnue » | `mot_reconnue` |
| T-V3B-PRIX : moyenne = total de la source / durée, arrondie ; un « par an » plus grand que le total, ou un total qui ne se lit pas, est écarté, jamais corrigé ; un « par an » partiel n'est jamais rendu comme annuel | `prix_incoherent_garde` |
| T-V3B-PLACES : chaque nombre de places cite sa ligne du PDF (annexe, page) et l'école de la ligne est l'école de la fiche | `places_autre_ecole` |
| T-V3B-TIERS : « délivré par X » seulement depuis une table relue (le SIREN donne 48 « non » et 9 « partenaire » sur 342, dont Ferrandi, Brassart, Strate, ISG : mêmes écoles ou mêmes groupes) | `tiers_par_siren` |
| T-V3B-EMPLOI : la ligne « que deviennent les diplômés » donne trois parts qui font 100 % des diplômés, jamais le taux brut seul ; aucun taux non salarié pour une promotion postérieure à la dernière base des non-salariés ; un salaire dit toujours sa promotion | `taux_brut_seul` |
| T-V3B-BLOC (D4) : la liste des licences (et des masters) est identique avant et après, le bloc est à part ; le bloc ne contient que des diplômes à grade du bon niveau, jamais un visé sans grade ni un titre RNCP ; le bloc master ne contient que des portes à bac+3 ou bac+4 ; chaque ligne porte le prix ou « à lire sur la fiche » | `bloc_melange`, `bloc_sans_grade`, `bloc_master_porte` |
| Témoin canonique : sans les tables de V3b, la base est celle d'avant à l'octet | (construction à blanc) |

**Quand une source se tait** :
- RNCP sans code, ou type ni visé ni grade : aucune valeur de diplôme posée ; l'action sort du lot (section 2) ;
- Onisep sans prix lisible : « Prix : non publié par l'Onisep pour ce lieu » ; une fourchette (46 actions sur 342) se
  dit « entre X et Y euros pour le cursus, selon le parcours », sans moyenne ;
- pas de ligne de places : « le ministère ne publie pas de places pour ce diplôme dans son document 2026 » ; une ligne
  d'une autre école n'est jamais prêtée (cas 5) ;
- InserSup muet : rien n'est dit de l'emploi (cadrage, point 6), la fiche garde sa raison d'absence ;
- les annexes d'épreuves n'arrivent pas : la phrase de renvoi vient du PDF des places lui-même (« Les candidats sont
  invités à se reporter aux communications des banques d'épreuves ou des écoles... »), aucune adresse web n'est écrite
  (le PDF n'en donne pas).

**Licence du PDF des places, établie le 18/11** (demande de Jarvis : page lue en entier, pas un résumé) :
- mentions légales du site, « Mentions légales », publiées le 01/07/2026
  (`https://www.enseignementsup-recherche.gouv.fr/fr/mentions-legales-46492`, lues dans le navigateur, le site refusant
  les lecteurs automatiques), rubrique Propriété intellectuelle : « Les données publiques détenues ou produites par le
  ministère non visés aux articles précédents sont mis à disposition par défaut selon les termes de la licence
  ouverte. » Les seules exceptions écrites sont les visuels crédités et les marques et logos ;
- pied de page de chaque page du site : « Sauf mention contraire, tous les contenus de ce site sont sous licence
  etalab-2.0 » (lien vers le texte de la Licence Ouverte) ;
- le PDF (texte des 52 pages et métadonnées) ne porte aucune mention de licence, de droits ou de reproduction : aucune
  mention contraire ;
- le fichier servi par le site (`/sites/default/files/2026-02/...--39467.pdf`) est la copie lue, sha256 identique
  (0a542fe190aa), vérifié le 18/11.
Déclarée `ouverte` (etalab-2.0) dans `src/collect/ecoles_v3b.py`, référence dans `licence_motif`, comme la source
`annexe_compat_licence_master_2026` de la base. Le moteur n'expose que les sources `ouverte`, `ouverte_info_publique`
et `accord_ecrit` (`LICENCES_EXPOSEES`) : déclarée `non_etablie`, la source aurait été filtrée sans bruit.

## 9. Décisions

Tranchées par Jarvis par délégation le 18/11 : **D1** oui, hors lot ; **D5** ne pas prêter les places, le dire ; **D6** ne
pas afficher l'emploi du certificateur sur un lieu partenaire ; **D7** arrondi comme proposé ; **D8** une fiche par porte
d'entrée ; recouvrement (section 11) comme proposé.

Tranchée par Matteo (15698, 18/11) : **D2, option C, aucune alerte**, ni avant la fin des études ni avant la rentrée
d'entrée (« personne ne connaît ce genre de détail »). La date de fin reste en base et Claire la donne seulement si l'élève
la demande. Les 4 fiches RNCP déjà échues restent exclues (section 2).

Tranchée par Matteo (15702, 18/11) : **D3, option A**, la phrase complète des cas 3 et 4 (« il n'a pas la valeur d'une
licence. Pour entrer en master à l'université, il faut demander une validation de ses études : l'université examine le
dossier, parfois avec un entretien, et décide »), même forme au niveau bac+5 pour le master.

Tranchée par Matteo (15704, 18/11) : **forme de la ligne emploi, option A**, telle que proposée en section 6 : trois
parts entières qui font 100 % des diplômés, jamais le taux brut seul ; la phrase « la source ne suit pas assez de
diplômés » quand l'autre situation atteint la moitié ; salaire médian toujours avec sa promotion ; taux non salarié jamais
affiché pour les promotions 2023 et suivantes (celles que la base des non-salariés, arrêtée en 2023, ne couvre pas à 12
mois : 519 zéros contre 28 valeurs positives, `m8`).

Tranchée par Matteo (15706, 18/11) : **D4, option B**, contre la proposition de Jarvis et la mienne : un diplôme d'école
qui a la valeur d'une licence sort dans une recherche « licence », dans un bloc séparé sous les licences, avec son prix,
jamais mêlé. Motif : donner toutes les informations à l'élève, ni le diriger ni le protéger. Même logique pour les
masters, avec la porte d'entrée à bac+3 ou bac+4 (section 6).

Tranchée par Matteo (15709, 18/11) : **D9, option A**, banc des 10 questions en deux passages (avant, après), plafond
3,50 USD au total ; 1,75 USD pour le passage « avant » (Jarvis). Passage « avant » joué le 18/11 : 0,553 USD facturés,
`results/multiversion/2026-11-18_v3b_avant/` (`REGLE.md`, `LECTURE.md`).

Tranchée par Matteo (15724, 18/11) : **B523, option A** (question née des tables relues) : quand InserSup ne publie
l'emploi qu'à l'UAI de l'école certificatrice du même réseau, il s'affiche avec la mention « chiffres de l'école, tous
campus confondus » ; un diplôme délivré par une autre école reste sans emploi affiché (D6).

Toutes les décisions sont tranchées.

| | Question | Mesure | Ma proposition |
|---|---|---|---|
| D1 | Les 99 diplômes à grade d'établissements publics hors écoles de commerce (CPES, PSL, écoles publiques) restent hors du lot ? | section 2 | oui, hors lot |
| D2 | Quand prévenir que la reconnaissance s'arrête ? La règle « avant la fin des études » touchait **236 fiches sur 342** (69 %), dont le bachelor de l'ESSEC ; « avant la rentrée d'entrée », 103 | `m7` | **tranchée par Matteo (15698) : aucune alerte** ; date en base, dite seulement sur demande |
| D3 | Phrase d'un visé sans grade (138 actions) | cas 3 et 4 ; Code de l'éducation lu en entier : L. 612-6, D. 612-33 à D. 612-36-2-1, R. 613-32 à R. 613-37, D. 613-38 à D. 613-50 | **tranchée par Matteo (15702) : option A, cette phrase** : « contrôlé par l'État, au niveau bac+N, mais il n'a pas la valeur d'une licence (d'un master). Pour entrer en master (reprendre des études) à l'université, il faut demander une validation de ses études : l'université examine le dossier, parfois avec un entretien, et décide. » Ce que les textes permettent : la validation des études ouvre l'accès « aux différents niveaux » des formations post-bac (D. 613-38, D. 613-39), sur dossier examiné par une commission, entretien possible, décision du président (D. 613-44, D. 613-45). Ce qu'ils ne permettent pas : dire qu'un visé bac+3 « sanctionne le premier cycle » au sens de L. 612-6 (non défini dans les textes lus). Autre fait sourcé, utile à Q9 : se voir proposer une inscription en master après plusieurs refus, sur demande (L. 612-6, 3e alinéa), est réservé aux titulaires de la **licence nationale** ; un bachelor ne l'ouvre pas, même avec le grade |
| D4 | Les bachelors qui ont la valeur d'une licence sortent-ils dans une recherche « licence » ? | test d'accès ; `m7` (127 actions à valeur de master, dont 64 à porte bac+3 ou bac+4) | **tranchée par Matteo (15706) : option B**, bloc séparé avec le prix ; au master, portes bac+3 et bac+4 seulement |
| D5 | Places d'un diplôme délivré par une autre école (EDC à Sports Management School) | cas 5 | ne pas les prêter, le dire |
| D6 | Emploi InserSup du certificateur sur un lieu partenaire | cas 5 | ne pas l'afficher (portée non établie) |
| D7 | Arrondi de la moyenne par an | fiche type « environ 18 000 » | au millier au-dessus de 10 000 euros, à la centaine en dessous |
| D8 | Une fiche par porte d'entrée pour un même diplôme (programme post-bac sur Parcoursup et entrée en cours d'études en fiche neuve, ex. EM Normandie, EMLV) | section 3 | oui, comme l'Onisep : l'élève cherche par où il entre |
| D9 | Banc des 10 questions : 2 passages (avant, après) | plan : 1,00 USD pour l'éclaireur de V3b | **tranchée par Matteo (15709) : option A**, 3,50 USD pour les deux ; avant joué le 18/11, 0,553 USD |

## 10. Plan de recette

1. **Avant la construction** : banc avant des 10 questions (sur go, D9), lu par Jarvis puis Matteo contre les attendus
   de `banc/banc_couche1.json` (aucun juge payant).
2. **Tables relues avant tout ajout** : rattachements (198 lignes), tiers, lignes de places (une par programme et par
   école, page du PDF citée). Une erreur trouvée : on cherche toutes ses sœurs et on ajoute le contrôle qui l'aurait
   vue.
3. **Construction** au premier plan, verrou `clairiere-lourd`, garde du disque (11 Go libres sur C: le 18/11 : une
   construction complète écrit environ 1 Go), base à blanc supprimée après son diff.
4. **Test d'accès après**, cases rouges bloquantes.
5. **Relecture indépendante de l'affichage** : un agent qui n'a pas construit lit 30 sorties de `lire_fiche` et des
   recherches tirées au hasard, contre la fiche type et les mots interdits.
6. **Revue de 20 fiches par Matteo au format message** (comme le train 1) : tirage stratifié, graine écrite (enrichies 8,
   neuves après prépa 5, neuves post-bac 2, visé sans grade 3, diplôme délivré par un autre organisme 2).
7. **Banc après** des 10 questions, sur go, même lecture.
8. Prod sur go de Matteo, base et moteur ensemble, QG mis à jour.

## 11. Recouvrements et effort

- **Claudette 1** (`OrientIA-wt-relecture`, PR #341 moteur, PR de base) : ses corrections changent le rendu de
  `comparer`, `suites` et de la ligne alternance. La couche 1 touche les mêmes endroits : `comparer` (prix et places par
  porte), `suites` (prépa ECG vers les programmes grande école, BTS vers les admissions en cours d'études) et
  l'alternance (« gratuit en apprentissage » des textes Onisep). Et la chaîne ECG vers les écoles est le pendant
  commerce du lot « après prépa ». **Arbitré par Jarvis le 18/11** : la couche 1 fournit les fiches et les places par
  banque, le lot « après prépa » de Claudette 1 câble la chaîne ECG vers les écoles ; ma construction partira de
  `main` après la fusion de #341.
- **Front** (`OrientAI_Platform`) : le panneau ne montre rien de neuf sans une rubrique « ce que vaut le diplôme », le
  prix moyen et les places par porte, ni un libellé de plateforme pour la nature `ecole`.
- **Prompt** : aucun changement prévu ; les règles de mots passent par la sortie des outils. Si le banc après montre
  « école reconnue par l'État » dans une réponse, la question du prompt se pose à ce moment-là, mesure en main.
- Effort, supposé : 6 à 8 jours (tables relues 2, construction et contrôles 2, moteur et sonde 2, recette 1 à 2).

## 12. Backlog ouvert

B509 à B525 dans `docs/couverture/BACKLOG.md`, section « V3b, couche 1 ».

## Limites connues après C3 (18/11/2026)

- **Bloc des écoles et filtre de types** : le bloc « Formations d'écoles hors Parcoursup » ne sort que sur une recherche
  sans `types`. Aucun type filtrable ne désigne une école de commerce ou d'art (énumérations de `outils.py`, lues le
  18/11), et en créer un ajouterait des caractères au catalogue (B473). Avec `types`, seuls les blocs D4 (licence,
  master) joignent des écoles. B535.
- **Mots d'élève absents des sources** : « stylisme », « styliste » et « écoresponsable » ne retrouvent pas leurs fiches
  (test d'accès « après », `acces/apres/`). B530.
- **Métiers d'une école** : `metiers` ne relie pas encore les fiches d'école (cas Q2 et Q10 du test d'accès) ; les métiers
  liés de l'Onisep ne servent qu'à la recherche. **Suites** après une prépa ECG ou un BTS : lot « après prépa » de
  Claudette 1 (arbitrage du 18/11).

## Ce que la couche 1 fournit au lot « après prépa » de Claudette 1 (suites ECG et BTS ; arbitrage de Jarvis du 18/11)

La couche 1 ne câble pas `suites`. Elle fournit, dans la base construite :
- les **fiches d'école** : `univ:e` + 10 caractères de sha1(`AF|UAI|RNCP|porte`) (`ecoles_v3b._neuve`), une par porte
  d'entrée. Porte `L3` = entrée après une prépa ou un bac+2 (cas ECG et BTS), `M1` après un bac+3, `M2` après un
  bac+4. La porte est lue dans le champ `ecole_porte` et dans `noeud.attributs_json` (`annee`, nature `ecole`). La clé
  `AF|UAI` est dans `ecole_cle` et `formation.identifiant_source` ;
- les **places 2026 par banque**, dans `ecole_places_2026` (JSON, une entrée par porte : `n` ligne du document, `page`,
  `colonne` : `prepa`, `principale`, `ast_1re_annee` à `ast_4e_annee`, `ast` ; `libelle` : nom de la banque ou de la
  voie ; `nombre` ; `role` : total, partie, égalité ; `campus` ; `toute_ecole` ; `non_communique`). La colonne `prepa`
  (annexe 2) porte les banques BCE et Ecricome Prépa : c'est le maillon « après une prépa ECG » ;
- les **fiches des concours** `concours:<clé>` (`bce`, `ecricome_prepa`, `ecricome_tremplin`, `passerelle`, `sesame`,
  `acces`, `egc`, `ecricome_bachelor`), avec la liste des lignes du document (`ecoles[].n`) et le total. C'est le moyen
  de relier une banque aux écoles qui recrutent par elle ;
- les **noms de recherche** (`alias_recherche_ecole`, `alias_recherche_concours`).

Ce qu'elle ne fournit pas : aucun lien `poursuite_possible` de la prépa ou du BTS vers l'école. Ce lien est à écrire
par le lot « après prépa », depuis ces clés. Les règles de la couche 1 (D4, D5, B523, total et parties) restent
celles de `rendu_v3b.py`.
