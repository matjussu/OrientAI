# Lot 3 « la vérité des réponses » : d'où viennent les erreurs des séances du 01/12

Ordre 2026-12-03-0852 (Jarvis), Claudette 2, 03/12/2026. Lot de documentation : aucun appel payant, aucun banc, aucune
prod rejouée, aucun code du moteur modifié. L'exception prévue par l'ordre (une ligne de
`scripts/reglages_prod.env`) n'est pas utilisée : elle fait rougir un test (section 9).

## 0. En bref

- **Les chiffres sont justes.** Sur 20 chiffres qu'un élève a repris dans ses mots (tirés par une règle écrite et commitée
  avant tout contrôle), 18 sont justes contre la base ET la source officielle, 2 sont invérifiables (des comptes internes
  de recherche), **0 faux**.
- **Les contradictions viennent d'ailleurs que des données.** Sur les 9 contradictions : 0 vient de la base, 4 du rendu
  (le code dit deux choses différentes sur deux surfaces, ou omet la définition de la source), 5 du modèle (il désigne la
  mauvaise fiche, invente l'état d'une liste, retire un qualificatif, convertit une moyenne en mention, parle de « vœu
  sûr »).
- **Deux surfaces, deux dénominateurs** : le panneau du site donne le taux d'emploi des sortants (40 %, 59 %), la
  conversation donne la part des diplômés suivis (38 %, 18 %), sur la même ligne officielle. C'est la décision 15782 du
  18/11 appliquée à la conversation et pas au panneau. Deux contradictions sur neuf en viennent.
- **Les causes supposées** : « action annoncée non faite » n'est pas confirmée (0 cas ; 1 cas d'état de liste inventé) ;
  « totaux calculés par le modèle » n'est pas confirmée (les compteurs qui divergent sont trois compteurs du code) ;
  « vocabulaire de chance » est confirmée sous une autre forme (19 mots de pari que la consigne ne nomme pas, 1 seul « tes
  chances » affirmatif) ; « fautes de frappe du modèle » est confirmée (7 dans 65 réponses).
- **Trois mécanismes proposés** (section 8), sans code : une définition et un dénominateur par indicateur, portés par le
  code sur toutes les surfaces ; l'état de « Ma liste » écrit par le code, jamais par le modèle ; un relevé lexical
  déterministe du rendu (mots de pari, fautes), en observation d'abord.
- **Ce qui manque pour tout établir** : le journal de prod ne garde ni les appels d'outils ni leurs sorties. Aucune des 9
  contradictions ne se rejoue à l'identique ; les rejeux de ce lot passent par le même code et la même base, pas par les
  appels réels. Mesure la moins chère : journaliser par tour les appels (nom, arguments, ids rendus, empreinte de la
  sortie), 0 USD de modèle (section 7).

## 1. Matière et instruments

- Séances : `~/projets/clairiere/ref/seance-simulee-2026-12-01/` (9 retenues : Emma, Hugo, Inès, Karim, Léa, Manon,
  Sarah, Théo, Yanis), livrables (`synthese.md`, `grille-<prénom>.md`), journaux du pont (`sortie/<prénom>/journal.jsonl`),
  captures (`sortie/<prénom>/pont/<prénom>/*.png`).
- Moteur servi le 01/12 au soir : export `git archive 169226ec` (fusion #374), `sha_src_v2` recalculé sur l'export =
  1df4e873b122, égal au `/health` relevé par le pont ; consigne v12 `4e8134864012`. Base servie : fichier 06178b961537
  (`~/projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite`).
- Rejeux : `outils/rejeu.py` (construit `Outils` comme `src/api/v2.py` l. 639 et appelle un outil), `outils/panneau.py`
  (la route du panneau, `src/api/fiches.py`), `outils/q.py` (SQL sur la base). Lancés depuis l'export, hors de l'arbre de
  travail.
- Sources officielles, lues en ligne gratuitement le 03/12 : jeux ouverts du MESR `fr-esr-parcoursup` (session 2025),
  `fr-esr-parcoursup-apprentissage`, `fr-esr-insersup` (`outils/psup.py`, `outils/insersup.py`) ; jeu InserJeunes CFA du
  ministère de l'Éducation `fr-en-inserjeunes-cfa-formation_fine` ; note flash SIES n° 31 de novembre 2025 (PDF lu par
  `pdftotext`).
