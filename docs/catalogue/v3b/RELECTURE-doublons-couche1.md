# V3b couche 1 : relecture de la règle de non-doublon sur 20 actions (18/11/2026)

Échantillon tiré par `mesures/m7_perimetre_couche1.py` (graine 20261118) parmi les 173 actions retenues qui entrent après
le bac et ont au moins une fiche Parcoursup candidate au même lieu (UAI) et au même niveau de sortie (« Bac + N ») :
classes D1 (une candidate, 101) et D2 (plusieurs, 72). Relu par Claudette 2, en lisant l'intitulé Onisep, l'intitulé
RNCP et l'intitulé Parcoursup de chaque candidate. Sortie brute : `m7_perimetre_couche1.json`, clé
`echantillon_doublons`.

| # | Classe | Diplôme (Onisep, RNCP) et lieu | Candidates Parcoursup | Verdict |
|---|---|---|---|---|
| 1 | D2 | Clermont SB, digital marketing et e-commerce (RNCP39421) | 23473 « Management International », 33551 « Digital Marketing et E-Commerce » | 33551 seule, par l'intitulé |
| 2 | D2 | Rubika Valenciennes, réalisateur de films d'animation (RNCP40325) | 8 fiches de l'école | 39636 et 39646, par l'intitulé ; les 6 autres sont le jeu vidéo et le design industriel |
| 3 | D1 | Excelia Cachan, management global (RNCP41010), 4 ans | 50523 « Bac + 4 », sans nom | probable (seule candidate) |
| 4 | D1 | Strate Lyon, designer industriel (RNCP38670) | 40123 « Bac + 5 », sans nom | probable (seule candidate) |
| 5 | D1 | IESEG Paris, DESAI (RNCP41013) | 31742 « Bachelor in International Business » | oui |
| 6 | D1 | ESSCA Bordeaux, programme grande école post-bac (RNCP36352) | 26008 « Bac + 5 » | oui |
| 7 | D2 | IPAG Nice, programme grande école (RNCP42567) | 26113, 26115, 26117, même intitulé générique | probable, les trois (aucun nom) |
| 8 | D1 | Camondo, architecte d'intérieur - designer (RNCP39543) | 26163, même nom | oui |
| 9 | D1 | SCBS Troyes, gestion et management des entreprises (RNCP40712) | 28974 « Bachelor en Management (BeM) » | oui |
| 10 | D1 | IDRAC Nantes, marketing et développement commercial (RNCP42388) | 444 « Bac + 3 », sans nom | probable (seule candidate) |
| 11 | D2 | SKEMA Lille, DESMIE (RNCP40811), 4 ans | 31991 sans nom ; 45549 « Management et Sciences de l'Ingénieur » | 31991 probable ; 45549 est un autre diplôme du même lieu (RNCP38764) |
| 12 | D2 | ESRA Nice, réalisation audiovisuelle (RNCP41242) | 26439, 26442, 26445 | 26439 seule ; 26442 (son) et 26445 (animation) sont deux autres diplômes |
| 13 | D2 | PSB, management général et international (RNCP38754) | 26223, 39862 « International Bachelor in Management », 49582 « Tech for Management » | 26223 et 39862 ; 49582 est un autre diplôme |
| 14 | D1 | EST Troyes, management du tourisme (RNCP41049) | 29429 « Bachelor Management du Tourisme » | oui |
| 15 | D1 | Audencia Saint-Ouen, management international (RNCP42387), 4 ans | 50576 « Global BBA » | oui |
| 16 | D1 | Excelia Orléans, commerce et management opérationnel (RNCP41009) | 32466 « BACHELOR BUSINESS » | oui, **mais** la même fiche est aussi la seule candidate d'un autre diplôme du lieu (communication multimédia, RNCP39676) |
| 17 | D1 | IMT-BS, management et nouvelles technologies (RNCP39439) | 23476 « Bachelor » | probable (seule candidate) |
| 18 | D2 | Rubika Valenciennes, réalisateur de jeu vidéo (RNCP42021) | 8 fiches de l'école | 44887, 44894, 44896 (trois spécialisations), par l'intitulé |
| 19 | D1 | EM Normandie, programme grande école post-bac (RNCP41053) | 26109, intitulé générique | probable (seule candidate) |
| 20 | D1 | Audencia La Roche-sur-Yon, gestion et management des entreprises (RNCP37975) | 35510 « Bachelor in Management » | oui |

## Ce que la relecture établit

- **Sur les 7 D2 tirées, l'intitulé Parcoursup départage les 5 qui nomment leur programme** (n° 1, 2, 12, 13, 18) ; le n° 11 en partie, le n° 7 pas du tout : plusieurs
  diplômes d'un même lieu au même niveau sont la règle dans les écoles d'art (Rubika, ESRA) comme de commerce.
- **7 rattachements sur 20 ne sont que « probables »** (n° 3, 4, 7, 10, 11, 17, 19) : la fiche Parcoursup ne nomme pas
  le programme (« Bac + 3 », « Formation des écoles de commerce et de management »).
- **Lieu et niveau seuls donnent de faux rattachements**. Le n° 16 est juste, mais la fiche 32466 serait donnée à deux
  diplômes. Un premier tirage, fait avant la correction de la règle des écoles de commerce publiques (périmètre de 338
  actions au lieu de 342), en a montré deux, du même lieu et de son voisin : l'Onisep ne liste à Orléans et à Tours que
  le bachelor « communication multimédia » (RNCP39676), et Parcoursup y a d'autres bachelors (32466 « BACHELOR
  BUSINESS » ; 31887, 31891 à Tours). Une fausse attribution donnerait à une fiche la valeur, le prix et les places
  d'un autre diplôme.
- **Un diplôme couvre souvent plusieurs vœux Parcoursup** (n° 2, 7, 13, 18) : la règle rattache un diplôme à N fiches,
  jamais une fiche à deux diplômes.

## Règle retenue pour la conception

Proposition automatique (lieu, niveau, mots de l'intitulé), puis **table relue ligne à ligne** avant tout ajout, comme
`doubles_licences.csv` : `data/reference/v3b_rattachements.csv`, une ligne par action Onisep, avec les fiches Parcoursup
retenues ou « aucune », le motif et le relecteur. Les 198 actions post-bac (D1, D2, N1, N2) y passent toutes, pas
seulement l'échantillon. Une fiche Parcoursup ne reçoit jamais deux diplômes (contrôle bloquant), et un « probable »
sans nom de programme est rattaché seulement si aucun autre diplôme du même lieu et du même niveau ne le réclame.
