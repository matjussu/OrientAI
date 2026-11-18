# Relecture de l'affichage de la prod : étape 3, mesure et classement

Ordre 2026-11-17-2011, lot 1, go de Matteo 15656. Rédigé par Claudette 1 le 17/11/2026, avant toute correction.
**Rien n'est corrigé.** Ce rapport attend le retour de Jarvis sur le classement.

## 0. Ce qui a été fait

1. **Étape 1 : les sorties.** `docs/catalogue/revue/relecture_prod.py` (commit 277e8344) a produit les sorties exactes des
   outils de Claire.
   - 30 familles couvrent les 34 895 fiches servies, plus 4 familles d'outils.
   - Base servie : `0cf2d76283bc`. Code : `src/` d'origin/main 6f0c6b1a, identique à celui de 09ba8d58.
   - Sorties dans `~/projets/_orientai-ref/relecture-prod-2026-11-18/`.
2. **Étape 2 : la relecture.** Huit relecteurs indépendants lancés par Jarvis ont rendu 147 constats bruts.
   - Jarvis les a regroupés en 19 mécanismes (`~/projets/_orientai-ref/relecture-prod-2026-11-18-constats/SYNTHESE.md`).
   - **Le témoin de l'instrument a été trouvé.** B467, psup:9555, imposé au cas limite « alternance » des BTS sans être
     signalé, a été relevé par G1-09.
3. **Étape 3 : ce rapport.** Chaque mécanisme a été remesuré sur la base servie, en lecture seule.
   - Pour chacun : donnée ou affichage, ligne de code en cause, motif d'un éventuel choix délibéré (git log, contrats,
     décisions), classement, correction par mécanisme.
   - Détail complet, un fichier par mécanisme : `docs/catalogue/revue/relecture-prod/M1.md` à `M20.md`. Scripts et sorties
     brutes : `relecture-prod/mesures/`.
   - Les scripts prennent la base en argument : `python <script> <base> [ids.json] [catalogue.csv]`.
   - Les chiffres de M1, M2, M4, M7 et M11 ont été rejoués une seconde fois, à l'identique (17 357, 18 064, 1 732,
     24 127, 26 469).
   - Limite : `M11_M6_outils_masse.py` s'arrête sur une erreur après avoir écrit ses comptes. Les comptes cités sont ceux
     de son `.out`.
4. **M20 est un défaut neuf**, vu en passant à l'étape 3 et que les relecteurs n'avaient pas relevé.

Classement, tel que l'ordre le demande :
- **bloquant** : une affirmation fausse sur laquelle un élève peut agir ;
- **à corriger** : trompeur ou inexact, sans décision fausse directe ;
- **mineur** : forme, jargon, compte décalé.

Pour la colonne « geste » :
- **moteur** : `src/v2` ou `src/eval/format_d.py` seulement, le `src_v2_sha` change ;
- **base** : reconstruction de la base, donc le train 2 ou une base intermédiaire.

## 1. Vue d'ensemble, classée par fiches touchées