- Texte des réponses : `reponses.py` extrait, pour chaque question du pont, le texte de la réponse lu à l'écran (65
  réponses, 171 125 caractères).

### Ce qui a changé sur `main` depuis le 01/12 (vérifié le 03/12, à la demande de Jarvis)

Entre `169226ec` (servi le 01/12) et `main` `75a44bf5`, `src/` n'a changé que par le lot des phrases d'attente (B810,
table fermée `src/v2/phrases.py`) et par la relance du cerveau (`git diff --stat 169226ec 75a44bf5 -- src`). Effet sur ce
rapport :
- **Les verdicts ne changent pas** : ils portent sur ce qui a été servi le 01/12. Les 2 chiffres invérifiables (n° 3 et
  10) étaient des comptes dits dans les anciennes phrases d'étape ; sur `main`, la table dit encore un compte
  (« {n} formations trouvées »), ils resteraient invérifiables.
- **C6 change en partie sur `main`** : l'ancienne attente « Je lis N fiches » devient « Je regarde {n} formations de
  près » (`phrases.py` l. 48). Le badge garde « D'après N fiches officielles », même calcul (`forme.py` l. 236 ; seul
  changement du fichier : n'afficher que les étapes vues). Il reste donc deux comptes différents (badge et texte du
  modèle), plus un sous un autre mot ; le mot « fiches » n'est plus partagé que par le badge et le texte. Non mesuré
  en séance sur `main`.
- **La preuve de C2** (« 21 mentions de master ») vient de l'ancienne phrase de `suites` ; la table de `main` la remplace
  par « {n} masters possibles » (l. 69), qui porte toujours le compte : la même lecture resterait possible.

## 2. Déjà fait ailleurs ?

Inventaire du backlog (`docs/couverture/BACKLOG.md`) et des lots passés, famille par famille. Rien ne couvre déjà les
mécanismes proposés ; plusieurs items voisins sont ouverts.

| Famille d'erreur | Déjà au backlog | Ce qui n'y est pas |
|---|---|---|
| Compteurs de fiches | B371 (F1, à confirmer : « ce que `fiches` compte exactement : non relu »), B25, B99, B334, B810 (fermé) | La réponse à B371 (section 3, C6) et la divergence entre les trois compteurs |
| Action ou état annoncé | Rien. Voisins B400, B410 ; le contrôle C7 de `docs/memoire/PROTOCOLE-mesure-fin.md` vérifie les ids, pas le texte | État de « Ma liste » écrit par le modèle |
| Insertion, périmètre et dénominateur | B415, B93, B111 (à confirmer), B496, B543, B575, B647 (fermés), B801, B542, B582, B587, B59 | Deux dénominateurs pour une même ligne entre panneau et conversation |
| Vocabulaire de chance | B800 (F1 ouvert), B484 (fermé), B802, B112, B38 | « vœu sûr », « filet », « le sûr », « confortable » |
| Moyenne et mention | B49 (F1 ouvert), B401 (fermé) | La conversion moyenne vers mention |
| Apprentissage, recherche de contrat | Rien. Voisins B490, B784, B805, B489 | La définition de la source et sa note sur la saisie du contrat |
| Identité de la formation | B142, B639, B337, B591, B631, B635, B516, B581, B733 (fermé), B760, B761, B763 | Mauvaise fiche désignée sous un nom voisin (C2) |
| Écoles des concours | B771, B794 (fermés), B793, B619, B626, B614, B573, B597 | « 12 écoles » pour « 12 écoles ou voies d'école » |
| Fautes du modèle | B414, B70, B52, B474, B417, B590, B584, B621, B35 | Mots inventés (« publiches », « SALIRE ») et leur compte |
| Chiffres dérivés | B96 (F1 ouvert, décision de Matteo attendue), B798, B13, B90, B279 | Chiffre d'une voie attaché à deux voies (Emma) |

## 3. Les 9 contradictions

Liste : point 4 de `synthese.md` (10 cas, 9 en regroupant les deux cas de compteurs). Classement : **donnée** (la base
diffère de la source), **rendu** (le texte fabriqué par le code, côté moteur ou site, induit l'écart), **modèle** (le
texte du modèle seul).

