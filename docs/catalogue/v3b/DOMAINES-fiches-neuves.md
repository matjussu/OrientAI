# V3b couche 1 : domaine des fiches neuves d'écoles spécialisées (mesure du 18/11/2026, rien n'est appliqué)

Demande de Jarvis du 18/11 : tableau (fiche, NSF, domaine proposé) avant toute application ; un cas ambigu reste en
`non_precise`. Script : `tables/mesurer_domaines_neuves.py` (lecture seule ; export RNCP du 17/11, `Nsf.csv` ; base
servie en immuable pour la colonne « par l'UAI »).

Règle proposée : celle de la base pour les mentions neuves (`base_etape_c`, « MENTION:nsf:grp:<code> ») : le groupe NSF
(trois premiers caractères) de chaque code NSF de la fiche RNCP donne une clé d'affichage par
`nsf_bts.GroupesBTS.cle_affichage` ; un seul domaine : proposé ; plusieurs domaines, aucun code ou aucune clé : ambigu,
reste `non_precise`.

**Compte** : 31 fiches neuves d'écoles spécialisées ; 2 ont déjà un domaine par la règle actuelle du module (domaine
unique des fiches Parcoursup du même UAI : ESSEC sciences des données, `eco_gestion` ; ESRA Paris DHEC, `arts`), toutes
deux ambiguës par la NSF : elles le gardent. Sur les **29 en `non_precise`** : **22 proposées**, **7 ambiguës**
(Gobelins, ISIT et EFREI, Émile Cohl Angoulême, Besign, IFM manager mode et luxe, EIML).