| # | Défaut | Fiches touchées (mesure) | Classement | Donnée ou affichage | Posé exprès ? | Geste | Décision requise |
|---|---|---|---|---|---|---|---|
| M11 | `suites` répond « aucune suite connue (seules les licences en maths, info, éco...) » | **26 469** fiches, dont 11 004 à qui `lire_fiche` donne des poursuites Onisep ; 8 360 masters | **bloquant** | affichage | non : phrase périmée depuis les lots de domaines | moteur | contrat de `suites` à étendre aux poursuites Onisep |
| M7 | `comparer` écrit « sans objet » pour un coût inconnu, gratuit ou en fourchette ; comparaison muette sur les fiches univ | **24 127** fiches (11 554 coût inconnu, 11 802 apprentissage gratuit, 258 fourchettes, 513 coût total seul) ; 1 399 univ sans aucune ligne | **bloquant** (coût), à corriger (univ) | affichage | non (B77 n'a traité que le coût absent partout) | moteur | non |
| M2 | Chiffres présents en base (open data 2025) affichés « non disponible (page publique non relevée) » | **18 064** fiches (10 377 Parcoursup, 7 687 masters) | à corriger | les deux (règle par champ en base, filtre moteur) | **partiel** : masquage voulu (Matteo 10744 à 10755, concordance du 25/09), mais « quand la page affiche l'équivalent » ; sans page relevée, il cache le seul chiffre | base | **oui** : repli open data par fiche, ou relevé des pages (B185) |
| M1 | « Existe en alternance : non » nu | **17 357** fiches (10 348 Parcoursup, 7 009 masters) ; la base le contredit sur au moins 759 (572 masters à jumelle en alternance, 187 coûts qui parlent d'apprentissage) | **bloquant** | affichage | **partiel** : la valeur 0 est voulue (contrat B, 4 b, Matteo 10584), le contrat exige de dire le critère, le rendu le perd | moteur | non, si le critère est dit ; oui pour passer à « non disponible » |
| M9 | Définitions fausses : taux d'accès lu « ont reçu une proposition », « admis dès l'ouverture » lu « ont accepté » | **13 569** fiches (taux), **13 181** (part dès l'ouverture) ; 9 352 sur 13 170 taux à 5 points ou plus de leur lecture fausse | à corriger | donnée (`champs_etape_c.csv:2`, `:9`), affichage (`format_d.py:64`) | non | base | consigne v11 (ligne 24) : lot de consigne, hors de ce lot |
| M19 | Jargon interne recopiable ; « N autres chiffres » faux d'une unité | « table insertion_ligne » sur 13 668 fiches ; « page publique non relevée » sur 29 826 ; « étape B-1 » sur 8 167 masters ; compte décalé partout | mineur | les deux | non (le compte : `outils.py:2127`, sans motif) ; les marqueurs [[id]] sont voulus | base + moteur | non |
| M20 | En-tête « Paris (None) » | **8 283** fiches (8 154 masters, 128 univ, 1 Parcoursup) | mineur | les deux (`lieu.departement` vide ; `format_d.py:119`) | non | moteur | non |
| M12 | Durée et niveau | 4 896 durées nationales posées sur la fiche ; 619 CS « bac + 1 » ; **15** doubles diplômes de Sciences Po rattachés au bachelor de 3 ans | **bloquant** (les 15), à corriger (le reste), mineur (15 types sans ligne Diplôme) | donnée (`graphe_metiers.py:601`) et affichage | non (le rendu de B16 a été conçu pour 82 fiches) | base (15) + moteur | non |
| M6g, M6b, M6e | La ligne de liste et l'en-tête de `comparer` ne disent ni le type ni la spécialité | 3 799 fiches indiscernables (2 324 séparables sans toucher la base) ; **388** LAS homonymes d'une licence, dont 373 sans marque santé ; 75 bachelors rendus « école d'ingénieur » | **bloquant** (LAS), à corriger (le reste) | affichage | partiel : que « licence » rende aussi les LAS est voulu (`DEPLIAGE_TYPES`, 23/09), pas de le taire à l'écran | moteur | non |
| M3 | Alternance « oui » par la seule commune (= **B467**) | **292** fiches au « oui » par commune seule ; 104 à liste mêlée ; 3 564 liens par commune contre 2 597 par établissement | **bloquant** (292), à corriger (104) | affichage | partiel : le rattachement par commune est voulu (contrat B5), pas sa présentation | moteur | non |
| M14 | Un master dit « formation minimale » de métiers accessibles à bac + 2, 3 ou 4 ; comptes « N formations minimales » qui ne se recoupent pas | **228** liens, exposés sur **2 960** licences ; 407 liens rejetés comptés dans N ; 1 148 fiches à métier listé plusieurs fois | **bloquant** (228), à corriger (N), mineur (doublons) | affichage | partiel : le terme vient du contrat Métiers v0.6 ; aucune règle de niveaux pour les masters (15603 ne couvre que les licences pro) | moteur ; base pour une règle de niveaux | oui pour une règle de niveaux des masters ; la formulation de N touche à T-METIER-REJET-CACHE |
| M4 | « formation non sélective » posé par défaut sur les apprentissages neufs du catalogue 2026 | **1 732** fiches (1 200 BTS, 268 titres pro, 189 autres) ; la source dit « épreuves de sélection » pour 200 et rien pour 1 532 | **bloquant** | donnée (`alternance.py:186-187`) | non : contredit « rien n'est deviné » de `session_catalogue.py` | base | Jarvis : masque moteur d'ici le train 2, ou attendre |
| M8 | Pourcentages sur zéro ou sur une poignée d'admis, sans effectif | **1 583** fiches à moins de 10 admis (82 à zéro) ; 176 « 0 % » de structure | à corriger | les deux | partiel : l'effectif est caché exprès (concordance du 25/09), motif caduc sans page relevée, comme M2 | base + moteur | oui, avec M2 |
| M6h, M6a | `trouver_formation` : l'intitulé exact passe derrière une voisine ; une fiche introuvable par son nom ; « œ » perdu dans le chemin santé ; compte des LAS « à cet endroit » national | 1 000 fiches derrière une voisine au même score ; 11 sur 1 500 tirées absentes de leur propre recherche ; **31** PASS et LAS introuvables à Schœlcher ou Vandœuvre ; « 463 LAS » à chaque demande de PASS sans commune | **bloquant** (œ, compte national), à corriger (ordre, coupure) | affichage (`sante.py:50`, `outils.py:2341`) | non | moteur | non |
| M10 | Chaînes de procédure tirées du code, servies hors de leur cible | **36** écoles d'art privées ou à diplôme propre « grade de licence / master » ; 463 LAS (point 6 = PASS seul) ; 442 travail social (« quatre » diplômes, ils sont cinq) ; 321 CPGE de voies non relues ; 330 DN MADE et 57 DNA aux règles croisées ; 49 IEP | **bloquant** (écoles d'art), à corriger (LAS, travail social, CPGE), mineur (DN MADE/DNA, IEP) | texte de chaîne et ciblage (`chaines_l4.py:25`) | partiel : rattachement par type voulu (B220, B278), son extension aux privées jamais décidée ; chaîne CPGE générique voulue (B212) | moteur | non |
| M5 | Coût : montant dit « du cycle » sans période dans la source ; montant sous condition montré nu | **590** fiches « du cycle » (faux prouvé sur 3, supposé sur 389 textes nus) ; **77** montants sous condition ; 191 fourchettes « par an » non lues ; 33 doubles cursus | **bloquant** (590 et 77), à corriger (le reste) | donnée (`couts.py:113-155`, `champs_etape_c.csv:44`) | non pour « du cycle » ; oui pour le coût hors de l'essentiel (Matteo 10783) et les doubles « non disponible » (train 1) | base | non ; le coût dans l'essentiel et le taux réduit des doubles relèvent de Matteo |
| M17 | Santé : places et phrases | 745 PASS/LAS « sauf la kinésithérapie » hors contexte ; 745 libellés de taux sans la voie ; 463 odontologie 2,1 contre 2,2 ; **214** « voie LAS » = LAS 1 + LAS 2/3 ; 106 totaux qui ne font pas la somme ; 25 « non indiqué sur la fiche » sans page lue ; 13 Lille 2026 avec un lien vers 2027-2028 ; réforme 2027 absente des recherches | à corriger (places, kiné, filières, réforme, Lille), mineur (arrondi, libellés, totaux) | base (places, Lille) et moteur (phrases) | partiel : l'addition est voulue à la collecte (`somme_de`), pas son affichage sans détail | base + moteur | non |
| M6c, M6d | Types filtrables mal bornés : « cs » incomplet, « titre_pro » pollué | **442** CS absents du type « cs » (Albi : 0 au lieu de 4) ; 373 fiches « titre_pro » qui ne sont pas des titres professionnels, dont 4 DEUST | **bloquant** (cs), à corriger (titre_pro) | donnée ou définition (`base_c/outils.py:35`) | oui pour la définition de « cs » (B26, Matteo 11929, quand il y avait 82 CS) ; rangement L4 voulu, pas le nom | base, ou moteur par l'intitulé de type | **oui** pour redéfinir « cs » |
| M15 | Insertion | **142** BTS à deux lignes de même libellé et de chiffres différents ; 350 motifs « InserSup ne publie pas », rattachement manqué établi sur 2 seulement ; 6 écoles vétérinaires classées « paramédical » | à corriger (142), mineur (6) | donnée | non | base, après lecture des deux codes | non |
| M16 | Ville affichée contredite par les coordonnées | **42** fiches à plus de 30 km de leur commune, dont 25 hors outre-mer | à corriger | donnée (`base_etape_c.py:705-732`) | non | base, après relecture des 25 | non |
| M13 | « nouvelle au catalogue 2026 » sur des formations anciennes | **26** prouvées (chiffres 2023 ou 2024 en base) ; jusqu'à 245 supposées par leur code (217 en apprentissage, invérifiables faute d'historique chargé) ; 44 alternances datées 2025 sur des fiches neuves | à corriger (26), mineur (44) | donnée | partiel : le libellé « nouvelle » a été décidé (Jarvis, 17/11, 51da2e22), le cas « absente seulement de 2025 » jamais | base | non |
| M18 | Dauphine | 26 fiches sur 55 « en apprentissage » aussi en formation initiale ; 101 dates sur 101 sans année ; intitulés d'UE (148 fiches) et noms de métiers (34) jamais rendus, seulement leur nombre | à corriger | affichage surtout (`sites_universite.py:255`, `format_d.py:127-130`) | non : le contrat Dauphine demande ces textes | moteur | non |
| M6f | « 0 résultat à tort » (G8-08) | **0** : faux positif. Une fiche M2 était cherchée avec l'outil post-bac ; `chercher_masters` la trouve | sans objet | - | - | - | - |

## 2. Bloquants, par ordre de grandeur

Tous ont une correction par mécanisme. Aucune ne passe par un cas particulier ni par la consigne.

1. **M11, `suites` (26 469 fiches).** Hors de l'annexe des licences, rendre les poursuites Onisep de la fiche, déjà
   calculées pour `lire_fiche`.
   - Sans poursuite, dire ce que l'outil couvre, à partir de la liste lue dans la base, au lieu de la phrase figée.
   - Moteur. Le contrat de `suites` change : à faire valider.
2. **M7, `comparer` (24 127 fiches).** Une ligne de coût reprend l'état que `lire_fiche` donne déjà : non disponible
   avec sa raison, gratuit pour l'apprenti, fourchette, coût total.
   - « Sans objet » est réservé aux notions qu'aucune ligne de la fiche ne porte.
   - Une fiche sans aucun champ comparable reçoit une phrase qui le dit.
   - Moteur.
3. **M1, « alternance : non » (17 357 fiches).** Rendre le critère du contrat B au lieu du « non » nu : « aucune entrée en
   apprentissage en 1re année dans le jeu Parcoursup 2025, dans cet établissement ou sa commune ».
   - Masters : « cette entrée MonMaster n'est pas celle de l'alternance », plus la jumelle quand elle existe.
   - Définition choisie selon l'espace de la fiche.
   - Moteur.
4. **M6b, LAS sous le nom d'une licence (388 fiches).** Même geste que M6g et M6e : la ligne de liste et l'en-tête de
   `comparer` portent le type quand il diffère de ce que l'intitulé laisse lire, et la spécialité quand elle distingue
   deux fiches. Moteur.
5. **M3 = B467 (292 fiches).** « Oui » seulement par un lien du même établissement. Sinon, « le même diplôme existe en
   apprentissage dans la commune, dans d'autres établissements », et chaque ligne marquée. Moteur.
6. **M14, master « formation minimale » (228 liens sur 2 960 licences).** Rendre le niveau d'accès Onisep de chaque
   métier.
   - Sous bac + 5 : « le master figure parmi les formations d'accès citées par l'Onisep », jamais « est la formation
     minimale ».
   - Moteur. Une règle de niveaux pour les masters, comme R1 pour les licences pro, se fait sur décision de Matteo.
7. **M4, « non sélective » par défaut (1 732 fiches).** Une sélectivité vide reste vide (`None`). Option : poser
   « sélective » quand le catalogue 2026 dit « épreuves de sélection » (200 fiches).
   - Base.
   - D'ici le train 2, un masque moteur est possible (ne pas rendre la sélectivité d'une fiche en apprentissage absente
     du jeu 2025). Il ajoute un chemin à retirer après : à trancher par Jarvis.