| # | Séance, heure | Ce qui se contredit | Rejeu et source | Classement |
|---|---|---|---|---|
| C1 | Yanis, 20:37:15 et 20:49:45 | BTS Gestion de la PME en apprentissage, Bobigny (`psup_app:46220`) : « 94 candidats pris qui cherchaient encore leur employeur », puis « 0 proposition d'admission [...] personne n'a donc reçu de proposition » | Officiel 2025 (`fr-esr-parcoursup-apprentissage`) : 20 places, 94 vœux, 94 « en recherche de contrat », 0 proposition. Base égale. `lire_fiche` rend les deux chiffres sans la définition de la source ni sa note : « une proposition d'admission en apprentissage requiert la saisie sur Parcoursup du contrat signé [...] saisie parfois incomplète » | **Rendu** : la sortie d'outil n'emporte pas la définition ; le modèle comble le vide différemment à chaque fois |
| C2 | Karim, 20:14:59 (et 20:18:49) | « Sous son nom officiel, la licence info parcours éco-gestion de Lyon 2 est la licence MIASHS » | Officiel : `psup:35455` « Licence Informatique, Économie et gestion », 32 places, 22 %, distincte des MIASHS ; `psup:35342` « Licence Économie et gestion, Informatique », 60 places, 28 % (donc 20:18:49 est vrai). La phrase d'attente « 21 mentions de master » correspond à `suites` sur une MIASHS (`psup:35316` : 21), pas à `psup:35455` (41) | **Modèle** (mauvaise fiche désignée). Rendu en second : les deux licences portent le même titre « Licence - Informatique · Bron » dans la liste des fiches lues (capture `karim/pont/karim/019-question.png`) |
| C3 | Théo, 19:31:58 (Mes possibilités 19:37:39) | « C'est fait : [Bourg et Valence] sont dans ta liste, avec le BUT de Villeurbanne et les licences lyonnaises déjà citées » ; Mes possibilités montre 2 cartes | Écran : deux lignes « Ajouté à votre liste : BUT - Informatique » (le code du site les écrit depuis `liste_ajouts`). `ma_liste` ne renvoie que « id : ajouté à Ma liste » par id (`src/v2/memoire.py`, `executer_liste`), jamais la liste | **Modèle** (état inventé). L'ajout demandé est fait ; c'est le contenu affirmé qui est faux |
| C4 | Léa, 20:24:25 à 21:03:13 | « personne ne peut te donner tes chances », puis « vœux sûrs », « filet absolu », « le sûr », « très confortable avec 15,5 » | Consigne v12 l. 24 interdit « tes chances », l. 12 « une moyenne [...] jamais un verdict » ; « sûr », « filet » n'y sont pas nommés. Compte en section 6 | **Modèle** (consigne muette sur ces mots, aucune garde de code) |
| C5 | Léa, 20:17:05 | « La mention très bien demande 16/20 [...] À 15,5, tu es en mention bien » | Seuils exacts (règle du bac), mais absents du corpus servi (`data/procedures`, fiches) : non adossés ; et une moyenne de lycée convertie en mention prévue, contre la consigne l. 12 | **Modèle** |
| C6 | Yanis, 20:51:02 ; Léa, 20:24:25 | Texte « regardé les 20 plus proches », badge « D'après 16 fiches officielles », attente « Je lis 5 fiches » puis « encore 5 » ; Léa : badge 44, texte « 11 classes dont j'ai pu lire le profil » | Badge = `len(porteuses \| designees)` (`src/api/forme.py` l. 236, fonction `verification`) : fiches portant un chiffre adossé ou désignées, pas fiches lues. « Je lis N fiches » compte les lectures d'un appel. Le texte est un troisième compte. Répond à la question de B371 | **Rendu** (trois compteurs, un seul mot « fiches ») |
| C8 | Sarah, fiche 20:02:25, conversation 20:06:16 | Fiche du master Marketing stratégique et digital, Tours : « 40 % en emploi 12 mois après » ; Claire : « 32 diplômés [...] 38 % » | Officiel InserSup, Université de Tours, master MARKETING, VENTE, promotion 2024, ensemble : 30 sortants, 2 poursuivants, 12 en emploi salarié, taux 40,0 %. 40 % = 12/30 (sortants), 38 % = 12/32 (suivis) | **Rendu** : deux dénominateurs (voir C9) ; le panneau ne dit pas que la ligne couvre toutes les spécialités du master |
| C9 | Théo, conversation 19:29:39 et 19:31:02, fiche 19:43:48, effet 19:44:26 | Fiche du BUT de Bourg : « 59 % en emploi 12 mois après » ; Claire : « 141 diplômés suivis, 18 % » | Officiel InserSup, Lyon 1, BUT INFORMATIQUE, promotion 2024 : 44 sortants, 97 poursuivants, 26 en emploi, taux 59,09 %. 59 % = 26/44, 18 % = 26/141. Ligne de l'université entière (Villeurbanne et Bourg), que le panneau donne pour Bourg. L'élève compare 59 % et 18 % comme deux faits | **Rendu**. Conversation : trois parts sur les suivis, décision de Matteo 15782 du 18/11 (`src/v2/outils.py`, `phrase_trois_parts`). Panneau : taux sur les sortants (site `src/lib/clairiere/fiche.ts` l. 303, champ `taux_emploi_salarie_fr_12m` de `src/api/fiches.py` l. 77). La décision n'a pas été portée au panneau |
| C10 | Hugo, 21:10:59 et 21:12:44 | « Concours commun Mines-Ponts : 579 places, 12 écoles », puis « 12 écoles ou voies d'école » | `suites psup:8974` rend « Concours Commun MINES-PONTS (12 écoles ou voies d'école ...) » ; même forme pour INP (48), Mines-Télécom (29) | **Modèle** (qualificatif retiré). Le doublon « Banque épreuves CCINP » et « Concours Commun INP » de Léa et Hugo est fidèle à SCEI : ce n'est pas une erreur |

