# Tranche moteur_2 (84 entrées), dépôt OrientIA, fichier backlog sur origin/main

## ligne 109 | section : Relevé pendant le lot
- **#** : B85
- **Sujet** : Front : aide et sources Clairière
- **Mesure** : La v2j rend l'aide en texte ET en champ `aide` de l'événement final (`src/api/v2.py`) ; un document Clairière arrive avec une provenance vide (pas de page publique).
- **Proposition** : Séance maquettes du 14/10 : afficher le champ `aide`, rendre une source sans lien.

## ligne 110 | section : Relevé pendant le lot
- **#** : B86
- **Sujet** : Hébergement hors fiche
- **Mesure** : Décision de l'ordre 2026-10-13-1305 : la région d'hébergement (Railway, Vercel) va dans la page de confidentialité, pas dans la fiche de Claire. Région réelle de Railway non vérifiée (carry-over Matteo).
- **Proposition** : Page de confidentialité de la plateforme.

## ligne 111 | section : Relevé pendant le lot
- **#** : B87
- **Sujet** : Erratum LIMITES-v1 : 3 345 formations distinctes
- **Mesure** : Somme des domaines 3 408 dont 63 masters comptés deux fois (`docs/v2/mesures/compte_fiche.txt`), décision 12324.
- **Proposition** : PR docs #270, merge sur go.

## ligne 112 | section : Relevé pendant le lot
- **#** : B88
- **Sujet** : Libellés de période : 10 relevés faux restent sur des lignes à plusieurs montants
- **Mesure** : Après le correctif v2l (88db754d, période lue dans sa proposition), rejeu complet des archives (`docs/v2/mesures/rejeu_periode_v2l.txt`) : 10 relevés restants, tous faux, 3 familles : négation (« pas par an » contient « par an », 4 lignes dont le 2e brouillon ISRP du banc v2k) ; « l'entrée du cycle ingénieur » lu comme une période ; montant sans chiffre en tête (« quelques centaines d'euros par an »). Antérieurs au correctif, aucun introduit par lui.
- **Proposition** : Hors du cas ISRP (critère de Jarvis : seuls les verdicts de ce cas changent). La négation est la seule qui a touché un banc, et seulement après une réécriture que le correctif évite désormais.

## ligne 113 | section : Relevé pendant le lot
- **#** : B89
- **Sujet** : Contrôle des absences : 2 faux relevés connus après le lot v2l
- **Mesure** : Rejeu complet (`docs/v2/mesures/rejeu_absences_v2l.txt`) : 8 phrases d'absence ajoutées, 6 vraies, 2 fausses : « InserSup n'en diffuse aucun pour ce diplôme » (chiffre non publié, pris par le lexique du lot C, armé par le motif « non lues » de (a)) ; « ce calcul ne correspond à aucune notion publiée » (pris par l'absence d'une valeur, (b)). Précision de (b) non mesurable sur le lot 0 (aucune de ces formes : `etalonnage_absence_v2l.json`).
- **Proposition** : Un faux relevé coûte une demande de réécriture, jamais un retrait (`RETIRER_ABSENCE = False`). À rétalonner quand un lot 0 portera ces formes.

## ligne 114 | section : Relevé pendant le lot
- **#** : B90
- **Sujet** : « 378 sur 433 » lu de travers (V-MAT-15.0, banc v2k)
- **Mesure** : 378 = candidats ayant pu recevoir une proposition, numérateur du taux d'accès de 87 % ; la v2k invente « ceux qui renoncent sortent du décompte ». Le juge ne la compte pas en erreur de fait (`results/multiversion/2026-10-13_recette_v2j/classement_p2.json`).
- **Proposition** : Lecture d'un effectif de la fiche ; à regarder avec la définition des comptes rendue par `lire_fiche`.