8. **M5, coût « du cycle » (590 fiches) et coût sous condition (77 fiches).** Même règle que la fourchette de B459 :
   « période non précisée » tant que la source ne dit pas la période.
   - Un montant soumis à une prise en charge ou à un public précis ne va jamais dans un champ chiffré : le texte de la
     source est gardé.
   - Base.
9. **M6c, type « cs » (442 fiches).** Deux voies :
   - relier les 442 fiches à leur diplôme CS : base ;
   - définir le type par l'intitulé de type Parcoursup, comme `specifiques.py` le fait déjà : moteur, mais B26 change,
     donc il faut une décision de Matteo.
10. **M10a, écoles d'art (36 fiches).** Ne servir les règles DNA/DNSEP qu'aux établissements qui délivrent ces diplômes.
    Les autres reçoivent une chaîne qui n'affirme aucun grade. Moteur.
11. **M6a, « œ » et compte national (31 fiches et chaque demande de PASS sans commune).**
    - Une seule normalisation pour tout le moteur.
    - Le compte de LAS seulement quand un lieu est résolu.
    - Moteur.
12. **M12a, Sciences Po (15 fiches).** Ne pas relier une fiche « Double diplôme » au nœud du diplôme simple, ou la relier
    sans durée. Base.

## 3. À corriger, gros volume