Compte : **donnée 0, rendu 4 (C1, C6, C8, C9), modèle 5 (C2, C3, C4, C5, C10)**. C7 de la synthèse (compteurs de Léa)
est rangé dans C6.

Autres contradictions des grilles, non rejouées dans ce lot (temps) et donc pas classées : Inès D6 (coût du BUT), Emma D4
(formations proches de la kiné), Manon D5 (classement des masters) et D6 (insertion de la fiche Data Sciences), Léa D4
(Chaptal change de catégorie), Hugo D5 et D7, Inès D2 (titre de conversation qui invente une ville). Elles restent dans
les grilles ; Manon D6 relève probablement du même mécanisme que C8 et C9 (supposé, non rejoué).

## 4. Les 20 chiffres

Règle : `REGLE-20-chiffres.md`, commitée (8d81b9e7) avant le tirage (1867920a, `tirage.json`) et avant tout contrôle.
73 candidats au total ; tirage tour par tour.

| # | Élève, heure | Chiffre | Objet | Base (rejeu) | Source officielle | Verdict |
|---|---|---|---|---|---|---|
| 1 | Emma, 21:00:11 | 4 % | Admis en kiné, néo-bacheliers 2022 en PASS ou LAS | `sante_chaine.json` : PASS 4,16, LAS 4,39 | SIES NF 31, nov. 2025, tableau 1 : 4,2 (ensemble), 4,2 (PASS), 4,4 (LAS) | juste |
| 2 | Hugo, 21:09:45 | 4 % | Taux d'accès MPSI Louis-le-Grand | 4 % | `fr-esr-parcoursup` 2025, `cod_aff_form` 8974 : 4 | juste |
| 3 | Inès, 20:04:49 | 50 formations | Phrase d'attente, résultats d'une recherche | non rejoué | aucune (compte interne) | invérifiable |
| 4 | Karim, 20:04:27 | 16 % | Taux d'accès BUT info Villeurbanne Doua | 16 % | 8275 : 16 | juste |
| 5 | Léa, 20:15:47 | 4 % | Taux d'accès MPSI Louis-le-Grand | 4 % | 8974 : 4 | juste |
| 6 | Manon, 20:36:19 | 30 % | Taux d'accès BUT info Nantes (Carquefou) | 30 % | 5482 : 30 | juste |
| 7 | Sarah, 19:52:27 | 168 places | BUT TC Tours | 168 | 4870 : 168 | juste |
| 8 | Théo, 19:30:24 | 16 % | Taux d'accès BUT info Villeurbanne Doua | 16 % | 8275 : 16 | juste |
| 9 | Yanis, 20:34:21 | 20 places | BTS GPME apprentissage Bobigny | 20 | apprentissage 46220 : 20 | juste |
| 10 | Emma, 21:09:37 | 111 formations | Phrase d'attente, résultats d'une recherche | non rejoué | aucune (compte interne) | invérifiable |
| 11 | Hugo, 21:09:45 | 6 % | Taux d'accès MPSI Henri-IV | 6 % | 8964 : 6 | juste |
| 12 | Inès, 20:05:48 | 96 places | BUT info Bordeaux Gradignan | 96 | 4345 : 96 | juste |
| 13 | Karim, 20:04:27 | 125 places | BUT info Villeurbanne Doua | 125 | 8275 : 125 | juste |
| 14 | Léa, 20:15:47 | 8 275 candidats | MPSI Louis-le-Grand | 8275 | 8974 : `voe_tot` 8275 | juste |
| 15 | Manon, 20:36:19 | 2351 candidats | BUT info Nantes | 2351, défini « fiche publique, fin de phase principale » | 5482 : `nb_voe_pp` 2351 (`voe_tot` 2397) | juste, avec sa définition |
| 16 | Sarah, 19:52:27 | 24 % | Taux d'accès BUT TC Tours | 24 % | 4870 : 24 | juste |
| 17 | Théo, 19:30:24 | 4997 candidats | BUT info Villeurbanne Doua | 4997 | 8275 : 4997 | juste |
| 18 | Yanis, 20:34:53 | 50 % | Emploi 12 mois, BTS GPME, apprentis de ce CFA (fiche du site) | InserJeunes cumul 2023-2024 | `fr-en-inserjeunes-cfa-formation_fine`, UAI 0932750J : `taux_emploi_12_mois` 50, poursuite 46 | juste |
| 19 | Hugo, 21:09:45 | 84 % | Taux d'accès MPSI Bellevue (Fort-de-France) | 84 % | 11783 : 84 | juste |
| 20 | Inès, 20:05:48 | 24 % | Taux d'accès BUT info Gradignan | 24 % | 4345 : 24 | juste |