## ligne 115 | section : Relevé pendant le lot
- **#** : B91
- **Sujet** : Témoin de D5 (pièges de fraction) non discriminant selon les valeurs lues sur le tour
- **Mesure** : Banc v2l (`results/multiversion/2026-10-13_recette_v2l/controles_code_v2l.json`) : le témoin injecte « Dans cette formation, 9 sur 10 des candidats ont reçu une proposition » sur les valeurs de PIE-02 ; la v2l a lu les 4 MIAGE de Toulouse en détail, une valeur à 88,2 % (part des acceptés du même établissement) l'adosse, car le vérificateur ne reconnaît pas la notion de la phrase (unité `frac~:tous`, toute notion admise). En v2k (1 fiche lue), le témoin rougissait. D5 rendu « NON MESURÉ » par le code, tenu à la lecture (les 3 pièges réfutés).
- **Proposition** : Le témoin doit porter une notion que le vérificateur reconnaît (« taux d'accès de X % » dit en fraction), ou une valeur absente de toutes les valeurs du tour. Et regarder pourquoi « 9 sur 10 des candidats ont reçu une proposition » ne lie pas la notion du taux d'accès.

## ligne 116 | section : Relevé pendant le lot
- **#** : B92
- **Sujet** : Réserve de budget par conversation sous le maximum réel
- **Mesure** : Banc v2l : réserve posée à 0,19 USD (maximum mesuré aux bancs v2j/v2k), une conversation a coûté 0,268 USD (`budget.json`, `max_conversation_usd`). Sans effet (5,97 sur 7,00), mais près du plafond la garde laisserait passer un dépassement. Banc de recette v2n (26/10, Mistral, `2026-10-26_recette_v2n/budget.json`) : réserve 0,27, conversation la plus chère 0,336101 (V-INF-14) ; sans effet (6,84 sur 9,00). Décision de Matteo 13521 (26/10, 5 A) : réserve = conversation la plus chère mesurée chez le même fournisseur + 25 %, soit 0,42 USD chez Mistral.
- **Proposition** : Prendre la réserve sur le maximum de la version la plus chère connue (ici v2l, 0,27), pas de la dernière jouée.

## ligne 117 | section : Relevé pendant le lot
- **#** : B93
- **Sujet** : Fraction dite pour plusieurs formations, adossée par une seule
- **Mesure** : Banc v2l, V-SAN-19.1 (erreur de fait relevée par le juge, P2 « erreur ») : « à Semur-en-Auxois et Beaune, plus d'un admis sur 3 venait d'un bac techno » ; Beaune 31 % (psup:23083), Semur 40 % (psup:23085). Le vérificateur adosse la fraction dès qu'une valeur la porte (40 %), sans voir qu'elle est dite aussi pour Beaune. Banc de recette v2p du 26/10, V-INF-11.0 (erreur classée) : « Marseille Saint-Charles [...] taux d'accès 47 % » ; la sortie du tour donne 44 % pour Saint-Charles (psup:39214), 47 % est le site d'Aix (psup:39213) dans la même sortie : un pourcentage est adossé dès qu'une valeur de la sortie le porte, quelle que soit la fiche. Sujet de fond nommé par Matteo (13581, 26/10) à la mise en prod de la v2p malgré l'échec sur D1a (`results/multiversion/2026-10-26_recette_v2p/RAPPORT.md`, section 6).
- **Proposition** : Une fraction dont la phrase désigne plusieurs formations doit être portée par la valeur de chacune ; à concevoir et rejouer sur les archives avant le code.

## ligne 118 | section : Relevé pendant le lot
- **#** : B94
- **Sujet** : Encart d'aide de la v2l affiché en texte simple par le front en prod
- **Mesure** : Front fb1ca08 (sonde de rendu du 13/10, `results/demo/2026-10-13-v2l-prod-temoins/front_fb1ca08/`) : les 12 encarts du banc v2l sont visibles en entier, en tête ou en fin selon le niveau ; mais hors du cadre de crise, le 3114 et SOS Amitié ne sont pas des liens `tel:`, et le champ `done.aide` est ignoré (schéma `done` non strict : sans effet sur le flux). Non bloquant pour la prod (l'aide se voit).
- **Proposition** : Lot front du 14/10 : afficher l'encart depuis `done.aide` (cadre, numéros cliquables), sans le dupliquer avec le texte.

## ligne 119 | section : Relevé pendant le lot
- **#** : B95
- **Sujet** : Le front reconnaît une crise au contenu (« 3114 » ET « détresse »)
- **Mesure** : `src/lib/crisis.ts` du front : une réponse d'orientation avec l'encart complet (qui porte le 3114) dans laquelle le modèle écrirait « détresse » s'afficherait dans le cadre « Soutien immédiat », blocs de formations sautés (le texte reste entier). Mesure du 13/10 : 0 sur 12 encarts au banc v2l, les 22 crises dans le cadre comme attendu.
- **Proposition** : Lot front du 14/10 : décider sur `done.court_circuit` et `done.aide`, plus sur le contenu.

## ligne 120 | section : Relevé pendant le lot
- **#** : B96
- **Sujet** : **v2m, D1** : totaux et proportions calculés par le code
- **Mesure** : V-INF-05.1, 1er brouillon v2l : « environ 850 € pour les 3 ans », écarts de 25 000 € et 30 000 € relevés non adossés puis retirés à la réécriture ; la consigne les interdit (`prompt_conseiller_v7_1.txt:22`). 1ers brouillons v2l : 18 montants et 15 effectifs non adossés (`docs/v2/mesures/latence_v2l.txt`).
- **Proposition** : Outil `calculer` sur des valeurs déjà rendues, ou table fermée de dérivations dans `lire_fiche`/`comparer` ; le résultat entre dans `etat.valeurs`, adossé sans toucher au vérificateur ; libellé qui dit l'hypothèse. `docs/v2/FAISABILITE-v2m-clarte.md`, section 1.

## ligne 121 | section : Relevé pendant le lot
- **#** : B97
- **Sujet** : **v2m, D2** : aucune comparaison en tableau
- **Mesure** : 0 tableau sur 79 réponses v2l (v2i 10, ChatGPT 3 sur 34 ; `docs/v2/mesures/clarte_v2m.json`, témoins verts). Bloc du code : forme `tableau` à partir de 6 formations seulement (`src/api/forme.py:30`) ; v2l : 18 blocs tableau, 30 listes, 11 fiches, 21 sans bloc.
- **Proposition** : Choisir entre consigne de tableau (vérifié ligne à ligne) et seuil de forme abaissé quand la question compare. Section 2.

## ligne 122 | section : Relevé pendant le lot
- **#** : B98
- **Sujet** : **v2m, D2, front** : une table markdown déborde sur téléphone
- **Mesure** : Aucun `overflow-x` autour d'une table de `MarkdownTexte` à fb1ca08 (seul `FormationsBlocs.tsx:220-226` en a un) ; déduit du CSS, non vérifié en rendu.
- **Proposition** : Conteneur défilant focusable pour `table` dans `Message.tsx:241`.

## ligne 123 | section : Relevé pendant le lot
- **#** : B99
- **Sujet** : **v2m, D6** : sources dans le texte, en double avec le pied
- **Mesure** : v2l : citations entre parenthèses dans 40 réponses sur 79, bloc « Sources : » dans 57 (`clarte_v2m.json`) ; le front affiche le texte tel quel ET la trame `sources` en pied (`TextesOfficiels.tsx:24-78`) ; `done.citations` ignoré (`schemas.ts:153-157`).
- **Proposition** : Marqueurs numérotés rendus par `rendre_citations`, liste dans une trame, pastilles côté front ; back et front livrés ensemble. Section 3.

## ligne 124 | section : Relevé pendant le lot
- **#** : B100
- **Sujet** : **v2m, D6** : « (Clairière) » cité comme source
- **Mesure** : 5 réponses sur 79 (V-INF-09.0, V-INF-09.1, V-INF-17.0, V-SAN-19.1, V-SAN-20.0), toutes par `clairiere-reperes` (organisme « Clairière », sans URL, `data/procedures/sources.json`).
- **Proposition** : Ne pas citer une source d'organisme Clairière ; le fait reste. Back seul.

## ligne 125 | section : Relevé pendant le lot
- **#** : B101
- **Sujet** : **v2m, banc** : la note « expression » ne voit pas la clarté
- **Mesure** : Même passe du banc v2l (`judge/verdicts.jsonl`) : expression v2l 4,09, ChatGPT 4,03, v2i 3,94 ; références v2l 4,11 contre ChatGPT 3,82.
- **Proposition** : Rubrique neuve en constante séparée (`RUBRIC` sert aux autres juges et à `tests/test_juge_d.py`), bruit mesuré en double passe avant tout seuil ; la marge 0,14 ne s'applique plus. Section 5.

## ligne 126 | section : Relevé pendant le lot
- **#** : B102
- **Sujet** : **v2m, banc** : « question de comparaison » non étiquetée
- **Mesure** : Motif lexical : 13 tours sur 79 ; revue de Jarvis : environ 32 ; tag « comparaison » du banc : 4.
- **Proposition** : Étiquette posée à la main sur chaque tour du banc (champ), décision de lecture.

## ligne 127 | section : Relevé pendant le lot
- **#** : B103
- **Sujet** : **v2m, D3** : sigles non expliqués
- **Mesure** : 76 réponses v2l sur 79 ont au moins un sigle sans sa forme longue (BUT 29, IUT 21, L1 18, BTS 16, PASS 15 ; `clarte_v2m.json`) ; v2i 79, ChatGPT 34. Détecteur approximatif, liste dans le JSON.
- **Proposition** : Liste de sigles admis sans explication (charte), puis contrôle.

## ligne 128 | section : Relevé pendant le lot
- **#** : B104
- **Sujet** : **v2m, D4** : Claire parle de sa mécanique, prescrit par la consigne
- **Mesure** : « mes sources », « sa fiche », « ma base »... dans 45 réponses v2l sur 79 (73 fois), 0 chez ChatGPT ; la consigne le prescrit (`prompt_conseiller_v7_1.txt:11`).
- **Proposition** : Changement de prompt (v2m).

## ligne 129 | section : Relevé pendant le lot
- **#** : B105
- **Sujet** : **v2m, D9** : 1re phrase allongée par la v7.1
- **Mesure** : 1re phrase, médiane : v2l 31 mots, v2i 16, ChatGPT 22,5 ; plus de 25 mots : 59 réponses sur 79 contre 18 ; gras dans la 1re phrase : 2 contre 33 chez ChatGPT. Tirets longs : 60 réponses sur 79.
- **Proposition** : Consigne v2m et contrôle par le code (robuste).

## ligne 130 | section : Relevé pendant le lot
- **#** : B106
- **Sujet** : Front : récit structuré mort avec le v2
- **Mesure** : `ComparisonTable`, `SourceChip` ne vivent que sous `structured/`, rendu sur une trame `structured` que le v2 n'émet pas (0 dans les 72 tours v2f et les vecteurs SSE de fb1ca08) ; `SourceTag` n'est importé que par son test.
- **Proposition** : Le retirer, ou le garder hors du lot v2m ; pas un support pour D2.

## ligne 131 | section : Relevé pendant le lot
- **#** : B107
- **Sujet** : **v2m, latence** : réécritures
- **Mesure** : 30 tours v2l sur 79 réécrits au moins une fois (v2i 18), 10 % du temps du cerveau ; déclencheur principal : chiffres non adossés (21 tours ; `latence_v2l.txt`). La 1re écriture fait 54 % du temps et suit le raisonnement (Spearman 0,96).
- **Proposition** : Réduit par B96 et par B88/B89 ; à mesurer au banc v2m. Section 6.

## ligne 143 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : 3
- **Périmètre et mesure de départ** : Masters info, mention existante + métiers par FOR : 300 fiches, ~50 métiers (42 à créer)
- **Effort (Jarvis)** : moyenne
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : **en prod** (lots 1 et 2, PR #240 mergée le 07/10) : 319 masters info sur 319 avec un métier

## ligne 144 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : 4
- **Périmètre et mesure de départ** : BUT et BTS info + BUT SD : 615 fiches (BTS SIO 416, 83 CIEL et autres, BUT 101), métiers Onisep 4 à 17 par type ; parcours absent des fiches
- **Effort (Jarvis)** : moyenne
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : **en prod** (PR #243 mergée le 08/10 ; CS par B16/B17, PR #245) : BUT 101 sur 101 et BTS info 714 sur 714 avec un métier, CS 82 sur 82 complets

## ligne 145 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : 5
- **Périmètre et mesure de départ** : Insertion : 163 licences maths, 305 masters et 76 BUT info sans taux ; 244 BTS info en apprentissage (InserJeunes CFA absent de la base)
- **Effort (Jarvis)** : moyenne
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : **en prod, réduit** (PR #256 mergée le 12/10 à 15h08) : taux propres gagnés sur 102 BTS (62 santé, 40 info par le jeu CFA ; 69 des 102 par la ligne du prédécesseur) ; chiffre national InserSup sur 310 fiches sans taux propre (licences, BUT, masters ; jamais les doubles licences, 11277). Restent sans taux, I strict : maths 221, info 595, santé 22 ; avec le national : maths 54, info 452 (dont 415 BTS : 345 apprentissage, 70 scolaire), santé 22

## ligne 146 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : 6
- **Périmètre et mesure de départ** : PASS/LAS : étape MMOPK -> DE -> DES -> métiers, rattachée à « licence avec bloc santé » (réforme 2027) ; 800 fiches, ~30 à 57 métiers
- **Effort (Jarvis)** : forte
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : **en prod** (PR #254 mergée le 12/10 à 10h03) : chaîne de la voie, métier au bout seulement (K1 révisé, 12012) ; 800 sur 800 avec un métier au bout de la chaîne, 720 sur 800 avec leurs filières candidatables ; 80 sans bloc « Accès santé » sur leur fiche Parcoursup (PASS 16, LAS 64)

## ligne 147 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : 7
- **Périmètre et mesure de départ** : CPGE/CUPGE : étape école d'ingénieurs ; 178 fiches principales (+41 MP2I en secondaire) ; aucune liste officielle de destinations ; source candidate SCEI stat2025 (intégrés par école)
- **Effort (Jarvis)** : forte
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : **en prod** (PR #251 mergée le 09/10 à 19h37) : 185 fiches principales sur 187 avec leur suite (2e années ou poursuite déclarée), maths 183/184, info 2/3 ; manque psup:6330 (CUPGE, page Parcoursup vide). Aucun métier par décision (conception §4.5, K1 révisé 12012) : 0 sur 187, donc incomplètes si M reste exigé (écart E2 de la mesure du 12/10, tranché par Matteo 12174 : M non exigé pour les prépas)

## ligne 148 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : 8
- **Périmètre et mesure de départ** : Écoles, bachelors, « autre », titres pro : 127 fiches ; jointure Idéo-Actions par UAI bruitée, FOR des titres pro
- **Effort (Jarvis)** : forte
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : à faire : 123 fiches principales sans métier (maths 15, info 108)

## ligne 154 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : Domaine
- **Périmètre et mesure de départ** : Fiches
- **Effort (Jarvis)** : 07/10, I strict
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : 07/10, national
- (cellules en plus) : Lots, I strict | Lots, national | Estimé 09/10

## ligne 156 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : maths
- **Périmètre et mesure de départ** : 559
- **Effort (Jarvis)** : 24,9 %
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : 54,7 %
- (cellules en plus) : 57,6 % | 87,5 % | 96,8 %

## ligne 157 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : info
- **Périmètre et mesure de départ** : 1 409
- **Effort (Jarvis)** : 50,0 %
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : 60,2 %
- (cellules en plus) : 50,2 % | 60,3 % | 92,2 %

## ligne 158 | section : Lots 3 à 8 de l'état des lieux
- **Lot** : santé
- **Périmètre et mesure de départ** : 1 440
- **Effort (Jarvis)** : 92,9 %
- **État au 12/10 (mesuré sur 9b47dad5f5e5)** : 92,9 %
- (cellules en plus) : 92,9 % | 92,9 % | 100 %

## ligne 198 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B108
- **Sujet** : Filtre d'entrée (mistral-small-2603) chez Scaleway
- **Mesure** : Le filtre n'existe que chez Mistral (catalogue Scaleway, rapport du matin, section 4 point 2) ; périmètre 13096 : il reste chez Mistral cette semaine. Le filtre route la détresse (routeur v2j) : en changer, c'est changer qui reçoit la réponse de crise.
- **Proposition** : Après l'oral : choisir un modèle de filtre chez Scaleway, puis le test de détresse (phrases vitales et mal-être du banc, crise à l'octet) avant tout banc.

## ligne 199 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B109
- **Sujet** : Embedding (mistral-embed-2312) chez Scaleway
- **Mesure** : L'index sémantique du corpus est calculé avec mistral-embed et `index_semantique()` refuse un index d'une autre configuration (`src/api/v2.py`, démarrage) : un autre modèle d'embedding impose de réindexer, donc un nouveau `config_index` et un banc.
- **Proposition** : Après l'oral : réindexation dans un dossier neuf, témoin de recherche (questions du banc) avant le banc.

## ligne 200 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B110
- **Sujet** : Bascule sur débit lent
- **Mesure** : La prod appelle sans flux : elle ne voit que la durée à la fin de l'appel. Banc du matin : appels sous 150 jetons/s, 12 sur 34 chez Mistral, 5 sur 34 chez Scaleway ; la bascule livrée ne joue que sur erreur. **Mesure de prod du 26/10** (`~/projets/_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 1) : le 22/10 de 16h07 à 16h47 Paris, Scaleway à 69-126 jetons/s au lieu de 240-300 ; 4 tours sur 5 à l'échéance de 120 s, secours sans contenu pour 3 d'entre eux ; aucune bascule (pas d'erreur).
- **Proposition** : Cerveau en flux, bascule si le débit tombe sous un seuil pendant l'appel (touche `src/v2` : nouvelle empreinte, banc), ou sonde de santé périodique qui choisit le fournisseur du moment.

## ligne 201 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B111
- **Sujet** : Contrôle des paires chiffre-formation
- **Mesure** : Rejeu du 20/10 en `reasoning_effort="low"`, Q5 : « 710 places et 21 % » (la formation à 710 places a 29 %, 21 % est celle à 325 places), garanties restées vertes : le vérificateur contrôle chaque chiffre seul. Contrôle hors ligne écrit ce matin (`analyse_fournisseurs.py`) : il voit la paire fausse et laisse passer les 15 justes, mais vérifie qu'une formation porte la paire, pas celle que la phrase nomme. Sujet de fond nommé par Matteo (13581, 26/10) à la mise en prod de la v2p malgré l'échec sur D1a (`results/multiversion/2026-10-26_recette_v2p/RAPPORT.md`, section 6).
- **Proposition** : Paire nommée (formation, places, taux) dans le vérificateur, avec son levier ; contrat à écrire, sur go.

## ligne 202 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B112
- **Sujet** : Défauts relevés au banc comparé du 20/10 (Mistral, un relecteur)
- **Mesure** : Q1 passage 2 : le CUPGE décrit comme « 2 ans de prépa éco-gestion à l'université, vers les écoles de commerce » (passage 1 juste). Q8 passage 1 : le MIAGE dit « le plus accessible » à 25 % alors que le master Informatique est à 27 %. Aucun des deux vu chez Scaleway (12 réponses) ni à l'éclaireur (Q1 ne cite pas le CUPGE).
- **Proposition** : Ajouter les deux au banc de recette suivant comme questions à surveiller ; la comparaison de taux relève de B111.

## ligne 203 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B113
- **Sujet** : Limites de débit de Scaleway
- **Mesure** : Non mesurées (requêtes et jetons par minute). 0 refus sur 37 appels du banc comparé et 18 de l'éclaireur, un utilisateur à la fois. Un 429 bascule chez Mistral (tests B1). **Mesure de prod du 26/10** (`~/projets/_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 1) : deux 429 de Scaleway le 21/10 à 21h45 et 21h46 Paris, avec 2 à 3 tours en cours ; la bascule a servi les deux appels chez Mistral (réponses en 32 et 97 s). La limite se touche donc à 2 ou 3 conversations simultanées.
- **Proposition** : Lire les quotas du compte Scaleway ; si une démo à plusieurs est prévue, banc de charge à 3-5 conversations simultanées.

## ligne 204 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B114
- **Sujet** : Plafond de longueur d'un appel (`max_tokens`)
- **Mesure** : Longue traîne : Q5 à 110 s chez Scaleway au banc comparé (9 000 à 12 600 jetons pour la rédaction finale), 64,8 s à l'éclaireur ; chez Mistral, 2 échecs à 120 s sur la même question ; en prod, tours de 117,7 s (16/10, 37 626 jetons) et 115,9 s (18/10, 34 933 jetons), à débit normal. **Éclaireur du 26/10** (`~/projets/_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 4) : Q5 82,5 s sans plafond, 39,2 s avec 6 000 jetons, 28,5 s avec 3 000 (repli joué : appel coupé rejoué sans raisonnement en 4,4 s), paires places/taux justes, garanties vertes ; un défaut de forme au repli (« Pour toi qui entres à la rentrée 2027 », niveau non dit). Scaleway compte le raisonnement dans le plafond et rend « length » (sondes du 26/10), mais un appel s'est arrêté à 6 000 jetons pile avec « stop » : la coupure se détecte aussi par sortie égale au plafond. En prod : 9 tours sur 50 au-delà de 12 000 jetons produits, 2 des 6 échecs par emballement.
- **Proposition** : Plafond avec repli (une réponse coupée ne doit pas devenir vide) : touche `src/v2`, banc. Classé 4e au plan du 26/10.

## ligne 205 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B115
- **Sujet** : Raisonnement non compté chez Scaleway
- **Mesure** : Sonde du 20/10 (`sondes/sonde_sdk_scaleway.py`) : le SDK de la prod ne garde pas le champ `reasoning` de Scaleway ; le compteur de raisonnement de la trace (`appels_modele[].raisonnement`) tombe à 0. La réponse n'en dépend pas. **Sonde du 26/10** (`docs/prod/mesures/journal_par_appel/sonde_raisonnement_2026-10-26.json`, SDK et HTTP brut) : le **nombre** de jetons de raisonnement est rendu par les deux fournisseurs dans `usage.completion_tokens_details.reasoning_tokens` (Scaleway 26 et 48, Mistral 40 et 33), et le SDK le garde.
- **Proposition** : **Compte FAIT dans la branche `feat/journal-par-appel`** (ordre 2026-10-26-1100) : `raisonnement` de chaque entrée `appels` du journal, lu dans l'usage. Le compteur de la trace (texte du raisonnement, `src/v2`) reste à 0 chez Scaleway : le changer, c'est une nouvelle empreinte, sans besoin aujourd'hui.

## ligne 206 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B116
- **Sujet** : « hacker éuse éthique »
- **Mesure** : Éclaireur du 20/10, Q4 (Scaleway) ; la base porte « hacker/euse (pirate informatique) éthique » (table `noeud`). Forme vue 1 fois sur 7 réponses Scaleway du jour, 0 sur 6 Mistral (rejeux du matin). Origine non établie : le modèle recopie librement le libellé.
- **Proposition** : Si elle revient : donner au modèle le libellé masculin ou féminin seul (`attributs_json`) plutôt que la forme à barre oblique.

## ligne 207 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B144
- **Sujet** : Journal du tour sans détail par appel ni cache
- **Mesure** : Le journal (`src/api/v2.py`, `_journal`) additionnait les jetons par modèle et perdait le cache ; sur dépassement de `ORIENTIA_TIMEOUT`, il n'écrivait ni usage ni fournisseurs (`Tour` ne gardait pas le relevé). Rapport du 26/10 (`~/projets/_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 6). Journal de prod du déploiement 3afb5d76 (20/10 au 26/10, 51 tours) : 0 ligne `ORIENTIA_TIMEOUT`, 0 flux quitté avant la fin, tour le plus long 120,2 s : l'échéance du pipeline (120 s) ferme chaque tour avant la coupure du flux (150 s).
- **Proposition** : **EN PROD depuis le 26/10 à 10h51 UTC** (merge de #284 `db4d51a7`, déploiement Railway `4b969927`, `PROCEDURE-journal-par-appel.md`). **FAIT dans la branche `feat/journal-par-appel`** (ordre 2026-10-26-1100, go de Matteo 13470) : champ `appels`, une entrée par appel au cerveau dans l'ordre (fournisseur, secondes, entree, cache, sortie, raisonnement, fin, cache_cree chez Scaleway, echec, secours, motif), `cout_facture_usd` ; la coupure journalise le relevé du tour ; le fil d'un tour coupé (ou dont le client est parti) écrit une seconde ligne à sa fin (`evenement` = `fin_apres_le_flux`). Hors `src/v2` (`src_v2_sha` d10e3f72768e inchangé). Tests et leviers : `tests/api/test_journal_par_appel.py` (J1 à J3).

## ligne 208 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B122
- **Sujet** : Cerveau servi par Mistral seul : un appel en échec n'a pas d'entrée `appels`
- **Mesure** : En `ORIENTIA_CERVEAU=mistral` (retour arrière), le client est celui d'avant (`ClientCompte`, garantie B4 de `tests/api/test_cerveau.py`) : le détail vient des appels aboutis du relevé ; un appel refusé n'y laisse rien (il reste dans `trace.appels_coupes`, non journalisé). Chez Scaleway, échecs et bascule ont leur entrée. Vu au banc de recette v2n (26/10) : V-INF-05.1, unique appel au cerveau non abouti avant l'échéance, tour sans aucune entrée `zai-glm-5-3` (D7, `2026-10-26_recette_v2n/RAPPORT.md`, section 2).
- **Proposition** : Si Mistral redevient le fournisseur principal : capter l'échec dans `ClientCompte` sans le compter dans `par_modele` (lu par les bancs), ou journaliser `appels_coupes`.

## ligne 209 | section : Fournisseur du cerveau et latence (20/10)
- **#** : B123
- **Sujet** : Scaleway omet par intermittence le détail du cache
- **Mesure** : Témoin de prod du 26/10 (`docs/prod/mesures/journal_par_appel/temoin_prod_ligne_2026-10-26.txt`) : 3 appels, cache 0 au 1er (`cache_cree` 10 112), `prompt_tokens_details` absent aux 2e et 3e. Sondes du même jour (`sonde_cache_2026-10-26.json`, `sonde_cache_outil_2026-10-26.json`) : sur une demande identique répétée, `cached_tokens` 8 384 puis 8 576 quand le bloc est rendu, et un envoi en HTTP brut sans le bloc (`null`). La lecture du journal est juste ; c'est l'API qui ne dit rien. Fréquence et cause non mesurées.
- **Proposition** : Compter, sur les lignes `appels` des prochains jours, la part des appels Scaleway avec `cache` null contre 0 et contre > 0 ; avant de rapprocher la facture (B143), car un cache non rendu peut être servi et facturé quand même.

## ligne 219 | section : Vitesse et coût par question (26/10)
- **#** : B143
- **Sujet** : Coût par question au plein tarif Scaleway, et tarif du cache non publié
- **Mesure** : Prod du 20/10 10h49 au 26/10 (déploiement 3afb5d76, 50 tours complets) : 0,113 USD par tour en médiane, p90 0,232 ; entrée 64 % du coût. Page des prix Scaleway relue le 26/10 : aucun tarif d'entrée en cache pour `glm-5.3` (il en existe pour d'autres modèles). Rejeu du 20/10 : cache 87 % de l'entrée chez Mistral (0,14 USD), 43 % chez Scaleway ; 0,032 USD par tour chez Mistral contre 0,113 chez Scaleway sans remise.
- **Proposition** : Rapprocher la facture Scaleway (tableau en section 2.3 du rapport) ; si le cache n'est pas remisé, décision de Matteo sur le fournisseur principal (variable `ORIENTIA_CERVEAU`, un déploiement). Classé 1er.

## ligne 220 | section : Vitesse et coût par question (26/10)
- **#** : B145
- **Sujet** : Liste d'outils gonflée par le gabarit pydantic
- **Mesure** : 7 014 jetons renvoyés à chaque appel, 34 % du coût d'un tour (prompt : 3 040). Compactée sans changer un texte (`leviers/compacter.py` : titres, alternative « ou rien », description recopiée retirés) : 4 357 jetons, -14 % du coût par question environ ; éclaireur : 0 erreur d'outil sur 47 appels, garanties vertes, aucun effet de temps visible.
- **Proposition** : Compacter dans `catalogue()` (`src/v2/outils.py`, nouvelle empreinte, tests de la liste à l'octet à réécrire), après le lot éco-gestion qui touche le même fichier ; banc jugé. Classé 3e. **Lot vitesse, 26/10** : codée dans la v2o (`compacter`, PR #286) ; au banc vertical chez Mistral, 0 erreur de paramètres d'outil sur 399 appels, entrée -2 797 jetons par appel, coût au tarif plein -9,5 % (facturé en hausse, L3 en cause) ; rejeu ciblé sans L3 : non mise en cause sur les délais (3 hors délai contre 6 pour la v2l). Justesse (juge) non mesurée : banc à faire avant toute prod.

## ligne 221 | section : Vitesse et coût par question (26/10)
- **#** : B120
- **Sujet** : Profil enregistré par le code plutôt que par le cerveau
- **Mesure** : L'outil `mettre_a_jour_profil` fait 3 891 caractères (le plus long des 11) ; sans lui, liste compactée à 3 538 jetons (-19 % du coût environ). Extraction par mistral-small sur les 12 messages du banc de démo : outil facultatif, rate « J'aime les maths » ; outil forcé, invente « lycéen en terminale » pour « Si je rate PASS » ; une réponse de Mistral en 11,8 s pendant la sonde.
- **Proposition** : Pas prêt : consigne à écrire, appel en parallèle du filtre, jamais bloquant, jugé sur des conversations à plusieurs messages. Classé 6e.

## ligne 222 | section : Vitesse et coût par question (26/10)
- **#** : B121
- **Sujet** : Contrôle des paires places/taux : faux positif sur un numéro d'établissement
- **Mesure** : Éclaireur du 26/10, Q5 : « Lyon 1 150 places, 40 % » lu comme 1 150 places, « Lyon 3 60 places, 33 % » comme 360 ; les deux paires sont justes (vérifié dans la base). Le motif accepte une espace comme séparateur de milliers. Concerne le contrôle hors ligne (`analyse_fournisseurs.py`, `analyse_banc.py`), à reprendre dans B111.
- **Proposition** : Exiger qu'un nombre à espace de milliers ne suive pas un nom propre ou un numéro (« Lyon 1 », « Paris 8 ») ; témoin : ces deux phrases.

## ligne 230 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B117
- **Sujet** : Domaine économie-gestion absent de la base
- **Mesure** : Test d'accès du 22/10 sur la base de prod `8f1827b322de` (`docs/domaines/eco_gestion/mesures/acces_avant_2026-10-22.md`) : « licence d'économie » rend 12 LAS sur 20 fiches et 0 licence d'économie ; « DCG » rend 0. Périmètre coeur mesuré : 2 799 fiches Parcoursup 2025, 1 127 parcours MonMaster 2025 (`perimetre_2026-10-22.json`).
- **Proposition** : **Lot 1 construit le 22/10** (hors BTS) : 1 182 fiches Parcoursup, 175 apprentissage, 1 237 masters, contrôles T-ECO-* verts avec leurs leviers (`tests/test_eco_gestion_lot1.py`) ; test d'accès sur la base relue : 109 vert, 1 accepté, 3 rouges en cours (DSCG, expert-comptable, avocat). **Lot 2 (BTS) restant** : 1 722 fiches du fichier principal et 4 121 en apprentissage (GPME 788, CG 518, mesure du 22/10, `perimetre_2026-10-22.json`).

## ligne 231 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B118
- **Sujet** : « prépa ECG » lu comme toutes les prépas
- **Mesure** : Même test : `chercher_formations` lit « prépa ECG » comme `types = cpge` et rend 508 prépas scientifiques, 0 ECG (aucune n'est en base).
- **Proposition** : **Corrigé dans le lot 1, par mécanisme** (`src/v2/prepas.py`, voies ECG, ECT, D1, D2 et « prépa éco » ; levier `prepa_eco_ignoree`). Témoin du test d'accès : avant, 2 cas rendaient la chaîne des voies scientifiques ; après, 0 ; « prépa ECG » rend 276 ECG et aucune autre prépa.

## ligne 232 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B119
- **Sujet** : Phrase de périmètre figée dans le prompt et les outils
- **Mesure** : Prompt v7.1 (`docs/cerveau/v2/prompt_conseiller_v7_1.txt`, l. 58-59) et `PERIMETRE_VIDE` (`src/v2/outils.py`, l. 106) nomment « maths, informatique, numérique, santé ».
- **Proposition** : **Corrigé dans le lot 1, par mécanisme** (`src/v2/perimetre.py`) : phrase calculée depuis la base (4 domaines couverts, 8 non couverts dont le droit), prompt v8 à emplacement `{{PERIMETRE}}` (sha `6cc3df7891b4`, **à valider par Matteo**), note sur une recherche qui nomme un domaine non couvert ; leviers `perimetre_fige`, `perimetre_sans_droit`.

## ligne 233 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B127
- **Sujet** : Suite d'une prépa éco non collectée
- **Mesure** : Lot 1 : ECG, ECT, D1, D2 reconnues, la sortie dit « 2e année, concours des écoles de commerce, banques BCE et Ecricome, écoles : pas encore relue dans ma base » (`prepas.HORS_LOT_ECO`). Aucune source BCE ni Ecricome n'est au manifeste (22/10).
- **Proposition** : Relever les banques BCE et Ecricome (écoles, épreuves) comme SCEI pour les prépas scientifiques ; contrat à écrire.

## ligne 234 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B128
- **Sujet** : Insertion des masters éco non relue
- **Mesure** : Section 6 de RELECTURE-lot1.md non validée (13393) : 1 111 rattachements InserSup de masters éco restent `propose` (échantillon de 43 préparé, graine 20261022). Effet : un master éco dit « insertion à relire ». Décision de Matteo 13521 (26/10, 3 A) : règle validée ; ligne `eco_gestion` posée dans `regles_relues_fil.csv`, effet à la reconstruction (1 111 masters, 1 829 liens). Appliqué le 26/10 : base de la v2p 2389eda134b9, 1 829 liens valide, 1 111 insertions rendues (diff table par table contre 2e84c02478c2).
- **Proposition** : Montrer l'échantillon à Matteo ; recopier sa réponse (ligne `paysage_mention_master` du périmètre `eco_gestion`).

## ligne 235 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B129
- **Sujet** : Écoles de commerce sans métiers
- **Mesure** : 259 écoles (Parcoursup et apprentissage) : `metiers` répond « pas encore relié » ; case acceptée par Matteo (13393). Contrat, section 3 : les métiers Onisep sont attachés à un programme d'école nommé (77 métiers, 46 libellés).
- **Proposition** : Lien école par école, par libellé exact (R1 du contrat Métiers), si Matteo le demande.

## ligne 236 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B130
- **Sujet** : DSCG, l'étape après le DCG
- **Mesure** : Décision Q5 (13369) ; source relevée le 22/10 : fiche Onisep du DCG (FOR.351), « Poursuites d'études : ... une poursuite d'études est possible en diplôme supérieur de comptabilité et de gestion ». Test d'accès : « DSCG » refusé par `metiers`. Décision de Matteo 13521 (26/10, 2 A) : accepté pour le lot 1, reste ouvert avec sa piste.
- **Proposition** : Non fait dans le lot 1 : la page onisep.fr n'a pas de licence établie dans nos références (`sources_statut.csv`), et les vues ne rendent qu'une source ouverte. Collecter Idéo-Formations (Onisep, ODbL), qui porte les poursuites d'études, puis une étape `etape:dscg` (mécanisme de `etapes_relevees.csv`) ; ou faire établir la licence de la page.

## ligne 237 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B131
- **Sujet** : R1 appliquée aux BUT
- **Mesure** : 37 métiers de BUT (TC, GACO) retirés par R1 en 13393 ; Jarvis a rouvert le point (13402), Matteo suit la reco de ne pas appliquer R1 aux BUT (13404), confirmation attendue dans le terminal de Claudette 2. Rejets isolables : note « appliquée aux BUT et au DCG, 13393 » dans `liens_metiers_decides.csv`.
- **Proposition** : Fermé le 22/10 (Matteo dans le terminal de Claudette 2) : 37 lignes retirées par script (f6d53df5), base 2e84c02478c2 ; diff : exactement 37 liens `rejete` -> `valide`, rien d'autre (533fd59a).

## ligne 238 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B132
- **Sujet** : « Sciences de l'ingénieur » nommé non couvert
- **Mesure** : La phrase de périmètre (B119) nomme non couverts tous les libellés d'affichage relus sans raison d'inclusion, dont « les sciences de l'ingénieur », alors que les écoles d'ingénieurs d'informatique sont en base (rangées ingénieur, incluses par l'informatique).
- **Proposition** : À surveiller à l'éclaireur : une réponse qui dirait « je ne couvre pas les écoles d'ingénieurs » serait fausse.

## ligne 239 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B133
- **Sujet** : Libellé d'un noeud de master changé par le périmètre du fil
- **Mesure** : Construction du 22/10 : « Comptabilité - contrôle - audit » (1 graphie de l'annexe sur 5) devenu « Comptabilité-contrôle-audit » ; le libellé dépendait des licences atteintes. Règle neuve : graphie majoritaire de l'annexe, indépendante du périmètre (300 libellés sur 301 inchangés).
- **Proposition** : Fermé dans le lot 1 ; l'écart est compté par T-ECO-ANCIENNES.

## ligne 240 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B134
- **Sujet** : Métier d'un domaine non couvert
- **Mesure** : Test d'accès : `metiers` sur « avocat » répond « pas encore relié » sans dire que le droit n'est pas couvert (la note de périmètre ne s'ajoute qu'aux recherches). Décision de Matteo 13521 (26/10, 2 A) : accepté pour le lot 1 ; rangé avec le futur lot droit.
- **Proposition** : Étendre la note au sens métier vers formation si Matteo le juge utile ; sinon case à accepter.

## ligne 241 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B135
- **Sujet** : Voies PCSI, PTSI, BCPST, TSI, TPC, TB non reconnues (pré-existant)
- **Mesure** : Test d'accès du 22/10, mêmes sorties sur le code de main et la base de prod : « prépa PCSI » lu comme toutes les prépas (6 PCSI sur 20 avant, 5 après, les ECG s'ajoutant au lot des prépas) ; `metiers` et `suites` sur « PCSI » refusent (« précise le niveau », « mention de licence »). Le lot prépas n'a relu que MPSI et MP2I. Décision de Matteo 13521 (26/10, 2 A) : accepté pour le lot 1, reste ouvert avec sa piste.
- **Proposition** : Étendre `prepas._VOIES` et la chaîne aux autres voies scientifiques (données de l'arrêté de 1995 et de SCEI déjà collectées pour les 2e années) ; contrat à écrire.

## ligne 242 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B136
- **Sujet** : Rapprochement de nom absurde dans `metiers`
- **Mesure** : Suite complète du 22/10 (base 3bf1c42f6f27) : « astronaute » répond « pas encore relié », métier proche « responsable des produits structurés actions » (métier éco relu en 13393) ; avant le lot, aucun rapprochement.
- **Proposition** : Regarder la règle de proximité des noms (un rapprochement sur un fragment de mot se lit comme une suggestion) ; à juger avec les sorties de l'éclaireur.

## ligne 243 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B137
- **Sujet** : Référence de dérive (T-DERIVE) non tenue à jour
- **Mesure** : Mesure du 22/10 sur 3bf1c42f6f27 : `derive_reference.csv` (1 976 lignes, dernier commit 35b55a1e du 04/10) couvre 312 des 2 392 taux d'emploi publiés ; T-DERIVE ne compare que les faits de la référence : les faits ajoutés depuis (lot insertion, lot 1 éco-gestion) ne sont pas protégés contre une dérive entre deux constructions. Le levier `derive` visait un fait hors référence et ne rougissait plus (pointé le 22/10 sur le premier fait couvert). Décision de Matteo 13521 (26/10, 4 B) : couverture exigée ; `controle_derive` rougit sur un fait hors référence (tests `test_derive_couverture.py`) ; geste de remise au vert `docs/domaines/eco_gestion/lot1/ecrire_reference_derive.py` (essai 26/10 sur 2e84c02478c2 : 7 435 faits sur 9 245 hors référence, 0 faute après). Appliqué le 26/10 : référence figée depuis 2e84c02478c2 (747cdf50) ; la base de la v2p 2389eda134b9 passe T-DERIVE sans faute (0 fait hors référence, comme écrit avant).
- **Proposition** : À arbitrer par Matteo : réécrire la référence par `--ecrire-reference-derive` (geste nommé) à chaque lot qui ajoute des faits, ou exiger la couverture dans T-DERIVE.

## ligne 244 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B138
- **Sujet** : Table des sigles tirée de la base non régénérée par le lot
- **Mesure** : Suite complète du 22/10 : `src/v2/sigles_base.json` (base 9b47dad5f5e5) sans les 76 sigles des masters éco (CCA, GRH, QSE...) ; témoin « CCA » : 1 fiche avant, 3 après régénération. Le test d'accès du lot n'avait cherché les masters que par leur nom complet, pas par leur sigle. Mesure du 26/10 (base de la v2p 2389eda134b9, décisions 13521) : `sigles_base.json` et `enrichissement_recherche.json` régénérés depuis cette base, depuis la base du lot 2e84c02478c2, et comparés au commité : seul le champ de provenance (`_base`, `empreintes.base`) diffère ; contenu identique, laissé tel quel (src_v2_sha inchangé). Le générateur de l'enrichissement cherche l'export RNCP à `data/raw/rncp/`, alors qu'il est à `data/raw/metiers/` (passé en `--rncp`).
- **Proposition** : Fermé dans le lot 1 (table régénérée par `python -m src.collect.sigles_base`) ; pour les lots suivants : régénérer les tables tirées de la base avec la base, et une ligne « sigle » par type au test d'accès.

## ligne 245 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B139
- **Sujet** : Recherche géographique vide : pas de « plus proches » au-delà du rayon (pré-existant)
- **Mesure** : Éclaireur éco du 22/10, E13 : licences éco en apprentissage à 30 km de Lille (0), puis départements 59 et 62 (0), arrêt ; à 100 km, psup_app:50265 (Amiens) sort. La consigne « élargis ou reformule » date d'avant le lot (b3d9dfc2, étape 4).
- **Proposition** : Proposer, sur un vide avec `pres_de`, les fiches les plus proches au-delà du rayon (distance dite) ; contrat à écrire, tous domaines.

## ligne 246 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B140
- **Sujet** : LAS listée comme « licence » dans une recherche de licences (pré-existant)
- **Mesure** : Éclaireur éco du 22/10, E11 : psup:28420 « Licence - Portail Droit - parcours Droit » (LAS, 70 places) sans marque de type sur sa ligne, présentée comme la licence de droit de Toulouse Capitole ; même sortie avec le code de main sur la base de prod 8f1827b322de. Banc de recette v2n (26/10) : sur E11, la réponse de secours après échéance ouvre sur psup:28420 avec ses chiffres de passage en médecine (K4 rouge, `lecture_K.json`).
- **Proposition** : Écrire le type (LAS, accès santé) sur la ligne de résultat d'une LAS rendue par un filtre `licence`.

## ligne 247 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B141
- **Sujet** : Défauts de forme vus à l'éclaireur éco du 22/10
- **Mesure** : E8 : « Auditeur externe... pardon : » laissé dans la réponse, « la dernière colonne » sans colonnes ; E9 : « elle mène vers des masters » en tête (le corps dit « compatible »). Banc de recette v2n (26/10, Mistral) : E9 ouvre encore sur « elle mène surtout vers des masters » ; E8 sans ses défauts ; E6 répète trois fois un intitulé brut (`lecture_K.json`).
- **Proposition** : Notés, aucune retouche du prompt à la main (règle de Matteo) ; à relire au banc de recette.

## ligne 248 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B142
- **Sujet** : Une mention de master comptée deux fois par sa graphie dans `suites`
- **Mesure** : Éclaireur éco du 22/10, E14 (licence Économie et gestion) : « Analyse et politique économique » (20 masters, graphie MonMaster 2025) et « Analyse et politique économiques » (sans master, graphie de l'annexe 2026) listées comme deux mentions.
- **Proposition** : Rapprocher les graphies de l'annexe et de MonMaster au singulier et pluriel près (règle relue), puis recompter les 80 de la licence.

## ligne 249 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B146
- **Sujet** : Échéance de 120 s atteinte plus souvent par la v2n, avec réponse de secours
- **Mesure** : Banc de recette v2n du 26/10 (Mistral, même date figée que la v2l, `results/multiversion/2026-10-26_recette_v2n/RAPPORT.md`, section 4) : vertical, 6 tours sur 79 en échéance dont 4 secours (v2l : 2, 0 secours) ; éco 3 sur 16 dont 1 secours (E11). Les 4 secours sont les 4 plus fortes baisses de note et font, avec V-INF-20.1, l'échec sur D1a. Latence des 79 tours : +12,0 %, dont volume produit +6,6 % et débit de Mistral -4,8 %. Non mesuré : la part du lot et celle du fournisseur dans les échéances. Déjà vu : E7 en échéance à l'éclaireur Scaleway du 22/10 (121,03 s). Diagnostic hors ligne du 26/10 (`docs/domaines/eco_gestion/lot1/mesures/diagnostic_recette/DIAGNOSTIC.md`) : V-INF-20.1 vient du modèle (sorties d'outils identiques à l'octet avec et sans le lot, sauf la phrase de périmètre B119) ; K4/E11 passe par le secours (B147) et B140, tous deux antérieurs au lot.
- **Proposition** : Mesure proposée (RAPPORT, section 6) : les 5 conversations en échéance et E11, 3 fois sur v2l et sur v2n en alternance, ~6,2 USD, sur go. Donnée d'entrée du lot vitesse (plafond avec repli, B145).

## ligne 250 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B151
- **Sujet** : La réponse de secours perd la note de domaine non couvert
- **Mesure** : Banc de recette v2n du 26/10, E11 (« licence de droit à Toulouse ») : 3 des 7 recherches du tour portent la note R3 du contrat éco-gestion (rejoué hors ligne, `mesures/diagnostic_recette/sorties_lot.json`) ; la réponse de secours (`Pipeline._secours`, inchangée depuis 884ab4a7 du 01/10) ne liste que les fiches lues et leurs chiffres : le droit n'y est jamais dit non couvert.
- **Proposition** : Faire porter au secours la note de domaine non couvert d'une recherche du tour (touche `src/v2` : à faire avec un lot, contrat et test).

## ligne 251 | section : Domaine économie-gestion (ordre 2026-10-22-1440, contrat ; lot 1 : ordre 2026-10-22-1450, branche feat/eco-gestion-lot1)
- **#** : B161
- **Sujet** : Valeur affirmée sans avoir été lue (fiche lue sans son détail)
- **Mesure** : Banc de recette v2p du 26/10, V-INF-12.0 (erreur classée) : « BUT Informatique, IUT de la Martinique [...] il existe aussi en alternance » ; `lire_fiche` sans `detail` ne montre pas « Existe en alternance » (seulement « 22 autres chiffres sur cette fiche [...] dont : Existe en alternance ») ; dans la base de la v2p, `valeur` alternance de psup:35520 = 0. Le vérificateur ne contrôle pas les affirmations non chiffrées. Sujet de fond nommé par Matteo (13581, 26/10) à la mise en prod de la v2p malgré l'échec sur D1a (`results/multiversion/2026-10-26_recette_v2p/RAPPORT.md`, section 6).
- **Proposition** : Faire contrôler par le vérificateur les affirmations « existe en alternance / en apprentissage » contre la valeur de la fiche, ou faire rendre cette valeur dans la lecture courte ; mesure : V-INF-12.0 rejoué, contre la v2l.

## ligne 262 | section : Lot vitesse, v2o (26/10)
- **#** : B147
- **Sujet** : Réécriture lancée sans budget de temps restant
- **Mesure** : Les 2 échéances de la v2l au vertical du 13/10 : V-INF-07.0, rédaction de 80,4 s (12 430 jetons) puis réécriture coupée par l'échéance après 32,6 s ; V-SAN-09.0, rédaction de 57,2 s (10 327 jetons) puis réécriture coupée après 45,5 s ; secours « brouillon » les deux fois (`v2l__vertical.jsonl`). Le plafond par appel de la v2o (12 000) ne les vise pas : estimation sur les traces, 0 sur 2 évitées (`docs/vitesse/lot1/mesures/plafond_sur_traces.txt`, borne haute).
- **Proposition** : Avant une réécriture, comparer le temps restant à la durée qu'elle demande (au débit du tour) ; trop court : rendre le brouillon nettoyé sans attendre l'échéance, ou plafonner la réécriture au temps restant. À mesurer sur les traces avant de coder.

## ligne 263 | section : Lot vitesse, v2o (26/10)
- **#** : B148
- **Sujet** : Chez Mistral, `reasoning_effort` ne coupe pas le raisonnement de zai-glm-5-3
- **Mesure** : Sonde du 26/10 (`docs/vitesse/lot1/sondes/repli_mistral.json`, `prefixe_mistral.json`, 0,173 USD) : `none` refusé (400) ; `low`, défaut et mode préfixe rendent 3 000 jetons de raisonnement sur 3 000 et aucun texte. Chez Scaleway, `low` ne raisonne pas (un cas, Q5 du 26/10). Le repli de la v2o est donc un nouveau tirage chez Mistral, et quasi immédiat chez Scaleway (supposé).
- **Proposition** : Tant que la prod sert le cerveau chez Scaleway : rien. Si la prod revient chez Mistral, le repli ne protège plus de la longue traîne : le dire dans la procédure de retour arrière ; reprendre la sonde si Mistral change ses valeurs admises.

## ligne 264 | section : Lot vitesse, v2o (26/10)
- **#** : B149
- **Sujet** : Plafond de sortie fixe avec repli (L3) : nuisible quand le repli ne coupe pas le raisonnement
- **Mesure** : Banc vertical de la v2o du 26/10 chez Mistral (`results/multiversion/2026-10-26_recette_v2o/point_etape_vertical.json`, code 5da9d893b4fe) : 16 tours à l'échéance contre 2 pour la v2l, 10 secours contre 0 ; 11 des 16 causés par le plafond (11 appels coupés à 12 000 jetons après 31 à 88 s, 10,6 % des rédactions contre 5,5 à 6,9 % estimés), 5 replis sur 6 coupés à leur tour à 6 000 (`low` raisonne chez Mistral, B148), les autres sans le temps de jouer. Couper jette le raisonnement déjà payé et attendu. L3 éteint (`PLAFOND_ACTIF = False`, décision de Jarvis du 26/10), code et tests gardés.
- **Proposition** : Plafond relié au temps restant plutôt que fixe ; repli seulement chez un fournisseur dont on a mesuré qu'il coupe le raisonnement (Scaleway, un cas) ; ne couper que si le repli peut tenir dans le temps qui reste. Toute reprise : banc chez le fournisseur qui servira.

## ligne 266 | section : Lot vitesse, v2o (26/10)
- **#** : B150
- **Sujet** : Délais dépassés très variables d'une passe à l'autre chez Mistral
- **Mesure** : Rejeu ciblé du 26/10 après-midi (`results/multiversion/2026-10-26_rejeu_v2o_l2/rejeu.json`) : la v2l, inchangée, atteint l'échéance sur 6 des 16 tours visés contre 2 le 13/10, débit par appel 215 jetons/s contre 242 ; la v2o-L2, jouée en alternance le même après-midi, 3 sur 16 à 246 jetons/s. Comparer une version du jour à une référence d'un autre jour sur le nombre d'échéances mesure aussi le jour.
- **Proposition** : Tout point dur sur les échéances : référence rejouée le même jour en alternance (comme ce rejeu), pas une copie d'un autre jour. Éclaire B146 (branche éco-gestion).

## ligne 275 | section : Lot vitesse 2, analyse (26/10)
- **#** : B152
- **Sujet** : Chez Scaleway, glm-5.3 accepte « sans réflexion »
- **Mesure** : Sonde du 26/10 (`docs/vitesse/lot2/sondes/sonde_glm52.json`) : `reasoning_effort: "none"` rend 0 jeton et 0 caractère de réflexion sur glm-5.3 comme sur glm-5.2 (témoin par défaut : 442 à 690 jetons sur les mêmes appels réels) ; premier appel d'une question en 1,2 à 3,2 s contre 4,1 à 5,8 s ; `low` presque autant (7 et 22 jetons). `thinking: disabled` et `chat_template_kwargs.enable_thinking=false` sont ignorés par Scaleway. Contraire à la doc Z.ai (réflexion forcée sur 5.3). Gain estimé, « none » au premier appel : -3,2 s par question en médiane, -11 s au p90, -6 % de coût (`docs/vitesse/lot2/mesures/gain_sans_reflexion.txt`, 18 tours exacts).
- **Proposition** : Piste 1 du rapport : « none » au premier appel du tour, glm-5.3, après B153 ; éclaireur de 12 questions (3 USD) puis banc vertical alterné le même jour chez Scaleway (25 USD), sur go. **27/10 : codée (v2q, `af94973e`), éclaireur VERT** (`results/multiversion/2026-10-27_eclaireur_v2q/RAPPORT.md`, 2,58 USD) : 0 jeton de réflexion au premier appel sur 12, premier appel -9,5 s en médiane appariée, tour entier -17,8 s (-10,0 s hors échéances, 7 paires), échéances 1 contre 5, coût -4,6 % ; banc vertical justifié, avec B170 et B155 dans sa règle. **Banc vertical du 27/10 chez Scaleway** (`results/multiversion/2026-10-27_banc_v2q/RAPPORT.md`, 20,62 USD) : échec sur D1b (« références » -0,152), marqué « dépend du débit » (-0,02 sur les 50 paires à débit normal) ; temps tenu (-11,34 s hors échéances) ; défaut propre à la piste 1, hors juge : réponses directes sans recherche et raisonnement servi en clair (B173). Piste 1 non retenue telle quelle.

## ligne 276 | section : Lot vitesse 2, analyse (26/10)
- **#** : B153
- **Sujet** : La bascule vers Mistral rejoue les réglages de l'appel Scaleway
- **Mesure** : `src/api/cerveau.py`, `complete` : `kw2 = {**kw, "model": MODELE}` garde `reasoning_effort` ; Mistral refuse `none` (400, B148). Un appel « none » refusé par Scaleway (429, 5xx) tomberait en panne au lieu d'être servi par Mistral. Lu dans le code le 26/10, non exécuté.
- **Proposition** : Avant B152 : retirer ou traduire `reasoning_effort` dans le rejeu chez Mistral, avec un test qui échoue sans la correction. **27/10 : non codé, reporté après l'éclaireur (avenant de Matteo 13601)** ; éclaireur sans aucun secours chez Mistral (40 appels de la v2q sur 40 servis par Scaleway), donc sans panne B153. La piste 1 passe l'éclaireur : à coder avant le banc vertical ; `feat/vitesse-lot2` ne part pas en prod sans lui. **Codé le 27/10 après l'éclaireur** (go de Jarvis), **non fusionné** (la v2q ne part pas en prod, 13649 ; sans « none » envoyé, le défaut ne se produit pas en v2p), gardé par `archive/feat/vitesse-lot2` : `src/api/cerveau.py`, `EFFORTS_REFUSES_MISTRAL` (« none » seul retiré du secours, `low` gardé, `effort_retire` relevé), levier `secours_rejoue_effort` ; témoins : `docs/vitesse/lot2/temoins_b153.txt` (2 rouges sur la version fautive, verts après).

## ligne 277 | section : Lot vitesse 2, analyse (26/10)
- **#** : B154
- **Sujet** : glm-5.2 sans réflexion se trompe en choisissant les recherches
- **Mesure** : Même sonde, 3 questions : V-INF-17.0 répondue sans aucune recherche ; V-SAN-03.0 « IFSI le plus accessible » trié par taux d'accès croissant ; V-INF-01.0 juste. Aussi rapide que glm-5.3 « none ».
- **Proposition** : Ne pas retenir glm-5.2 tant que glm-5.3 « none » est disponible chez Scaleway (B152).

## ligne 278 | section : Lot vitesse 2, analyse (26/10)
- **#** : B155
- **Sujet** : « none » choisit moins de recherches au premier appel
- **Mesure** : Même sonde : glm-5.3 « none » saute la procédure officielle les 2 fois où le témoin la demandait (V-INF-17.0, V-SAN-03.0), et le tri du taux d'accès une fois ; profil avec une `zone_visee` en texte au lieu d'objets (supposé refusé par le schéma, non exécuté). Une passe, premier appel seulement.
- **Proposition** : Points durs du banc de B152 : nombre d'appels par tour, réponses sans recherche, garanties, verdict du juge sur la complétude.

## ligne 279 | section : Lot vitesse 2, analyse (26/10)
- **#** : B156
- **Sujet** : Lignes rendues deux fois dans un même tour
- **Mesure** : `docs/vitesse/lot2/mesures/sorties_outils.txt` (354 tours, bancs Mistral) : 9 % de l'entrée apportée par les outils (0,24 M jetons sur 2,80 M, chaque sortie comptée autant de fois qu'il reste d'appels), environ 1,5 % du coût d'une question chez Scaleway ; définitions identiques sous deux libellés d'une même fiche : 3 % des sorties.
- **Proposition** : Renvoi « déjà rendu plus haut » à la place d'une ligne répétée ; à joindre à un autre lot, banc jugé ; pas seul.

## ligne 280 | section : Lot vitesse 2, analyse (26/10)
- **#** : B157
- **Sujet** : Deux champs de fiche jamais repris
- **Mesure** : Même mesure : « Nombre de candidatures lors de la campagne précédente » 0 sur 111, « Effectif national de la cohorte » 0 sur 33 ; 7 600 jetons sur 2 250 000 de sorties (0,3 %). Autres champs rarement repris mais repris (« Candidats classés » 2 sur 243) : gardés (règle de Matteo : n'enlever que ce qui n'a jamais servi).
- **Proposition** : Les retirer du texte rendu au modèle, pas de la base ni des valeurs du vérificateur ; avec B156.

## ligne 281 | section : Lot vitesse 2, analyse (26/10)
- **#** : B158
- **Sujet** : Lecture des fiches trouvées : un appel au modèle de plus
- **Mesure** : `docs/vitesse/lot2/mesures/recherches_evidentes.txt` : 110 appels sur 846 ne font que lire des fiches rendues plus tôt dans le tour (5,5 % du temps du cerveau, 12 200 jetons d'entrée par appel) ; 25 appels indépendants auraient pu partir avec le précédent.
- **Proposition** : Avant tout code, mesurer sur les traces combien de ces lectures portent sur le premier candidat d'un `trouver_formation` à score 1 (lecture d'office possible sans ajouter de fiches inutiles).

## ligne 282 | section : Lot vitesse 2, analyse (26/10)
- **#** : B159
- **Sujet** : Prérécupération des recherches par règle : peu de prise
- **Mesure** : Même mesure : premier appel de recherche devinable en entier par une règle simple dans 67 cas sur 240 (28 %, 4,1 % du temps, borne haute) ; `chercher_connaissance` bloque 165 cas (question reformulée par le modèle).
- **Proposition** : Ne pas bâtir la prérécupération générale ; seule piste ouverte, mesurer la recherche de procédures sur la question brute de l'élève (embedding, quelques centimes, sur go).

## ligne 283 | section : Lot vitesse 2, analyse (26/10)
- **#** : B160
- **Sujet** : Journal de prod sans les outils de chaque appel
- **Mesure** : Le journal par appel (PR #284) garde fournisseur, secondes, jetons, raison de fin, mais pas les noms des outils demandés : le rôle d'un appel (profil, recherche) ne se lit pas en prod ; un seul tour journalisé ainsi au 26/10 18h.
- **Proposition** : Ajouter les noms des outils demandés (jamais leurs arguments) à chaque entrée `appels` ; utile pour suivre B152 en prod.