- **M2 (18 064 fiches), décision de Matteo.** Repli par fiche, seulement quand la page n'a pas été relevée, et seulement
  pour les notions dont la concordance est mesurée :
  - candidats en phase principale : 2 739 égaux sur 2 800 quand les deux existent ;
  - candidats classés : 1 803 sur 1 838 ;
  - côté masters, extension de la règle du master absent déjà en code (`PAGE_MM_DEPUIS_OPEN_DATA`).
  - Ni les admis au bilan final (588 sur 2 788), ni la répartition par bac : ce ne sont pas les mêmes définitions.
  - Alternative : B185, le relevé des pages.
  - Base. **La règle « un seul chiffre par notion, celui de la page » est celle de Matteo : rien ne se corrige sans lui.**
- **M9 (13 569 et 13 181 fiches).** Réécrire les deux définitions dans `champs_etape_c.csv`, avec une définition propre
  aux masters.
  - Base.
  - La consigne v11 dit la même erreur à la ligne 24 : à porter au prochain lot de consigne, pas ici.
- **M12b (4 896 fiches).** Quand le nœud porte plusieurs durées, rendre la durée habituelle du diplôme et dire que des
  dispenses raccourcissent le cursus. M12c : « durée d'études après le bac : 1 an » pour les CS. Moteur.