**À regarder** (conformes à la règle, surprenants) : n° 23, le Master of Science and Technology de Polytechnique préparé
à HEC, proposé `maths` (« 100 Formations générales » sans clé, « 110 pluri-scientifiques » -> `maths`) ; n° 30 et 31,
IFM créateur concepteur de mode et ESMOD, proposés `ingenieur` (groupe 242 Habillement : la clé d'affichage de la base
range l'habillement en `ingenieur`). Si tu les juges ambigus, ils restent en `non_precise`.

| # | Clé | Lieu | Diplôme (RNCP) | Codes NSF de la fiche RNCP | Domaine par l'UAI (règle actuelle) | Domaine proposé (NSF) | Statut |
|---|---|---|---|---|---|---|---|
| 1 | AF.104927|0754969U | Gobelins Paris - Campus Saint- | Concepteur et réalisateur de films d'animatio (RNCP42219) | 320v Spécialités plurivalentes de la communic -> lettres_com ; 323 Techniques de l'image et du son, métiers -> arts | non_precise | non_precise | ambigu : 2 domaines |
| 2 | AF.107753|0694081L | Brassart Lyon | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 3 | AF.107762|0333162H | Brassart Bordeaux | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 4 | AF.107770| | Brassart Lille | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 5 | AF.107801|0312830H | Brassart Toulouse | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 6 | AF.107814|0133934F | Brassart Aix-en-Provence | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 7 | AF.107825|0142385S | Brassart Caen | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 8 | AF.109038|0442443S | Brassart Nantes | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 9 | AF.109045|0673177P | Brassart Strasbourg | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 10 | AF.109049|0342464U | Brassart Montpellier | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 11 | AF.115719|0942381C | ISIT - Institut de management  | Management international et communication int (RNCP36962) | 128 Droit, sciences politiques -> droit ; 136g Langues étrangères appliquées au tourism -> lettres_com ; 310m Spécialités plurivalentes des échanges e -> eco_gestion | non_precise | non_precise | ambigu : 3 domaines |
| 12 | AF.121729|0694533C | École supérieure des professio | Diplôme supérieur en immobilier (RNCP41903) | 313 Finances, banque, assurances, immobilier -> eco_gestion | non_precise | eco_gestion | proposé |
| 13 | AF.122536|0756441U | Brassart Paris | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 14 | AF.13306|0922908L | École supérieure des professio | Diplôme supérieur en immobilier (RNCP41903) | 313 Finances, banque, assurances, immobilier -> eco_gestion | non_precise | eco_gestion | proposé |
| 15 | AF.133325|0941934S | EFREI Paris - campus de Villej | Management international et communication int (RNCP36962) | 128 Droit, sciences politiques -> droit ; 136g Langues étrangères appliquées au tourism -> lettres_com ; 310m Spécialités plurivalentes des échanges e -> eco_gestion | non_precise | non_precise | ambigu : 3 domaines |
| 16 | AF.138186|0161235F | École Émile Cohl | Dessinateur praticien (RNCP40341) | 134 Autres disciplines artistiques et spécia -> arts ; 320 Spécialites plurivalentes de la communic -> lettres_com | non_precise | non_precise | ambigu : 2 domaines |
| 17 | AF.139673|0333485J | École supérieure des professio | Diplôme supérieur en immobilier (RNCP41903) | 313 Finances, banque, assurances, immobilier -> eco_gestion | non_precise | eco_gestion | proposé |
| 18 | AF.145513|0923166S | Igensia alternance | RH et transformation digitale (RNCP41181) | 315 Ressources humaines, gestion du personne -> eco_gestion ; 315t Etablissement de la paie, recrutement du -> eco_gestion | non_precise | eco_gestion | proposé |
| 19 | AF.18764|0062120X | Besign - The Sustainable Desig | Designer (RNCP41956) | 134f Art et design -> arts ; 200n Conception de produits (sans autre indic -> ingenieur ; 233n Etudes et projets d agencement intérieur -> ingenieur | non_precise | non_precise | ambigu : 2 domaines |
| 20 | AF.22670|0754566F | Institut Français de la Mode | Manager international mode et luxe (RNCP42683) | 242 Habillement (y.c. mode, couture) -> ingenieur ; 312 Commerce, vente -> eco_gestion ; 320 Spécialites plurivalentes de la communic -> lettres_com | non_precise | non_precise | ambigu : 3 domaines |
| 21 | AF.23862|0753635U | Centre de formation des journa | Journaliste (RNCP37033) | 321 Journalisme et communication -> lettres_com | non_precise | lettres_com | proposé |
| 22 | AF.40087|0951266K | ESSEC Business School | Diplôme Sciences des données et techniques an (RNCP42392) | 114b Modèles mathématiques ; Informatique mat -> maths ; 300 Spécialites plurivalentes des services -> None ; 326 Informatique, traitement de l'informatio -> info | eco_gestion | non_precise | ambigu : 2 domaines |
| 23 | AF.43242|0783054W | École des Hautes Études Commer |  Diplôme de l'Ecole Polytechnique - Science e (RNCP42015) | 100 Formations générales -> None ; 110 Spécialités pluri-scientifiques -> maths | non_precise | maths | proposé (un code sans clé ignoré) |
| 24 | AF.48029|0753324F | École supérieure de réalisatio | Diplôme des hautes études cinématographiques  (RNCP41241) | 321v Production à caractère artistique : Réal -> lettres_com ; 323p Organisation, gestion : Production et ré -> arts ; 323w Techniques de l'image et du son, métiers -> arts | arts | non_precise | ambigu : 2 domaines |
| 25 | AF.50620|0755561M | École internationale de market | Diplôme d’études supérieures en marketing du  (RNCP41202) | 312 Commerce, vente -> eco_gestion ; 320 Spécialites plurivalentes de la communic -> lettres_com | non_precise | non_precise | ambigu : 2 domaines |
| 26 | AF.52015|0370760A | Brassart Tours | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 27 | AF.57728|0741628T | Brassart Annecy | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 28 | AF.68616|0383337W | Brassart Grenoble | Expert en conception, réalisation et animatio (RNCP39557) | 323n Techniques de l'image et du son, métiers -> arts | non_precise | arts | proposé |
| 29 | AF.69822|0593207R | École supérieure de journalism | Diplôme de journalisme (RNCP37034) | 321 Journalisme et communication -> lettres_com | non_precise | lettres_com | proposé |
| 30 | AF.74074|0754566F | Institut Français de la Mode | Créateur concepteur de mode (RNCP42678) | 240 Spécialites pluritechnologiques matériau -> ingenieur ; 241n Création textile -> ingenieur ; 242 Habillement (y.c. mode, couture) -> ingenieur | non_precise | ingenieur | proposé |
| 31 | AF.79545|0754107G | ESMOD international | Directeur de Création Mode et industries créa (RNCP39427) | 242 Habillement (y.c. mode, couture) -> ingenieur | non_precise | ingenieur | proposé |
