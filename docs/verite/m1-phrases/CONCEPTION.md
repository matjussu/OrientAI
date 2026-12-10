# M1 : les phrases que l'élève lira, à valider avant le code

Ordre 2026-12-03-1017 (Jarvis), Claudette 2. Décisions de Matteo du 03/12 : 16427 (les deux chiffres d'insertion
toujours ensemble, la même phrase sur la fiche et dans la conversation, exemple validé : « 59 % de ceux qui arrêtent
leurs études sont en emploi ; 7 sur 10 poursuivent »), 16429 (M1 après la trace), 16441 (Matteo valide les phrases
lui-même, avant le code). Point de départ : rapport du lot 3, `docs/verite/lot3-seances-01-12/RAPPORT.md`, section 8.

Aucun code modifié, aucun appel payant. État lu : moteur `main` 986e24e8 (`src_v2_sha` b7c935009469, celui de la prod),
base servie 06178b961537, site `main` 69214c0 (déploiement de production du 02/12 à 15:06Z, lu par
`gh api .../deployments` le 03/12).

## 0. Décisions de Matteo du 03/12 (après lecture, Telegram 16454 et 16456)

Relayées par Jarvis le 03/12 (même ordre). Matteo a tranché « A et A parfait » :
- **choix 1** : les phrases de M1 **remplacent** les trois parts de la décision 15782, partout ;
- **choix 10** : Claire reçoit la phrase et rédige elle-même ; on vérifie par la trace (B844) si elle la reprend ; le
  passage à « le code ajoute la phrase sous la réponse » ne se décidera que sur cette mesure ;
- **choix 2 à 9 et 11** : la première option de chaque ligne (section 7) est retenue ;
- **retouche 1**, cas « tout le monde poursuit » : « Tous les diplômés suivis poursuivent leurs études : il n'y a donc pas de taux d'emploi. » remplace « Pas de taux d'emploi : aucun des diplômés
  suivis n'avait arrêté ses études. » (première forme validée : « ... : pas encore de taux d'emploi. » ; « pas encore »
  promettait un chiffre qui ne viendra pas, corrigé par Jarvis le 03/12) ;
- **retouche 2**, cas « sous le seuil » : ajouter combien poursuivent (« ... ; N sur M poursuivent »), forme exacte
  à rédiger ici. **Non réalisable sur la source**, voir ci-dessous ; retirée par Jarvis le 03/12 : choix 12, la phrase
  validée sans retouche ;
- nuance notée, sans changement : la phrase dit « en emploi », la source mesure l'emploi salarié en France, et c'est la
  ligne de précision qui le dit.

**Deux faits de la source, mesurés après la décision** (`sous_seuil_et_promotions.py`, sortie
`sous_seuil_et_promotions.json`, 03/12, CSV brut InserSup du dossier moteur et base servie) :
1. **Sous le seuil, la source ne publie pas le nombre de poursuivants.** Sur les 6 540 lignes « ensemble » de
   diplômés sans taux d'emploi du CSV brut, `nb_poursuivants_12` vaut « nd » pour 6 508 et est vide pour 32 ; jamais un
   nombre. Dans la base servie, `effectif_poursuivants` est vide pour les 1 194 formations sous le seuil et les 13 où
   tout le monde poursuit. La retouche 2 ne peut donc pas écrire « N sur M poursuivent ». Le même motif dit le seuil :
   `exception_12` vaut « Moins de 20 sortants donc cumul de 2 promotions » ou « Moins de 20 sortants mais cumul de 2
   promotions impossible ». Le seuil de 20 est donc écrit dans la source elle-même, plus seulement constaté sur la base.