- **M6g et M6e.** Le geste de M6b, voir plus haut.
- **M8 (1 583 fiches), avec M2.** Une part sur un dénominateur nul devient « non disponible » avec sa raison (base).
  L'effectif rendu à côté des parts sous un seuil demande de rouvrir la concordance du 25/09.
- **M6h (1 000 fiches).** À score égal, l'intitulé égal au texte passe devant. Le groupe d'égalité n'est plus coupé au
  plafond sans le dire. Moteur.
- **M10e, M10f, M10d.**
  - LAS : le point 6 propre à la LAS, prévu par la conception.
  - Travail social : « cinq diplômes », CESF compris.
  - CPGE : pas de classes étoilées MP*, MPI*, PSI* dans la chaîne servie aux BCPST, TB et TPC.
  - Moteur.
- **M17a et M17c.** Places LAS 1 et LAS 2/3 en lignes séparées (base). Lille recollecté.
- **M17d, M17f, M17g.** Phrase kiné dans son contexte, « page non lue » au lieu de « non indiqué », réforme 2027 citée
  dans les recherches PASS/LAS. Moteur.
- **M6d, titre_pro.** Renommer le type « formations professionnelles (titres et certifications inscrits au RNCP) ». Moteur.
- **M15, M16, M13, M18.** Voir le tableau. M15 et M16 demandent une lecture avant tout geste : ce que signifient les deux
  codes, lequel du point et de la commune est juste.