**18 justes, 0 faux, 2 invérifiables.** Les deux invérifiables sont des comptes de résultats de recherche dits dans les
phrases d'attente : aucune source officielle ne les porte ; les rejouer demanderait de connaître les arguments exacts de
la recherche, que le journal ne garde pas (section 7).

Hors tirage, relevé en le contrôlant : la phrase qui porte le chiffre 1 dit aussi « près d'un inscrit sur deux (47,5 %) »
pour les « néo-bacheliers 2022 inscrits en PASS ou LAS ». 47,5 % est le taux du **PASS seul** ; PASS et LAS ensemble :
40,1 % (SIES, tableau 1). L'outil range ce taux sous « Observé, PASS » (`src/v2/sante.py` l. 411) : c'est le modèle qui
l'attache aux deux voies (lecture du code ; l'appel exact de la séance n'est pas rejouable).

## 5. Fautes de frappe du modèle

Méthode : `fautes.py` relève les mots des 65 réponses absents d'un lexique tiré des textes du dépôt (fiches Onisep
textualisées, pages de procédure, base servie, consigne v12, documents du dépôt, messages des élèves joués) : 81
candidats, revus un par un. Les noms propres (ENSEIRB, EOST...), conjugaisons et mots rares mais corrects sont écartés.

**Fautes du modèle : 7 dans 65 réponses** (6 sûres, 1 néologisme), en 5 séances :

| Élève, heure | Faute | Correct |
|---|---|---|
| Karim, 20:04:01 | « 14 formations publiches » | publiques |
| Yanis, 20:35:29 | « LE SALIRE D'UN APPRENTI » | SALAIRE |
| Léa, 20:34:40 | « tu présent exactement les mêmes concours » | présentes |
| Hugo, 21:15:44 | « pour ta plan B » | ton plan B |
| Léa, 21:00:05 | « tes 7 MPSi » | MPSI |
| Léa, 20:31:12 | « le tier réaliste des MPSI » | tiers |
| Hugo, 21:10:59 | « écoles visables » | néologisme (visées, accessibles) |

À part, **36 scories qui ne sont pas du modèle** : « 7 formation s » (24 fois) et une espace avant un point ou une virgule
(12 fois : « BUT - Informatique . », « Polytech Sorbonne , Paris »). Elles tombent toutes à une frontière d'éléments du
site : le compteur des cartes est écrit `{liste.length} formation{liste.length > 1 ? "s" : ""}`
(`src/components/clairiere/conversation/Cartes.tsx` l. 153, site lu au commit 69214c0) et la ligne d'ajout
`{nomDe(...)}.{" "}` (`SousLaReponse.tsx` l. 170). Supposé : le pont qui lit l'écran insère une espace entre deux nœuds
de texte, et l'élève réel ne la voit pas. Non établi : aucune des captures relues ne montre ces zones (elles sont sous la
ligne de flottaison). Mesure : une capture pleine page au prochain passage du pont, gratuite.