2. **Une ligne peut réunir deux promotions.** Quand une promotion a moins de 20 sortis, la source cumule deux
   promotions (même motif) : 3 208 formations ont une ligne de rang 1 à deux promotions (champ `promotion` « 2023,2024 »),
   dont **2 111 avec un taux publié**. C'est le cas de l'exemple « personne ne poursuit » (Tours, économie de
   l'entreprise : 28 sortis sur les promotions 2023 et 2024 réunies) et de l'exemple sous le seuil (EHESS : 13 sortis sur
   deux promotions). Ni les phrases proposées ni la fiche d'aujourd'hui ne le disent ; la conversation donne la promotion
   brute (« promotion 2023,2024 »). Tranché au choix 13 : la ligne du périmètre le dit.

**Supposé, non vérifié** : que le « 0 » sortant des 13 lignes « tout le monde poursuit » soit un vrai zéro et pas une
valeur masquée. La source écrit ce 0 comme un nombre, alors qu'elle masque les poursuivants par « nd », avec le motif
« Moins de 20 sortants ». La retouche 1 dit « Tous les diplômés suivis poursuivent » et repose sur ce zéro.

## 1. Déjà fait ailleurs ?

| Quoi | Où | Ce que ça couvre déjà | Ce qui manque |
|---|---|---|---|
| Décision 15782 du 18/11 : trois parts sur les diplômés suivis | `src/v2/outils.py`, `phrase_trois_parts` | La conversation dit « 18 % ont un emploi, 69 % continuent, 13 % autre » sur les 141 suivis | Le panneau ne l'a jamais repris ; 16427 la remplace (choix 1 de la section 7, tranché le 03/12) |
| Devenir des écoles en trois parts | site `src/lib/clairiere/ecole-b.ts`, `devenirEcole`, `tuileDevenir` | Seuils `SEUIL_AUTRE_PCT` 50, `SEUIL_AUTRE_DIT_PCT` 10, `SEUIL_PETIT_EFFECTIF` 50, texte « situation non détaillée » | Hors de ce lot (écoles privées, règle 15704) ; à aligner ou non : choix 7 |
| Portée « toutes spécialités confondues » | `src/v2/outils.py`, `_portee_insertion_master` (Matteo 11263) | Les masters, dans la conversation seulement | Le panneau ; les BUT et licences d'une ligne partagée entre sites (B542 proposait déjà « chiffre de l'université, tous sites confondus ») |
| Raison d'un taux absent | `src/v2/outils.py`, `_raison_sans_taux` (relecture V3b du 18/11) | « taux non publié par le ministère (13 diplômés sortis des études, moins de 20) » | Le panneau n'affiche alors que « 13 entrés dans la vie active » |
| « fiche » remplacé par « formation » face à l'élève | site PR #201, `69214c0`, en prod le 02/12 (Matteo 16308) | Badge « D'après les données officielles de N formations », panneau « FORMATIONS CONSULTÉES » | Le badge ne dit pas ce qu'il compte (C6, B371) |
| Phrases d'attente en table fermée | `src/v2/phrases.py`, B810 (Matteo 16277, 16294, 16302), en prod (sous `src_v2_sha`) | « Je lis 5 fiches » est devenu « Je regarde 5 formations de près » ; « 20 formations trouvées » | Rien pour C6 : déjà un nom par compteur (section 5) |
| Backlog voisin | `docs/couverture/BACKLOG.md` | B415 (taux d'emploi lu comme une part de tous les diplômés : même confusion que C9, côté conversation), B371 (ce que compte le badge), B542 (composante IUT), B582 (ordre et mots), B490 (pourcentages sur une poignée, fermé), B805, B793 | M1 les touche ; il ne les ferme pas tous (section 9) |

## 2. Insertion (C8, C9) : ce que l'élève lit aujourd'hui, et la phrase proposée

**La forme proposée a trois lignes, identiques mot pour mot sur la fiche et dans la sortie d'outil que lit Claire :**
1. **la phrase** : les deux chiffres ensemble, dans la forme de l'exemple de 16427 ;
2. **la précision** : les effectifs qui donnent ces deux chiffres, et ce que la source mesure (emploi salarié en France,
   un an après) ;
3. **le périmètre**, quand la ligne ne parle pas de cette seule formation.

Les deux chiffres n'ont pas le même dénominateur, et c'est voulu : le taux d'emploi se lit sur ceux qui ont arrêté leurs
études (c'est le taux officiel, celui du panneau), la poursuite sur tous les diplômés suivis. L'un en pourcentage, l'autre
« sur 10 », pour qu'on ne puisse pas les additionner ni les comparer comme deux pourcentages (59 % et 18 % chez Théo).

### C9, Théo, BUT informatique de Bourg-en-Bresse (`psup:2032`)

Ligne InserSup : Université Claude Bernard - Lyon 1, BUT INFORMATIQUE, promotion 2024 : 44 sortis des études, 97
poursuivants, taux d'emploi salarié en France à 12 mois 59,09 % (26 en emploi). Cette ligne est aussi celle du BUT de
Villeurbanne (`psup:8275`) : mesure de `cas_insertion.py`.

| Surface | Aujourd'hui | Proposé |
|---|---|---|
| Conversation (sortie de `lire_fiche`, rejouée le 03/12) | « Que deviennent les 141 diplômés suivis, 12 mois après : 18 % ont un emploi salarié en France ; 69 % continuent leurs études en France ; 13 % sont dans une autre situation que la source ne détaille pas » ; Claire a écrit « 141 diplômés suivis, 18 % » | les trois lignes ci-dessous |
| Fiche du site | trois tuiles : « 59 % en emploi 12 mois après », « 97 ont poursuivi leurs études », « 44 entrés dans la vie active » (`fiche.ts` l. 304 à 306), sans périmètre | les trois lignes ci-dessous |
| Carte | rien (places, candidats, taux d'accès : `cartes.ts`, `FAITS`) | rien |
| Badge | rien | rien |

> **59 % de ceux qui arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent.**
> Un an après le diplôme, sur 141 diplômés suivis : 44 ont arrêté leurs études, dont 26 ont un emploi salarié en France.
> Chiffres de toute l'université Claude Bernard - Lyon 1, tous sites confondus.

### C8, Sarah, master Marketing stratégique et digital, Tours (`mm:1801081AVB4N`)

Ligne InserSup : Université de Tours, master MARKETING, VENTE, promotion 2024 : 30 sortis, 2 poursuivants, 40 % (12 en
emploi), 32 suivis.

| Surface | Aujourd'hui | Proposé |
|---|---|---|
| Conversation | « Que deviennent les 32 diplômés suivis, 12 mois après : 38 % ont un emploi salarié en France ; 6 % continuent leurs études en France ; 56 % sont dans une autre situation [...]. La source ne suit pas plus de la moitié des diplômés [...]. Ce chiffre concerne l'ensemble des diplômés du master MARKETING, VENTE de Université de Tours, toutes spécialités confondues » | les trois lignes |
| Fiche | « 40 % en emploi 12 mois après », « 2 ont poursuivi leurs études », « 30 entrés dans la vie active », sans périmètre | les trois lignes |

> **40 % de ceux qui arrêtent leurs études sont en emploi ; 2 sur 32 poursuivent.**
> Un an après le diplôme, sur 32 diplômés suivis : 30 ont arrêté leurs études, dont 12 ont un emploi salarié en France.
> Chiffres du master Marketing, vente de l'université de Tours, toutes spécialités confondues.

Ici « 2 sur 32 » et pas « 1 sur 10 » : avec moins de 10 poursuivants, l'arrondi à la dizaine trompe (6 % deviendrait
« 1 sur 10 »). Règle proposée au choix 2.

### Cas limites, avec les comptes de la base servie

Mesure : `cas_insertion.py` (sortie `cas_insertion.json`), ligne InserSup de rang 1 de chaque formation, celle que montre
la fiche. 9 370 formations en ont une.

| Cas | Formations | Exemple réel | Phrase proposée (+ précision) |
|---|---|---|---|
| Courant (taux publié, 50 sortis ou plus, au moins 1 poursuivant) | 2 523 | | forme de C9 |
| Peu de sortis (taux publié, 20 à 49 sortis) | 5 481, dont 2 762 sous 30 | `mm:0900816N1CXR`, Paris Cité, physique : 21 sortis, 58 poursuivants, 28,57 % | **6 sur 21 de ceux qui arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent.** Un an après le diplôme, sur 79 diplômés suivis : 21 ont arrêté leurs études, dont 6 ont un emploi salarié en France. |
| Personne ne poursuit (0 poursuivant) | 159 | `mm:1201125WYBIH`, Tours, économie de l'entreprise : 28 sortis, 75 % | **75 % des diplômés sont en emploi ; aucun ne poursuit ses études.** Un an après le diplôme, sur 28 diplômés suivis : tous ont arrêté leurs études, dont 21 ont un emploi salarié en France. |
| Tout le monde poursuit (0 sorti, donc pas de taux) | 13 | `mm:1402045MUZX6`, Nanterre, études politiques | **Tous les diplômés suivis poursuivent leurs études : il n'y a donc pas de taux d'emploi.** (retouche 1, 03/12 ; repose sur un « 0 » sortant supposé vrai, section 0) |
| Sous le seuil de publication (moins de 20 sortis, pas de taux) | 1 194 | `mm:1005301NRFK4`, EHESS, philosophie : 13 sortis | **Taux d'emploi non publié : seuls 13 diplômés ont arrêté leurs études.** Retouche 2 (combien poursuivent) non réalisable, retirée : choix 12. |
| Donnée absente (aucune ligne InserSup) | masters 1 873, licences 1 803, BUT 619, DEUST 156 | `psup:10011` | **Pas encore de chiffres d'insertion pour ce BUT.** (phrase actuelle de la fiche, gardée) |

Le seuil de 20 est écrit dans la source (motif `exception_12`, « Moins de 20 sortants », section 0) et vérifié sur la
base : sur les 12 495 lignes InserSup, 0 ligne avec un taux a moins de 20 sortis et 0 ligne sans taux en a 20 ou plus
(mesure du 03/12, requêtes dans `cas_insertion.py` et section 10).

Part « autre situation » d'au moins 50 % des suivis (la phrase `MOITIE` d'aujourd'hui) : 203 formations (190 masters).
Avec la forme proposée, ce n'est plus caché : dans l'exemple de Tours, 12 en emploi sur 30 sortis se lit directement.
Garder ou non une ligne sur les « autres » : choix 6.

### Le périmètre, mesuré

| Périmètre | Formations | Texte proposé |
|---|---|---|
| Master : la ligne InserSup est toujours celle de la mention (tous parcours) | 6 506 masters | « Chiffres du master {mention} de {université}, toutes spécialités confondues. » |
| BUT ou licence dont la ligne est partagée entre sites ou établissements de rattachement différents | 158 BUT, 269 licences (et 74 écoles d'ingénieurs) | « Chiffres de toute l'université {nom}, tous sites confondus. » |
| Ligne propre à la formation | les autres | rien |

Mesure : même `perimetre_json` (code SISE, type de diplôme, établissement), même promotion et même source, portés par
plusieurs formations dont le champ `etablissement` diffère (« IUT Lyon1 Site de Bourg-en-Bresse » et « IUT Lyon1 Site de
Villeurbanne Doua »). Une première version du script regroupait par libellé seul et mêlait le BUT et le master
« INFORMATIQUE » de Lyon 1 ; corrigée avant ces chiffres.

## 3. Apprentissage (C1) : « en recherche de contrat »

### Ce que disent les sources

- **Ministère, jeu de données `fr-esr-parcoursup-apprentissage`** (métadonnées lues le 03/12 par l'API publique
  `data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/fr-esr-parcoursup-apprentissage`, modifié le
  18/02/2026). Description : « Il est important de souligner qu'une proposition d'admission en apprentissage requiert la
  saisie sur Parcoursup du contrat signé entre l'étudiant et l'entreprise, saisie parfois incomplète, quel que soit le
  type de diplôme ou le statut de l'établissement. » Libellé du champ `nb_rech_con` : « Nombre de de vœux placés en
  « Recherche de contrat » par la formation ».
- **Onisep, « Parcoursup et apprentissage : conseils et démarches »**
  (`onisep.fr/orientation/l-enseignement-superieur/parcoursup-2026/parcoursup-poursuivre-ses-etudes-en-apprentissage`,
  lue le 03/12, mise à jour du 30/11/2026) : « la candidature est retenue sous réserve de contrat. Une candidature retenue
  sous réserve de contrat n'est pas une proposition d'admission. Elle signifie que le candidat doit au préalable signer un
  contrat d'apprentissage avec une entreprise. [...] Une fois le contrat signé, le candidat doit en informer son centre de
  formation d'apprentis. Celui-ci se chargera de l'ajouter sur Parcoursup et d'adresser au candidat une proposition
  d'admission définitive. »
- La FAQ Parcoursup (`parcoursup.gouv.fr/faq/thematiques/formations-disponibles/apprentissage`) rend 403 à une lecture
  automatique le 03/12 : non lue.

**Supposé, non lu mot pour mot** : que « placé en Recherche de contrat » (ministère) et « retenue sous réserve de
contrat » (Onisep) désignent le même état. Les deux textes décrivent les deux mêmes réponses possibles (refus, ou
attente d'un contrat), sans écrire l'équivalence. La phrase proposée n'en a pas besoin : elle dit ce qu'il faut pour être
admis, pas ce que la formation a décidé.

### Ce que l'élève lit, et la phrase proposée

| Surface | Aujourd'hui (`psup_app:46220`, BTS Gestion de la PME, Bobigny) | Proposé |
|---|---|---|
| Conversation | « Propositions d'admission : 0 propositions [...] Ne dit pas : Le nombre d'admis » et « Candidats en recherche de contrat : 94 candidats. Définition : Candidats en recherche de contrat (données Parcoursup de l'apprentissage, session 2025) » (définition circulaire) ; Claire a écrit « 94 candidats pris », puis « personne n'a reçu de proposition » | les deux lignes ci-dessous |
| Fiche | rien sur les propositions ni la recherche de contrat (bloc Admission sans taux, `fiche.ts` l. 169) | les deux lignes ci-dessous |
| Carte | places et candidats (`cartes.ts`, `FAITS`) ; lecture de cette carte non refaite ici | rien de plus |

> **94 candidats en recherche d'entreprise : en apprentissage, on n'est admis qu'une fois le contrat signé.**
> 0 proposition d'admission enregistrée sur Parcoursup en 2025 : le contrat signé doit y être saisi, et cette saisie est parfois incomplète.

Combien de formations sont dans ce cas (`cas_apprentissage.py`, session 2025) : sur 11 235 formations en apprentissage de
Parcoursup, **4 241 ont 0 proposition et des candidats en recherche de contrat**, comme Bobigny ; 5 252 ont les deux ;
1 732 n'ont pas l'une des deux valeurs.

Note : la source compte des **vœux**, `lire_fiche` les appelle « candidats ». Pour une formation donnée, un candidat ne
fait qu'un vœu (supposé, non vérifié) ; la phrase garde « candidats », plus simple. Choix 4.

## 4. Écoles des concours (C10)

| Surface | Aujourd'hui (`suites psup:8974`, MPSI) | Proposé |
|---|---|---|
| Conversation | « Concours Commun MINES-PONTS (12 écoles ou voies d'école ; 579 places pour la MP [...]) » ; Claire a écrit « 12 écoles » | ci-dessous |
| Fiche, carte, badge | rien | rien |

> **Concours commun Mines-Ponts : 579 places en MP, sur 12 voies d'école (une même école peut en avoir plusieurs : options, campus).**

« voies d'école » seul, sans « écoles ou » : la sortie d'aujourd'hui offre au modèle « 12 écoles » tout prêt, il suffit de
couper la parenthèse. Compter les écoles distinctes à la place : non mesuré (la base relie-t-elle les lignes SCEI d'une
même école ? B793 dit que la clé d'école ne regroupe pas toutes les lignes).

## 5. Compteurs (C6) : un nom par compteur, sur le code d'aujourd'hui

| Compteur | Ce qu'il compte (code) | Ce que l'élève lit aujourd'hui | Proposé |
|---|---|---|---|
| Recherche (phrase d'attente) | résultats d'une recherche (`phrases.py`, `fin.formations`) | « 20 formations trouvées » | inchangé |
| Lecture (phrase d'attente) | formations lues par un appel de `lire_fiche` (`lire`) | « Je regarde 5 formations de près » | inchangé |
| Panneau, liste | toutes les formations lues du tour (`fiches_lues`, `src/api/clairiere.py`) | « FORMATIONS CONSULTÉES » | inchangé |
| Badge | formations dont un chiffre est adossé ou qui sont désignées dans la réponse (`forme.py`, `verification`, `fiches`) | « D'après les données officielles de 16 formations » | **« D'après les données officielles des 16 formations citées »** |
| Panneau, résumé | chiffres adossés (`chiffres_verifies`) | « 12 chiffres de cette réponse retrouvés dans les données officielles. » | inchangé |

Depuis B810 et la PR #201 du site (02/12, après les séances du 01/12), deux des trois collisions de C6 sont déjà levées :
« Je lis 5 fiches » et « 16 fiches officielles » ont disparu. Reste le badge, qui donne un nombre sans dire lequel : chez
Léa, 44 formations au badge contre 11 lues ; « citées » le dit. Le compte écrit par Claire dans son texte (« les 20 plus
proches ») n'est pas un compteur du code : hors de M1 (M3 du rapport du lot 3).

## 6. Longueur sur la fiche en 375 px

Sonde `mesure_lignes.cjs` (ce dossier), lancée hors du dépôt du site : Chromium headless, police du site (Atkinson
Hyperlegible Next, woff2 de `public/fonts/`), interligne 1,25. Largeurs relues dans le code du site : fiche au téléphone
`left/right 8px` (`Fiche.tsx` l. 145), corps `padding 0 20px` (l. 163), soit 319 px de texte ; une phrase en encadré
comme `.f-vide` (13,5 px, padding 14 px) : 288 px. Témoin : une phrase connue courte (« Pas encore de chiffres
d'insertion pour ce BUT. ») rend 1 ligne, les longues 3 à 5 : la sonde distingue. Ce n'est pas le rendu du composant :
à confirmer par verify-kit au moment du code. Mesures brutes : `lignes_375.json`.

| Texte | Car. | Lignes (13,5 px, 288 px) |
|---|---|---|
| Phrase C9 « 59 % de ceux qui arrêtent [...] 7 sur 10 poursuivent. » | 77 | 2 |
| Phrase C8, cas « peu de sortis », « personne ne poursuit », « sous le seuil », « tout le monde poursuit » | 64 à 81 | 2 |
| Précision (effectifs) | 116 à 119 | 3 (3 aussi en 12,5 px sur 319 px) |
| Périmètre université | 77 | 2 |
| Périmètre master (Tours) | 92 | 3 (2 en 12,5 px sur 319 px) |
| Apprentissage, phrase | 85 | 2 |
| Apprentissage, note (« 0 proposition d'admission enregistrée [...] ») | 138 | 3 (une première forme, « 0 admission enregistrée », tenait en 2 ; abandonnée : la source compte des propositions, pas des admissions) |
| Concours, phrase longue | 138 | 3 ; variante courte « Mines-Ponts : 579 places en MP, sur 12 voies d'école. » : 2 |
| Badge proposé | 56 | 2 (aujourd'hui : 1) |
| Retouche 1, « Tous les diplômés suivis poursuivent leurs études : il n'y a donc pas de taux d'emploi. » | 87 | 2 (la première forme, « ... : pas encore de taux d'emploi. », 80 car., 2 aussi) |
| Choix 12, seconde forme (« ..., et le ministère ne dit pas combien poursuivent. ») | 117 | 3 |
| Choix 13, « Chiffres des promotions 2023 et 2024 réunies. » (12,5 px, 319 px) | 45 | 1 |
| Choix 13, périmètre de master suivi des deux promotions (Tours, économie de l'entreprise) | 133 | 3 (13,5 px et 12,5 px) |
| Choix 13, dans la précision | 149 | 4 (3 en 12,5 px sur 319 px) |
| Pour comparer, une tuile d'aujourd'hui (« en emploi 12 mois après », 11,5 px, 81 px) | 23 | 2 |
| Première forme essayée, tout en une phrase (« Un an après le diplôme, 59 % des 44 diplômés [...] ») | 151 | 4 : abandonnée, d'où la phrase plus la précision |

Aucune phrase ne tient en une ligne ; toutes les phrases principales tiennent en deux. Les précisions en prennent trois,
en petit texte sous la phrase. Pas de variante courte nécessaire pour l'insertion ni la phrase d'apprentissage : la phrase est
déjà la forme courte, et c'est la même sur les deux surfaces ; la note d'apprentissage prend trois lignes, en petit texte. Le badge passe à deux lignes au téléphone (choix 8).

## 7. Les choix de Matteo

Choix 1 à 11 : **tranchés le 03/12** (16456), chaque fois la première option (en gras), voir la section 0.
Choix 12 et 13 : nés des mesures faites après la décision, **tranchés par Jarvis le 03/12** (première option, annoncée à Matteo).

1. Insertion, la règle 15782 (trois parts dans la conversation) : **remplacée par la forme de 16427 partout** / gardée dans la conversation en plus de la phrase.
2. Poursuite : **« k sur 10 », sauf moins de 10 poursuivants où l'on écrit « p sur N suivis »** / toujours « k sur 10 » / un pourcentage (« 69 % poursuivent », règle 12865 du 16/10 sur la fiche).
3. Emploi avec peu de sortis : **pourcentage partout, la précision donne l'effectif** / sous 30 sortis, en nombre (« 6 sur 21 ») ; 2 762 formations concernées.
4. Apprentissage : **« candidats »** / « vœux », le mot de la source.
5. Sous le seuil : **« seuls 13 diplômés ont arrêté leurs études » sans précision** / ajouter « aucun taux n'est publié sous 20 diplômés sortis » (écrit dans la source, motif `exception_12`, et vrai sur toute la base).
6. Les « autres situations » : **pas de ligne, la précision suffit** / ajouter « Les autres : emploi à l'étranger, travail indépendant, recherche d'emploi ou autre situation, que la source ne détaille pas. » (3 lignes) quand ils pèsent plus de la moitié (203 formations).
7. Écoles privées (`ecole-b.ts`, trois parts) : **hors de ce lot** / alignées sur la même forme.
8. Badge : **« des 16 formations citées »** (2 lignes au téléphone) / inchangé.
9. Concours : **« voies d'école » avec la parenthèse** / la variante courte sans parenthèse.
10. Dans la conversation, la phrase arrive à Claire par la sortie d'outil, et c'est Claire qui écrit la réponse : **on mesure par la trace (B844) si elle la reprend, sans rien ajouter** / le code ajoute lui-même la phrase sous la réponse, comme l'encart d'aide (plus de code, et une phrase en double si Claire la dit aussi).
11. Ordre des mots : **emploi d'abord, comme 16427** / poursuite d'abord quand elle est majoritaire (2 197 fiches au 18/11), comme les tuiles d'école.
12. Sous le seuil, la retouche 2 n'a pas de chiffre à écrire (poursuivants « nd » dans la source) : **« Taux d'emploi non publié : seuls 13 diplômés ont arrêté leurs études. »**, la phrase validée sans retouche (2 lignes) / **« Taux d'emploi non publié : seuls 13 diplômés ont arrêté leurs études, et le ministère ne dit pas combien poursuivent. »** (3 lignes ; dit pourquoi la poursuite manque, sans chiffre).
13. Deux promotions réunies (2 111 formations avec un taux, 1 097 sans) : **le dire dans la ligne du périmètre** : « Chiffres des promotions 2023 et 2024 réunies. » quand la ligne n'a pas d'autre périmètre (1 ligne), sinon ajouté à la fin (« ..., toutes spécialités confondues, promotions 2023 et 2024 réunies. », 3 lignes) / dans la précision (« Un an après le diplôme, promotions 2023 et 2024 réunies, sur 28 diplômés suivis : ... », 4 lignes en 13,5 px) / ne pas le dire.

## 8. Ampleur du code qui suivra (rien de codé ici)

**Principe : la phrase est fabriquée une seule fois, par le moteur, et les deux surfaces la lisent.** Le site ne recalcule
rien : c'est ce qui garantit « la même phrase partout ».

Moteur (une PR, change `src_v2_sha`, donc une mise en prod avec témoins) :
- `src/v2/outils.py` : une fonction `phrases_insertion(ligne, perimetre)` qui rend (phrase, précision, périmètre) par une
  table fermée des cas de la section 2 ; `_chiffres_insertion` l'écrit à la place de `phrase_trois_parts` ; les valeurs
  déclarées au vérificateur changent avec elle (emploi sur sortis, poursuivants, suivis) ; le périmètre « tous sites »
  demande de savoir qu'une ligne est partagée (requête à la lecture, ou colonne neuve à la construction de la base :
  à trancher au code, la base servie ne change pas dans le premier cas) ; selon le choix 13, la ligne du périmètre dit aussi les
  promotions réunies (champ `promotion` à virgule).
- Apprentissage : définition de `voeux_recherche_contrat` et note sur la saisie (là où `lire_fiche` prend ses définitions).
- `suites` : « voies d'école » au lieu de « écoles ou voies d'école ».
- `src/api/fiches.py` : `insertion` porte `phrase`, `precision`, `perimetre` (mêmes chaînes) ; un bloc `apprentissage`
  pour les fiches `psup_app`.

Site (une PR, après la mise en prod du moteur) :
- `src/lib/clairiere/fiche.ts`, `apres()` : affiche les trois chaînes du moteur quand elles sont là, les tuiles sinon
  (une fiche relue avant la mise en prod du moteur garde l'ancien affichage, aucune casse) ; bloc apprentissage.
- `src/lib/clairiere/reponse.ts`, `badgeVerifie` : « citées ».

Ordre des mises en ligne : **moteur d'abord** (le site ignore des champs qu'il ne lit pas encore : `fiche.ts` lit les
champs C5 « avec tolérance », l. 16, à vérifier au code par un test), **site ensuite**. Dans l'autre ordre, le site
attendrait des champs absents et retomberait sur les tuiles : sans danger non plus.

## 9. Plan de test

- Une table de cas (les 6 de la section 2, plus les deux périmètres et une ligne à deux promotions), chacun sur sa formation réelle et ses chiffres
  exacts ; une phrase attendue mot pour mot.
- **Même phrase partout** : pour chaque formation de la table, la chaîne de la sortie de `lire_fiche` et celle de
  `/v2/fiches` sont égales à l'octet. Levier de sabotage : le panneau recalcule son taux (l'écart de C9 revient), le test
  rougit.
- Toute la base : chacune des 9 370 lignes InserSup donne une phrase de la table fermée, sans « None », sans pourcentage
  dont l'effectif manque, sans somme des deux chiffres. Levier : un cas retiré de la table.
- Site : `apres()` rend la chaîne du moteur telle quelle ; sans elle, les tuiles d'aujourd'hui.
- 375 px : verify-kit sur la fiche de Bourg, de Tours et de Bobigny (phrase en deux lignes au plus).
- Après la mise en prod : la trace (B844) dit, tour par tour, quelle fiche Claire a lue ; on compare sa réponse à la
  phrase de la fiche, sans appel payant. Un banc éclaireur payant (environ 0,15 USD) seulement sur go.

Ce que M1 ne règle pas : le texte écrit par Claire peut encore reformuler (choix 10) ; B415 est le même défaut côté
conversation et se ferme avec M1 si Claire reprend la phrase ; les InserJeunes (BTS : « 50 % en emploi », « 46 %
poursuivent », deux pourcentages sur des populations différentes, non vérifié) restent hors de ce lot. Vérifié depuis
(05/12, B857, puis 06/12 sur le fichier des CFA) et conçu en section 11.

## 10. Fichiers du dossier

| Fichier | Contenu |
|---|---|
| `CONCEPTION.md` | ce document |
| `RESUME-MATTEO.md` | la page pour Matteo |
| `cas_insertion.py`, `cas_insertion.json` | cas limites et périmètres, base 06178b961537 |
| `cas_apprentissage.py`, `cas_apprentissage.json` | propositions et recherche de contrat, session 2025 |
| `sous_seuil_et_promotions.py`, `sous_seuil_et_promotions.json` | poursuivants et motif sous le seuil dans le CSV brut ; promotions cumulées dans la base (03/12, après la décision) |
| `mesure_lignes.cjs`, `lignes_375.json` | sonde des lignes en 375 px et ses mesures |
| `sorties_outils_01-12.txt` | sorties de `lire_fiche` (`psup:2032`, `mm:1801081AVB4N`, `psup_app:46220`) et `suites psup:8974`, rejouées le 03/12 |
| `bts_mesures.py`, `bts_mesures.json` | BTS (section 11) : source InserJeunes (verrou, colonnes, dénominateurs des deux fichiers), cas de la base, options, lignes multiples, phrases du prototype sur 14 fiches réelles (06/12) |
| `bts_lignes_375.json` | longueurs en 375 px des textes de la section 11 (même sonde `mesure_lignes.cjs`) |
| `RESUME-MATTEO-BTS.md` | la page pour Matteo, phrases des BTS à valider |

Requêtes du seuil de 20 (03/12, base servie) : `SELECT count(*) FROM insertion_lue WHERE dispositif='InserSup' AND
taux_emploi_salarie_fr_12m IS NOT NULL AND effectif_sortants < 20` rend 0 ; la même `IS NULL ... >= 20` rend 0 ; le
plus petit effectif de sortis avec un taux est 20.

## 11. BTS (InserJeunes) : les phrases proposées, à valider avant le code

Ordre 2026-12-06-1105 (Jarvis), Claudette. Décision de Matteo du 06/12 (16540) : faire pour les BTS comme pour les
BUT, phrases validées par lui avant le code. Aucun code du moteur ni du site, aucun appel payant. État lu : moteur `main`
d0c6412d (celui de `moteur/`, reflet de la prod), base servie 06178b961537, site `main` 8922f76, PR du site #202 à sa
tête ad75633. Mesures : `bts_mesures.py` (sortie `bts_mesures.json`), longueurs `bts_lignes_375.json`. Sorties de
`lire_fiche` rejouées hors ligne par `docs/verite/lot3-seances-01-12/outils/rejeu.py` sur d0c6412d.

### 11.1 Déjà fait ailleurs ?

| Quoi | Où | Ce que ça couvre déjà | Ce qui manque |
|---|---|---|---|
| La fabrique M1 | `src/v2/insertion_m1.py` | Forme {cas, phrase, precision, perimetre, ecrits}, `textes()`, règle « k sur 10 » (choix 2), formes « personne ne poursuit » et « tous poursuivent » (retouche 1), « promotions 2023 et 2024 réunies » (choix 13), déclaration des nombres écrits au vérificateur | `cas()` rend None hors InserSup (l. 145) ; la précision en effectifs et « p sur N » ne s'appliquent pas : la source n'a aucun effectif (11.3) |
| Ce que la conversation dit d'un BTS | `lire_fiche`, `src/v2/outils.py` (`_chiffres_insertion_avant`, l. 4042) | Bobigny (`psup_app:46220`) : « Insertion (InserJeunes, promotion cumul 2023-2024, BTS gestion de la pme (en apprentissage, apprentis de ce CFA), CFA Campus Formations et Métiers) : taux d'emploi à 6 mois 59 % ; taux d'emploi à 12 mois 50 % ; poursuite d'études 46 % ». Toutes les lignes de la fiche sont rendues, l'une sous l'autre | Rien ne dit que les deux taux n'ont pas la même population (B857) |
| Deux lignes sous deux codes | `PHRASE_DEUX_LIGNES` (B496/B543, l. 187) | « La source (InserJeunes) publie deux lignes pour ce BTS [...] rien ne dit ce qui les distingue » | Les lignes d'options différentes (11.6) |
| Ancien BTS mesuré | B17 et lot insertion : `perimetre_json.predecesseur`, `_ancien_bts`, portée `predecesseur` du vérificateur (`_contexte_predecesseur`) | Le libellé de la ligne nomme l'ancien BTS ; le vérificateur exige que Claire le nomme | Le site ne le dit pas (les tuiles n'ont pas de périmètre) |
| Bornes de lecture | `BORNES_LECTURE`, l. 122 | `lire_fiche` à plusieurs ids : « taux d'emploi à 12 mois de 50 % [psup_app:46220] à 69 % [psup:10028] » | Même lecture « sur tous » possible ; à relibeller (11.8) |
| `comparer` | `Outils.comparer` | Aucune ligne d'insertion (rejoué sur `psup_app:46220`, `psup:10028`) | Rien à changer |
| Bloc national | `insertion_nationale_*` | Aucun pour les BTS : sur les 14 625 fiches de BTS, seul le champ `insertion` existe (requête du 06/12) | InserJeunes national hors du lot |
| Site, tuiles | `src/lib/clairiere/fiche.ts`, `apres()`, l. 307 à 309 (`main` 8922f76) | « N % en emploi 12 mois après », « N % poursuivent leurs études » | Le piège de B857 |
| Site, PR #202 | `feat/m1-phrases`, `fiche.ts` | Affiche les phrases du moteur à l'octet, garde « mot pour mot » | N'affiche les phrases que si `dispositif === "InserSup"` ; les tuiles InserJeunes restent (11.8) |
| PR ouvertes | moteur #309, #306 ; site #202 | #309 et #306 ne touchent que `docs/couverture/BACKLOG.md` (anciennes) ; aucune PR du moteur ne touche `insertion_m1.py`, `outils.py` ni `fiches.py` | |

### 11.2 Le dénominateur, vérifié sur les deux fichiers

Fichiers lus : ceux du verrou `data/reference/sources_officielles.json` (sha256 contrôlé par le script :
lycées 54543bde79c2, téléchargé le 23/09 ; CFA a768410bf8d6, téléchargé le 12/10). Même méthode que B857 : sur les
lignes qui publient aussi le devenir de tous (`part_*`, toutes années confondues).

| Fichier | Lignes avec les 4 valeurs | Poursuite = part de tous (1 point) | Emploi = rapporté aux sortants (1,5 point) | Témoin : emploi rapporté à tous | Trois parts font 100 |
|---|---|---|---|---|---|
| Lycées (`inserjeunes_bts`) | 3 938 | 3 938 (écart max 0) | 3 938 (écart max 1,17) | 6 | 3 938 |
| CFA (`inserjeunes_cfa_bts`) | 1 303 | 1 303 (écart max 0) | 1 303 (écart max 1,2) | 7 | 1 303 |

**Même piège chez les CFA, à la même tolérance.** Le témoin (hypothèse rivale : le taux d'emploi rapporté à tous) ne
tient que sur 6 et 7 lignes, celles où presque personne ne poursuit : le test discrimine. Les métadonnées des deux jeux
le disent aussi (API `data.education.gouv.fr`, jeux modifiés le 20/07/2026, lues le 06/12) : `taux_emploi_12_mois` =
« Parmi les [...] inscrits en dernière année [...] et qui ne sont plus en formation en France à la rentrée suivante, part
de ceux qui sont en emploi salarié 12 mois après leur sortie d'études » ; `taux_poursuite_etudes` = « Parmi les [...]
inscrits en dernière année [...], part de ceux qui sont toujours en formation en France à la rentrée suivante (y compris
en cas de redoublement) ».

### 11.3 Ce que la source permet d'écrire

- **Aucun effectif.** Colonnes des deux fichiers : 17 (lycées) et 18 (CFA), aucune ne porte un effectif (le script
  les liste) ; la construction l'écrit déjà (`"effectif_sortants": None,  # non publié par InserJeunes`,
  `src/collect/insertion.py`). Donc ni « sur 141 diplômés suivis », ni « p sur N », ni nombre en emploi : seulement deux
  pourcentages publiés à l'unité.
- **Horizon.** 6, 12, 18 et 24 mois dans la source ; pour le cumul 2023-2024, 6 et 12 seulement (métadonnées : « Pour
  les sortants 2023-2024, seule la situation à 6 et 12 mois est disponible à ce jour » ; 0 ligne à 18 ou 24 mois
  mesurée dans les deux fichiers). La base lit 6 et 12 mois.
- **Années.** Toujours deux années réunies (métadonnées : « "cumul 2021-2022" signifie [...] les sortants de formation
  au cours des années scolaires 2020-2021 et 2021-2022 ») ; la base ne lit que `cumul 2023-2024` (années scolaires
  2022-2023 et 2023-2024) : 4 298 lignes de rang 1 sur 4 298.
- **Population.** Les inscrits en dernière année, **diplômés ou non** (InserSup compte des diplômés). La poursuite
  compte **le redoublement**. L'emploi est l'emploi salarié en France, public compris depuis le cumul 2022-2023, hors
  particuliers employeurs ; l'emploi non salarié et à l'étranger ne sont pas couverts (métadonnées).
- **Seuil de diffusion : non lisible dans la source**, qui n'a pas d'effectif. Une recherche le 06/12 rend « les
  indicateurs InserJeunes ne sont diffusés que s'il y a au moins 20 élèves concernés » au dénominateur, attribué à une
  note du ministère ; les pages du ministère (`education.gouv.fr/inserjeunes`, `education.gouv.fr/media/198855/download`)
  ont rendu 403 à une lecture automatique le 06/12, et la page de l'Insee lue ne donne aucun seuil. **Supposé, non
  vérifié.** Ce qui est mesuré : un taux d'emploi n'est jamais publié sans taux de poursuite (cumul 2023-2024 : 0 ligne
  sur 1 829 et 1 303), et 2 209 et 1 373 lignes ont la poursuite sans l'emploi. C'est compatible avec un seuil sur le
  dénominateur (les sortants sont une partie des inscrits), sans le prouver.
- **Ce que « 12 mois après » de la tuile recouvre.** « 50 % en emploi 12 mois après » à Bobigny : 50 % de ceux qui ont
  quitté toute formation en France, soit 54 % des apprentis de dernière année (46 % poursuivent). En ordre de grandeur,
  27 % de tous ces apprentis étaient en emploi (50 % x 54 %, deux moments mêlés : la rentrée et 12 mois après ; jamais
  affiché, il ne sert qu'à dire la taille du piège). Lu « la moitié trouve un emploi », la tuile double le chiffre.

### 11.4 Les cas, comptés, et la phrase proposée

Ligne de la fiche : celle que la route rend aujourd'hui (rang 1). Les 14 625 fiches de BTS (5 350 `psup`, 9 275
`psup_app`) :

| Cas | Fiches (lycées / CFA) | Exemple réel | Phrase proposée |
|---|---|---|---|
| Emploi et poursuite | 2 152 (1 488 / 664) | `psup_app:46220`, Bobigny : 50 % et 46 % | **50 % de ceux qui arrêtent leurs études sont en emploi ; 5 sur 10 poursuivent.** |
| Poursuite seule (taux d'emploi non diffusé) | 2 092 (1 435 / 657) | `psup:10033`, Rambouillet, électrotechnique : 50 % | **Taux d'emploi non publié ; 5 sur 10 poursuivent leurs études.** |
| Personne ne poursuit (0 %) | 4 (1 / 3) | `psup:45511` : 82 % et 0 % | **82 % de ceux qui sortent de ce BTS sont en emploi ; aucun ne poursuit ses études.** |
| Tout le monde poursuit (100 %, pas de taux d'emploi) | 1 (0 / 1) | `psup_app:45202` | **Tous poursuivent leurs études : il n'y a donc pas de taux d'emploi.** |
| Rien sur la ligne de la fiche, une autre ligne a un chiffre | 49 (45 / 4) | `psup:10167`, Amiens, SIO | aujourd'hui « Pas encore de chiffres » sur le site et « 46 % » dans la conversation : voir 11.6 |
| Aucune ligne InserJeunes | 10 327 | | **Pas encore de chiffres d'insertion pour ce BTS.** (phrase actuelle du site, gardée) |
| Emploi sans poursuite | 0 | | aucune phrase (0 ligne dans la source et dans la base) |

Raison des 10 327 sans ligne, dans la base (`valeur_lue.raison`) : 5 832 « InserJeunes ne publie aucun chiffre
d'apprentissage pour cet établissement », 1 826 « aucune ligne InserJeunes trouvée pour ce BTS dans ce lycée », 1 105
« InserJeunes publie ce CFA en apprentissage, mais pas ce BTS », 1 200 « ne diffuse aucun taux » (756 CFA, 444 lycées),
364 nouveaux BTS sans ligne de leur prédécesseur. La phrase de la fiche ne change pas ; la conversation garde ces raisons.

**Précision** (sous la phrase, comme pour InserSup, mais sans effectifs) :
- avec un taux d'emploi : « Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui
  redoublent. La source ne publie pas les effectifs. »
- sans taux d'emploi : « Poursuivre compte aussi ceux qui redoublent. La source ne publie pas les effectifs. »

**Périmètre** (toujours : la source réunit toujours deux années et compte les non-diplômés), forme du choix 13 :

| Ligne de la fiche | Fiches (avec phrase) | Texte |
|---|---|---|
| Lycée, ligne simple | 2 511 | « Chiffres des promotions 2023 et 2024 réunies, diplômés ou non. » |
| CFA, ligne simple | 1 241 | « Chiffres des apprentis de ce CFA, promotions 2023 et 2024 réunies, diplômés ou non. » |
| Ancien BTS mesuré | 233 + 10 | « Chiffres de l'ancien BTS Analyses de biologie médicale, que ce BTS remplace, promotions 2023 et 2024 réunies, diplômés ou non. » |
| Option, quand la fiche a plusieurs lignes | 146 + 72 | « Chiffres de l'option B, des apprentis de ce CFA, promotions 2023 et 2024 réunies, diplômés ou non. » |
| Deux lignes sous deux codes (B496) | 34 + 2 | « Chiffres d'une des deux lignes que la source publie ici pour ce BTS, promotions 2023 et 2024 réunies, diplômés ou non. » |

Noms des anciens BTS, table fermée des 4 relations de la base (rang 1 : 124 CIEL option A, 56 CIEL option B, 33
biologie médicale, 30 diététique et nutrition) : « BTS Systèmes numériques option A », « BTS Systèmes numériques option
B », « BTS Analyses de biologie médicale », « BTS Diététique ». Les libellés de la source sont en minuscules sans
accents (« BTS gestion de la pme ») : aucun n'est écrit à l'élève, la fiche porte déjà son nom.

**Poursuite « sur 10 »**, depuis le pourcentage publié (arrondi au plus proche, moitié vers le haut) : 5 sur 10 (1 035
fiches), 4 (988), 6 (802), 3 (583), 7 (399), 2 (225), 8 (133), 1 (48), 9 (26). Extrêmes : « aucun ne poursuit ses
études » (0 %, 4), « moins de 1 sur 10 poursuit » (1 à 4 %, 3), « plus de 9 sur 10 poursuivent » (95 à 99 %, 2), « tous
poursuivent » (100 %, 1). Emploi à 100 % : 8 fiches, écrit « 100 % » comme InserSup. Supposé : qu'un 0 % ou un 100 %
publié à l'unité soit exact (moins d'un demi-point d'écart, au-delà de 20 élèves au dénominateur si le seuil supposé
tient).

### 11.5 Jouées sur des fiches réelles

Prototype de `bts_mesures.py` (pas le code du moteur), base servie. Bobigny, `psup_app:46220`, BTS Gestion de la PME en
apprentissage :

| Surface | Aujourd'hui | Proposé |
|---|---|---|
| Conversation | « taux d'emploi à 6 mois 59 % ; taux d'emploi à 12 mois 50 % ; poursuite d'études 46 % » | les trois lignes ci-dessous (le 6 mois en complément, vue détaillée, comme InserSup) |
| Fiche | tuiles « 50 % en emploi 12 mois après », « 46 % poursuivent leurs études » | les trois lignes ci-dessous |

> **50 % de ceux qui arrêtent leurs études sont en emploi ; 5 sur 10 poursuivent.**
> Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui redoublent. La source ne publie pas les effectifs.
> Chiffres des apprentis de ce CFA, promotions 2023 et 2024 réunies, diplômés ou non.

Versailles, `psup:10053`, BTS CIEL option A, mesuré par l'ancien BTS :

> **47 % de ceux qui arrêtent leurs études sont en emploi ; 5 sur 10 poursuivent.**
> Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui redoublent. La source ne publie pas les effectifs.
> Chiffres de l'ancien BTS Systèmes numériques option A, que ce BTS remplace, promotions 2023 et 2024 réunies, diplômés ou non.

Rambouillet, `psup:10033`, électrotechnique (taux d'emploi non diffusé) :

> **Taux d'emploi non publié ; 5 sur 10 poursuivent leurs études.**
> Poursuivre compte aussi ceux qui redoublent. La source ne publie pas les effectifs.
> Chiffres des promotions 2023 et 2024 réunies, diplômés ou non.

Les 14 fiches jouées (Bobigny, Mantes-la-Jolie, Poissy, Rambouillet, Versailles, Castres, Amiens, les extrêmes, une
option, un ancien BTS de biologie) sont dans `bts_mesures.json`, clé `reels`. Sur les 4 249 lignes de fiche qui ont un
chiffre, 0 tombe hors de la table des cas.

### 11.6 Plusieurs lignes pour une fiche : la fiche et la conversation ne disent pas la même chose

La route (`src/api/fiches._insertion`) ne lit que la ligne de rang 1 ; `lire_fiche` les rend toutes. Le rang est l'ordre
alphabétique du libellé de la source (`src/collect/insertion.py`, `_lignes`), et la clé de rapprochement retire l'option
(`re.sub(r"\s+OPTION\s+.*$", "", ...)`) : une fiche reçoit les lignes de toutes les options de son BTS dans son
établissement. **303 fiches** ont plusieurs lignes : 248 d'options différentes, 55 de même libellé (deux codes, B496).
Sur ces 303 :
- 49 : la ligne de la fiche n'a aucun chiffre, une autre en a (Amiens, SIO, `psup:10167` : le site dit « Pas encore de
  chiffres d'insertion pour ce BTS », la conversation donne « poursuite d'études 46 % » de l'option B) ;
- 27 : la ligne de la fiche n'a pas de taux d'emploi, une autre en a un (Castres, opticien-lunetier, `psup:10270` : le
  site dit « 84 % poursuivent », la conversation ajoute une seconde ligne à 94 % et 69 %) ;
- 227 : autant de chiffres, valeurs différentes.

**Options : une fiche peut afficher les chiffres d'une autre option.** Sur les 250 fiches dont l'intitulé nomme une
option : 233 ont pour première ligne leur option ; **13 ont pour première ligne une autre option** (la leur plus bas) ;
**4 n'ont aucune ligne de leur option**. Exemple : Le Mans, BTS Maintenance des véhicules option motocycles en
apprentissage (`psup_app:17223`) : le site affiche 81 % et 12 %, chiffres de l'option A voitures particulières ; ceux de
l'option motocycles (94 % et 23 %) ne sont lus que par la conversation, en troisième ligne. Liste des 17 ids :
`bts_mesures.json`, clé `options`. Rapprochement par la lettre d'option quand les deux la portent, sinon par un mot propre
à l'option (mots du nom du diplôme retirés) ; un premier essai par mots seuls rapprochait les options A et B de
« Maintenance des systèmes » par « systèmes » et manquait `psup_app:14436`. Douteux : `psup_app:42757` (« véhicules
légers », compté sans ligne de son option, peut-être l'option A « voitures particulières »). Les 17 ids ont été relus à la main
le 06/12 (libellés de la fiche et des lignes).

Proposé (choix B5 et B6) : ne garder que les lignes de l'option de la fiche quand son intitulé en nomme une (B858) ;
s'il en reste plusieurs, la fiche et la conversation reçoivent les mêmes lignes, chacune avec sa phrase et son
périmètre (« de l'option B », « d'une des deux lignes ») (B859).

### 11.7 Longueur sur la fiche en 375 px

Même sonde (`mesure_lignes.cjs`), mêmes largeurs que la section 6 : encadré 13,5 px sur 288 px, liste 12,5 px sur
319 px ; textes pris dans la sortie du script, pas recopiés. Témoin : « Pas encore de chiffres d'insertion pour ce
BTS. » rend 1 ligne, les longues 3 : la sonde distingue. Mesures brutes : `bts_lignes_375.json`.

| Texte | Car. | Lignes (13,5 / 288) | Lignes (12,5 / 319) |
|---|---|---|---|
| Phrase, cas courant (Bobigny) | 77 | 2 | 2 |
| Phrase, poursuite seule ; extrême « plus de 9 sur 10 » | 61 ; 69 | 2 | 2 |
| Phrase, personne ne poursuit | 81 | 2 | 2 |
| Phrase, emploi 100 % ; « moins de 1 sur 10 » | 78 ; 83 | 2 | 2 |
| Phrase, tous poursuivent | 67 | 2 | 2 |
| Précision avec emploi | 132 | 3 | 3 |
| Précision sans emploi | 83 | 2 | 2 |
| Périmètre lycée ; CFA | 62 ; 83 | 2 | 2 |
| Périmètre option (CFA) | 98 | 3 | 2 |
| Périmètre ancien BTS (biologie ; Systèmes numériques) | 126 ; 125 | 3 | 3 |
| Périmètre « une des deux lignes » | 118 | 3 | 3 |

Toutes les phrases tiennent en deux lignes, comme pour InserSup. Un premier périmètre (« Chiffres des élèves de dernière
année de cet établissement en 2022-2023 et 2023-2024, diplômés ou non. ») prenait 3 lignes, et 5 avec un ancien BTS :
abandonné pour la forme du choix 13.

### 11.8 Ce que ça change, sans le coder

Moteur (une PR ; `src_v2_sha` change, donc la fusion est la mise en prod) :
- `src/v2/insertion_m1.py` : une table des cas InserJeunes (11.4), « sur 10 » depuis un pourcentage, précision fixe,
  périmètre (apprentissage, ancien BTS par table fermée, option, ligne parmi plusieurs). `cas()` reste None hors des
  deux tables. Nombres écrits à déclarer : le taux d'emploi (pct, tel qu'écrit), la poursuite « k sur 10 » (déclarée
  10 x k %, comme InserSup) ; « aucun » et « tous » déclarés 0 et 100 % ; « moins de 1 » et « plus de 9 » : rien de
  déclaré (pas de nombre affirmé), à trancher au code.
- `lire_fiche` : une ligne InserJeunes s'écrit par ces phrases ; le taux à 6 mois reste en complément (« En plus : »),
  vue détaillée, comme les 6 et 18 mois d'InserSup. La portée `predecesseur` du vérificateur reste : le périmètre nomme
  l'ancien BTS, ce que le vérificateur exige déjà de Claire : « ancien BTS » et « remplace » sont reconnus par
  `_PREDECESSEUR` (`src/v2/verificateur.py`, l. 319, lu le 06/12), sans essai sur une réponse. `PHRASE_DEUX_LIGNES` devient redondante avec le périmètre « une des deux lignes » : la garder ou la
  retirer, au code.
- Bornes de lecture (`BORNES_LECTURE`) : libellé « taux d'emploi à 12 mois, de ceux qui arrêtent leurs études ».
- `GET /v2/fiches` : `insertion.phrases` rempli aussi pour InserJeunes (même forme). Selon B5 : un champ neuf
  `insertion.autres_phrases` (liste) pour les autres lignes, ou rien. Selon B6 (B858) : le filtre d'option à la lecture
  (code) ou à la construction (base neuve, avec ses témoins) : à la lecture, la base servie ne change pas.
- Mesure du choix 10 (`mesure_choix10.py`) : les phrases InserJeunes s'ajoutent aux candidates.

Site (une PR, après le moteur) :
- `fiche.ts`, `apres()` : retirer la condition `ins?.dispositif === "InserSup"` devant `phrasesInsertion(f)` (PR #202) ;
  les tuiles InserJeunes restent le repli d'un moteur d'avant.
- **Garde mot pour mot de #202** : ajouter aux relevés (`fiches_m1_prod_*.json`, `fiches_m1_limites_*.json`) au moins
  Bobigny, une poursuite seule, un ancien BTS et une fiche à options ; la garde « les relevés portent des phrases »
  doit compter des phrases InserJeunes (une garde qui ne voit que des InserSup resterait verte sans eux) ; le levier
  `phrase_recomposee` doit aussi recomposer depuis `taux_emploi_12m`, sinon il ne rougit pas sur un BTS. `morceaux()`
  lie déjà « 5 sur 10 » et « 50 % » ; « moins de 1 sur 10 » passe par la même règle. La baseline
  `fiche-m1-375-psup-app-46220.png` change.
- Selon B5 : la fiche affiche une liste de lignes (composant), sinon rien de plus.

Plan de test (au code) : la table des cas sur ses fiches réelles, mot pour mot ; toute la base : chacune des 4 249
lignes de fiche à chiffre donne une phrase de la table (levier : un cas retiré) ; égalité à l'octet Claire / site
étendue aux BTS (levier `fiches_phrase_recomposee`) ; B858 : `psup_app:17223` rouge avant (chiffres de l'option A),
vert après.

### 11.9 Choix de Matteo (une décision par ligne, recommandation en premier, en gras)

- **B1. Forme** : **« 50 % de ceux qui arrêtent leurs études sont en emploi ; 5 sur 10 poursuivent. »** (la forme des
  BUT) / la poursuite en pourcentage, « 46 % poursuivent », puisque la source publie un pourcentage et aucun effectif.
- **B2. Précision** : **avec le redoublement** (« Un an après la sortie, emploi salarié en France. Poursuivre compte
  aussi ceux qui redoublent. La source ne publie pas les effectifs. », 3 lignes) / sans la phrase du redoublement (2
  lignes).
- **B3. Taux d'emploi non diffusé** (2 092 fiches) : **« Taux d'emploi non publié ; 5 sur 10 poursuivent leurs
  études. »** / avec la raison, « trop peu d'élèves ont arrêté leurs études pour le publier », après lecture du seuil
  de 20 dans une source primaire (non lu le 06/12, pages du ministère en 403).
- **B4. Périmètre** : **toujours** (« Chiffres des promotions 2023 et 2024 réunies, diplômés ou non. ») / seulement quand
  la ligne ne parle pas de cette seule formation (CFA, ancien BTS, option).
- **B5. Plusieurs lignes** (303 fiches) : **les mêmes lignes sur la fiche et dans la conversation, une phrase par ligne**
  / une seule ligne partout (celle de l'option de la fiche, sinon la plus complète), les autres tues.
- **B6. Option d'une autre fiche** (17 fiches) : **ne garder que les lignes de l'option de la fiche** (B858) / laisser
  tel quel.
- **B7. Ancien BTS** (243 fiches) : **le nommer au périmètre** / ne pas le nommer sur la fiche.
- **B8. Extrêmes** : **« moins de 1 sur 10 », « plus de 9 sur 10 », « aucun », « tous », « 100 % »** / le pourcentage
  publié pour les extrêmes (« 4 % poursuivent »).

### 11.10 Décisions du 10/12 et code (font foi sur 11.4 à 11.9)

Matteo, 10/12 (Telegram 16548 et 16550) : phrases validées, avec deux changements. (1) La poursuite s'écrit en
pourcentage, « 46 % poursuivent », pas « 5 sur 10 » (B1). (2) La phrase « La source ne publie pas les effectifs. » est
retirée de la précision. Jarvis, 10/12, sur les recommandations : B2 avec le redoublement, B3 sans raison, B4 périmètre
toujours, B5 les mêmes lignes sur la fiche et pour Claire (une phrase par ligne), B6 seulement l'option de la fiche, B7
ancien BTS nommé, B8 sans objet. Arbitrages de Jarvis au code (ordre 2026-12-10-1750) : (a) pourcentage de 1 à 99 %, les
phrases propres de 11.4 gardées pour 0 % et 100 % ; (b) « de l'option X » seulement quand les options des lignes de la
fiche diffèrent, et des lignes de même libellé (deux codes, B496) numérotées : « Première des deux séries de chiffres
publiées pour ce BTS, ... », « Deuxième ... » (même forme à trois et quatre) ; la numérotation ne compte que les séries
chiffrées, et le morceau CFA ou ancien BTS suit.

Textes codés (`src/v2/insertion_m1.py`, `phrases_bts`) :

| Cas | Phrase | Précision |
|---|---|---|
| `emploi_et_poursuite` | « 50 % de ceux qui arrêtent leurs études sont en emploi ; 46 % poursuivent. » | « Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui redoublent. » |
| `poursuite_seule` | « Taux d'emploi non publié ; 50 % poursuivent leurs études. » | « Poursuivre compte aussi ceux qui redoublent. » |
| `personne_ne_poursuit` | « 82 % de ceux qui sortent de ce BTS sont en emploi ; aucun ne poursuit ses études. » | comme `emploi_et_poursuite` |
| `tous_poursuivent` | « Tous poursuivent leurs études : il n'y a donc pas de taux d'emploi. » | aucune |

Périmètre : « Chiffres [de l'ancien BTS X, que ce BTS remplace, ][de l'option X, ][des apprentis de ce CFA, ]promotions
2023 et 2024 réunies, diplômés ou non. » (« Chiffres des promotions ... » quand rien ne précède) ; pour une série :
« Première des deux séries de chiffres publiées pour ce BTS, [morceaux], promotions 2023 et 2024 réunies, diplômés ou
non. ». L'ordre des lignes et des séries est le `rang` de la base servie (tri par libellé de la source, puis ordre du
fichier verrouillé à libellé égal) : stable sur une base donnée.

Contrat du site (`GET /v2/fiches`, envoyé à Jarvis le 10/12 avant le code) : pour InserJeunes, `insertion.phrases` (même
forme qu'InserSup) est la première ligne retenue, `insertion.autres_phrases` (champ neuf, absent à une ligne) les
suivantes ; `chiffres` et les champs de la ligne sont ceux de la première ligne retenue. Lignes retenues : celles de
l'option de la fiche quand son intitulé en nomme une (B858), puis celles qui ont un chiffre ; aucune : pas d'`insertion`.
`lire_fiche` rend exactement ces lignes, chacune par ses phrases (B859), et en vue détaillée le taux à 6 mois en
complément (« En plus : taux d'emploi à 6 mois, de ceux qui arrêtent leurs études, 59 %. »).

Mesures du 10/12, base servie 06178b961537 (`tests/test_insertion_m1_bts.py`) : 4 298 fiches à ligne InserJeunes, dont
4 088 à une ligne retenue, 171 à deux, 28 à trois (toutes des options A, B et C), 11 sans ligne chiffrée ; cas 2 234
`emploi_et_poursuite`, 2 275 `poursuite_seule`, 4 `personne_ne_poursuit`, 1 `tous_poursuivent`. Claire et le site : 0
écart sur les 4 298 fiches (mesure complète, 6 min ; le test garde les 303 à plusieurs lignes et un id par cas et forme
de périmètre). B858 : les 17 fiches de `bts_mesures.json` ne lisent plus que leur option ; le levier `bts_toutes_options`
fait changer la première phrase de 16 d'entre elles (la 17e, `psup_app:42756`, avait une option A sans chiffre : elle
passait de « pas de chiffres » à son option C par B859). Témoin InserSup : les 4 fiches de
`ref/m1-prod-2026-12-05/apres.json` rejouées par la route, 3 identiques à l'octet, `psup_app:46220` ne gagne que `phrases`.