## 4. Ce qui demande une décision avant toute correction

| Sujet | Décision existante | Question |
|---|---|---|
| M2 et M8 | Concordance du 25/09 (Matteo 10744 à 10755) : un chiffre par notion, celui de la page ; effectif caché comme doublon | Sans page relevée : repli open data par fiche (sur les notions qui concordent), ou relevé des pages (B185) ? |
| M6c | B26 (Matteo 11929) : « cs » = fiches reliées à un diplôme CS | Relier les 442 CS (base) ou redéfinir le type par l'intitulé de type (moteur) ? |
| M14 | 15603 (règle de niveaux, licences pro seulement) ; contrat Métiers v0.6 (« formation minimale ») | Une règle de niveaux pour les liens master vers métier ? |
| M11 | Contrat de `suites` : l'annexe des licences seulement | Étendre `suites` aux poursuites Onisep ? |
| M5 | Coût hors de la vue essentielle (Matteo 10783) ; doubles « non disponible » (train 1) | Hors de ce lot ; à reprendre seulement si Matteo le rouvre (tension avec 12275) |
| M4 | aucune | Masque moteur d'ici le train 2, ou attendre la reconstruction ? (Jarvis) |
| M9 | aucune sur les définitions ; consigne v11 figée | Phrase de consigne au prochain lot de consigne |
| M1 | Contrat B, 4 b (Matteo 10584) | Aucune, si le critère est dit. Seul un passage à « non disponible » demanderait Matteo |

## 5. Ce que la relecture ne couvre pas

- La graine 7 n'a été lue que de façon ciblée. L'étendue de chaque mécanisme a été remesurée sur toute la base, pas sur
  l'échantillon.
- Plusieurs faussetés « réelles » sont supposées et écrites comme telles dans les fichiers de détail :
  - M1 sur les BUT, licences et IFSI (alternance en 2e ou 3e année) ;
  - M5 sur les 389 textes nus ;
  - M13 sur les 245 apprentissages.
- `chercher_connaissance` a tourné en repli lexical. Les procédures n'ont pas été relues dans leur ordre de prod.

## Annexe : mineurs

- **M19.** Liste de mots interdits à l'écran, vérifiée à la construction (`table`, `insertion_ligne`, `étape B-1`,
  `relevé`, `UAI`...), et retouches de moteur (compte « autres chiffres » qui oublie la ligne de coût, « (autre) »).
- **M20.** Pas de parenthèse sans département ; `departement` rempli à la construction.
- **M12d.** 15 types sans ligne Diplôme.
- **M14.** Un métier par ligne avec ses chemins.
- **M10b et M10c.** DN MADE et DNA aux règles croisées, IEP aux articles qui ne les visent pas : ciblage par type et par
  établissement.
- **M17e.** Arrondi de `sante.py:146`, 2,1 contre 2,2.
- **M17h.** Libellés des taux nationaux sans la voie.
- **M17b.** Totaux sans la part « autres ».
- **M13.** Source « catalogue Parcoursup 2026 » pour les 44 alternances datées 2025.
- **M15.** Écoles vétérinaires.