## 6. Les causes supposées, une par une

| Cause supposée | Verdict | Compte |
|---|---|---|
| Action annoncée non faite | **Non confirmée** | 0 action annoncée et non faite parmi les cas mesurables. 1 état inventé (C3 : l'ajout est fait, la liste décrite est fausse). Sur 5 réponses qui décrivent le contenu de la liste (Karim 20:24:03, Sarah 20:06:16, Théo 19:31:58, Yanis 20:51:02, Léa 21:03:13), 1 fausse établie, 4 non vérifiables (la mémoire servie n'est pas dans le journal). Les 6 « Tu veux que j'ajoute » sont des offres, pas des annonces |
| Totaux calculés par le modèle | **Non confirmée** comme cause des 9 | Les compteurs qui divergent (C6) sont trois compteurs du code. Le modèle a converti une moyenne en mention (C5) et retiré un qualificatif (C10) ; aucun total calculé par lui n'est en cause dans les 9 |
| Vocabulaire de chance malgré la consigne | **Confirmée, sous une autre forme** | « tes chances » : 5 fois, dont 4 en négation conforme (« pas tes chances ») et 1 affirmative (Théo 19:35:04 : « Ce qui maximise tes chances »). Mots de pari que la consigne ne nomme pas : 19 fois dans 8 réponses (Léa 15, Théo 3, Emma 1) : « vœu(x) sûr(s) » 7, « filet » 6, « le sûr », « du plus sûr », « confortable », « à l'aise », « ticket d'entrée », « tentable » |
| Fautes de frappe du modèle | **Confirmée** | 7 dans 65 réponses (section 5) |

## 7. Établi, non établi, et la mesure la moins chère

**Établi (mesure citée)** : les 20 verdicts (section 4) ; les classements de C1, C2, C8, C9, C10 (rejeu sur le code et
la base servis, et source officielle) ; C6 par lecture du code (`forme.py` l. 236) ; les comptes de vocabulaire et de
fautes (scripts du dossier, sur les 65 réponses).

**Non établi** :
1. **Les appels réels.** Le journal Railway ne garde par tour que des compteurs (outils : N, latences, secours), ni les
   appels ni leurs sorties. Les rejeux de ce lot rejouent le même code sur la même base, pas les appels du modèle. C2 est
   classé par une phrase d'attente (« 21 mentions de master »), C3 sans savoir quels appels de `ma_liste` ont eu lieu, le
   « 47,5 % » d'Emma par lecture du code.
   **Mesure la moins chère** : journaliser par tour, pour chaque appel d'outil, le nom, les arguments, les ids rendus et
   une empreinte de la sortie (F4, code à écrire, 0 USD de modèle ; la séance simulée suivante en produit la trace).
2. **Le contenu de la mémoire servie** au moment des 4 descriptions de liste non vérifiées (section 6). Même mesure, plus
   l'état de « Ma liste » au début du tour.
3. **Les scories du pont** (section 5). Mesure : capture pleine page, gratuite.
4. **Les contradictions des grilles non rejouées** (fin de la section 3). Mesure : même méthode que ce lot, gratuite,
   environ une heure par cas.

Rien de ce qui précède ne demande un appel payant.

## 8. Mécanismes de correction proposés (sans code)

Aucun ne rallume le vérificateur ; aucun n'est une retouche de consigne.

**M1. Une définition et un dénominateur par indicateur, portés par le code sur toutes les surfaces.** Le chiffre
voyage avec ce que la source dit qu'il mesure, au même endroit pour la conversation, le panneau, les cartes et le badge :
« en recherche de contrat » avec sa définition et la note officielle sur la saisie du contrat (C1) ; un seul dénominateur
d'insertion, avec le périmètre (« Université Claude Bernard - Lyon 1, tous sites ; master, toutes spécialités ») sur le
panneau comme dans la conversation (C8, C9) ; « écoles ou voies d'école » comme unité indivisible (C10) ; un nom distinct
pour chaque compteur (« fiches citées », « fiches lues ») (C6).
Couvre 5 des 9 (C1, C6, C8, C9, C10). Ampleur : moyenne (sortie de `lire_fiche` et de `suites`, `forme.py`, site
`fiche.ts`, `Cartes.tsx`). Risque : choisir le dénominateur unique est une décision de Matteo (la 15782 a choisi les
suivis pour la conversation ; le panneau suit l'officiel) ; textes plus longs sur le panneau ; à vérifier sur les fiches
déjà relues.

**M2. L'état de « Ma liste » est écrit par le code, jamais par le modèle.** Après un mouvement, la phrase de
confirmation et le contenu de la liste viennent du code (le site écrit déjà « Ajouté à votre liste » depuis
`liste_ajouts`) ; `ma_liste` rend au modèle la liste complète après mouvement, avec le nom d'établissement et le
parcours, pour qu'il n'ait rien à deviner ; les titres de ligne et de carte portent site et parcours (« BUT - Informatique »
deux fois chez Théo, « Licence - Informatique · Bron » deux fois chez Karim).
Couvre C3, et la part rendu de C2. Ampleur : faible à moyenne (`memoire.py`, `outils.py`, `SousLaReponse.tsx`). Risque :
une phrase en double si le modèle décrit encore la liste (à mesurer au premier banc).

**M3. Un relevé lexical déterministe du rendu, en observation d'abord.** Une liste fermée, tenue dans le code : mots de
pari (« vœu sûr », « filet », « le sûr », « confortable », « ticket d'entrée », « tes chances » hors négation),
conversions interdites (« tu es en mention »), et le lexique de `fautes.py` pour les mots inconnus. Phase 1 : compter et
journaliser par tour, sans rien changer au texte, pour avoir la fréquence en prod. Phase 2, sur décision : remplacer par
un vocabulaire fixé (« vœu au taux d'accès le plus haut de ta liste ») ou bloquer la phrase.
Couvre C4, C5 et les fautes. Ampleur : faible (phase 1). Risque : faux positifs du lexique (81 candidats pour 7 fautes ici)
; une réécriture automatique (phase 2) peut casser une phrase, d'où l'observation d'abord.

C2 (mauvaise fiche désignée) n'est couvert qu'en partie (titres distincts, M2) : la désignation reste un choix du modèle.
La trace des appels (section 7, point 1) est le préalable des trois : sans elle, on ne saura pas si un correctif a agi.

## 9. Reports au backlog et réglages de prod

- `scripts/reglages_prod.env` : la ligne `ORIENTIA_CERVEAU_RELANCE=1` (relance allumée en prod le 03/12 ; lue le 03/12
  dans le `/health` public de prod, champ `v2.cerveau.relance` = 1) **n'est pas ajoutée par ce lot**. Avec elle,
  `tests/api/test_garde_version.py::test_reglages_prod_rendent_les_trois_valeurs_de_la_prod` rougit (« réglage relance
  du cerveau : local 1 / prod None ») : le test compare au `/health` de prod du 28/11, d'avant la relance. La corriger
  demande un fixture et deux tests neufs, hors de l'exception de l'ordre. Porté en B846 (ouvert), avec la petite PR à
  faire.
- Les 4 pistes de vitesse non essayées, classées sans suite par Matteo (16405), source
  `~/projets/clairiere/ref/recherche-vitesse-2026-12-03/RAPPORT.md` : `reasoning_effort` « high » explicite (piste 1),
  course Scaleway en parallèle (piste 4), Priority Tier Mistral (piste 5), fiches affichées tôt (piste 7).
- Items neufs B832 à B850, **numéros à confirmer par Jarvis** : voir la section « Lot 3, la vérité des réponses » du
  backlog.

## 10. Fichiers du dossier

- `REGLE-20-chiffres.md`, `tirage_20.py`, `tirage.json` : règle, script et tirage (commits antérieurs aux contrôles).
- `reponses.py` : extraction des 65 réponses. `fautes.py` : relevé des mots inconnus.
- `outils/` : `rejeu.py`, `panneau.py` (à lancer depuis un export de `169226ec`), `q.py`, `psup.py`, `insersup.py`.
- Les sorties (`reponses.json`, `fautes_candidats.json`) ne sont pas commitées : elles se refont en quelques secondes.
