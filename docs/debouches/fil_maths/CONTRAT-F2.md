# Fil des maths, marche F2 : le cerveau lit les domaines et les suites (version v2g)

Version 1.0, 04/10/2026, Claudette. Ordre 2026-10-04-1548 (Jarvis), choix A de Matteo (outil `suites`, 04/10 vers
16h15) ; conception validée par Jarvis le 04/10. Plan : `~/projets/_orientai-ref/fil-maths/PLAN-fil-des-maths.md`
(hors dépôt), sections c et e. Contrat de données : `docs/debouches/CONTRAT-donnees-debouches.md` v1.6 (16.7 et 17.7).
**Rien en prod, rien de mergé, aucun appel payant** : F3 (re-banc) et F4 (prod) ont chacun leur go.

## 1. Isolement : une version déclarée

F2 est la version **v2g** (`src/eval/multiversion/versions/v2g.py`) : la v2f plus un drapeau `fil` dans `catalogue()`,
`Pipeline()` et `Outils()`, sur le modèle de l'étape 6. Sans le drapeau, rien ne change :
- catalogue v2f identique à celui de main 2fc5f275 dans ses trois variantes (`test_catalogue_v2f_inchange`, empreintes
  b7e027a39069, 53a764bb976d et c07ac356c252, la dernière servie en prod) ;
- sorties des outils : le code F2 (couche base comprise) sur la base décidée a49826ee3c9f rend les 27 711 sorties de
  `preuve_socle.py` identiques à celles de l'ancien code sur la même base, 0 écart (04/10). Le témoin positif de cette
  comparaison est celui de la partie 1 (un fait modifié sur psup:10135 apparaît dans les écarts,
  `mesures/decisions_11360.json`) ;
- `src/api/v2.py` sert toujours la v2f ; le passage à la v2g est un geste de F4.

Ce qui change quand même, par construction : `src_v2_sha` vaut **7bf3d52df15b** (au lieu de 54c2ee199c5c), puisque
`src/v2` est modifié. `ATTENDU` n'est pas touché (consigne de Jarvis), donc deux tests rougissent sur la branche, et
c'est la garde qui fait son travail : `test_sha_src_v2_egal_a_celui_du_lanceur` (code) et `test_vraie_base_acceptee`
(base F1 locale). F4 les rend verts avec les empreintes du re-banc.

## 2. Filtre `domaines` (marche M3 des domaines)

- `chercher_formations` et `chercher_masters` reçoivent `domaines`, une liste fermée des 12 clés de `rangement_lu`
  (extraites par script de la base) : arts, droit, eco_gestion, info, ingenieur, lettres_com, maths, physique_chimie,
  sante, sciences_humaines, sport, vie.
- Lu sur le rangement **principal** seulement (validé par Jarvis). Mesure du 04/10 : « maths » en principal = 554
  fiches (374 post-bac : 165 licences, 165 prépas, 15 BUT, 13 autres, 11 CUPGE, 5 écoles ; 180 masters) ; avec les
  secondaires, 740, dont 58 LAS et 23 PASS.
- Le résultat porte un décompte par type, calculé avant la troncature (« Par type : cpge 165, licence 165... »),
  seulement quand le filtre est utilisé.
- Pas fait : `lister_valeurs` par domaine, et le tri principal avant secondaire du plan des domaines (sans objet, le
  filtre ne lit que le principal).

## 3. Outil `suites`

- Entrée : une mention de licence (`mention`) OU l'identifiant d'une fiche de licence (`id`), jamais les deux.
- Lecture : la vue `lien_lu` (liens `exact_code` ou `valide` d'une source ouverte). Une fiche passe par ses liens vers
  sa mention, sa seconde mention comprise ; puis les compatibilités de l'annexe de l'arrêté du 29/06/2026.
- Sortie : les mentions de master compatibles, chacune avec le nombre de masters de la base de cette mention (toutes
  les fiches MonMaster, mention normée comme pour les liens du fil), le libellé F0-3 à reprendre, et la source.
- Une mention inconnue rend les mentions proches couvertes ; une fiche hors du fil rend « aucune suite connue dans ma
  base », jamais un vide muet.
- Défaut trouvé au premier essai et corrigé : le compte ne voyait que les 180 masters reliés au fil (« Informatique :
  aucun master », faux ; 220 en réalité).

## 4. Contrôle C4 du vérificateur : une suite nommée sort d'un résultat d'outil

Le plan (section d) le demandait, et le contrat 9.2 sans l'avoir écrit.
- **Suite nommée** : une mention de master du lexique (215 formes normées : mentions nationales du fil et mentions
  MonMaster de la base), soit juste après « master(s) » (avec « mention », « en », « de », « du », « des » au plus
  entre les deux), soit en tête d'une puce en gras dans un bloc dont la dernière ligne hors puce parle de masters.
- **Adossée** si sa mention sort d'un résultat de `suites` dans la conversation, ou si c'est la mention d'un master
  rendu dans la conversation (recherche, fiche, comparaison).
- Sinon : réécriture (« Ces suites ne viennent d'aucun résultat d'outil de cette conversation... Appelle suites... »),
  puis retrait de la phrase porteuse (la ligne entière pour une tête de puce). Une phrase adossée de la même ligne reste.
- Trace : `garantie_suites`, `suites_nommees`, `c4_declenche`, `c4_seul` (réécriture due à C4 seul).
- Levier : `ORIENTIA_SABOTAGE_V2=suite_laisse_passer` (C4 ne relève rien) ; le témoin réel rougit sans lui et passe
  avec lui (`test_sabotage_suite_laisse_passer_fait_rougir`).
- **Mesure faite avant le code** sur les 12 réponses réelles du banc démo du 03/10 : Q3 marquée, et c'est un vrai
  positif, puisque la prod y donnait comme suites d'une licence de maths « Mathématiques (145 masters) »,
  « Informatique (300) »..., qui sont des secteurs MonMaster lus dans `lister_valeurs`. Q8 marquée mais adossée
  (masters rendus par `chercher_masters`). 0 ailleurs. Un premier prototype plus large (tout mot du lexique dans un
  bloc master) marquait aussi Q1 (une licence de maths), Q4 et Q7 (« santé ») : écarté.
- **Limites écrites** : C4 ne voit que les mentions de master du lexique. Les écoles, licences professionnelles et
  concours nommés comme suites passent hors de lui ; une mention de master absente de la base aussi. Sa précision est
  mesurée sur 12 réponses seulement : F3 la mesure sur les 10 questions, en 3 passes.

## 5. Catalogue et prompt

- Catalogue v2g : 18 818 caractères, contre 16 751 en v2f (+2 067 : `suites` 1 201, `domaines` +452 sur
  `chercher_formations` et +412 sur `chercher_masters`). Le plan supposait environ +1 500.
- Prompt v4 inchangé à l'octet (380505e5c9ff). Risque écrit au plan : sa ligne 30 réserve « les parcours » à
  `chercher_connaissance`, ce qui peut retenir le modèle d'appeler `suites`. Si F3 le mesure, une ligne v5 se propose
  avec la mesure, elle ne s'ajoute pas.

## 6. Règle de décision de F3 (écrite avant, plan section e, avec les deux demandes de Jarvis du 04/10)

Re-banc sur une instance de la branche, les 10 textes du banc démo, 3 passes, sous la garde de 2,8 USD par passe :
- Q1, Q2, Q3 : au moins un outil qui lit la base et au moins une formation désignée, dans 3 passes sur 3 ;
- toute suite nommée est adossée (garantie C4 verte) : 0 exception sur les 3 passes ;
- tout chiffre d'insertion de master porte son libellé et son année ;
- Q4 à Q10 : garanties inchangées, aucun appel en erreur de plus, coût par tour à +30 % au plus ;
- **réécritures dues à C4 comptées à part** : nombre de déclenchements (`c4_declenche`, `c4_seul`) et latence ajoutée
  (demande de Jarvis 1) ;
- **faux positifs de C4 sur les 7 questions hors maths (Q4 à Q10)** : critère explicite. Un déclenchement de C4 sur
  ces questions est relu, et tout faux positif est rapporté ; le seuil reste à fixer par Matteo avant le banc (reco :
  0 faux positif retiré d'une réponse, puisqu'un retrait abîme une réponse juste) (demande de Jarvis 2) ;
- sinon : pas de go prod, rapport des écarts.

## 7. Questions ouvertes (pour Matteo, pas tranchées ici)

- **Étage large de l'axe 6.2 lu sur les rangements principaux** (proposition du plan des domaines, section 2.4) : PAS
  appliqué. T-DOMAINE lit toujours `compatibilite_domaine`, et F1-1 option A l'a gardé entier. Le changer est un
  relâchement de garde, à décider à part.
- Seuil de faux positifs de C4 hors maths (section 6).

## 8. Backlog (relevé pendant F2, rien de fait)

- **F3 joué le 04/10** (ordre 2026-10-04-1729) sur une instance locale (`ORIENTIA_V2_VERSION=v2g`) : PAS de go F4,
  critère 1 rouge (Q1 à Q3 ne désignent aucune formation). Rapport : `results/demo/2026-10-04-f3/` (RAPPORT,
  LECTURE, decision.json). Leviers proposés à Matteo : `suites` rend des masters désignables (outil) ; Q1 et la règle
  de clarification du prompt v4 (décision de prompt).
- `suites` sur Q3 (passe 1) : le modèle dit ne pas avoir le détail de l'actuariat alors que l'outil vient de rendre 9
  masters d'Actuariat (lecture du résultat, pas de l'outil).
- C4 : la trame ne porte que la réponse finale ; ce que C4 a relevé dans le brouillon n'est pas mesurable de dehors.
- `est_v2` (`src/eval/multiversion/mesures.py`) ne reconnaît ni « v2f » ni « v2g ». Joué par le
  lanceur, le palier perdrait la latence et la vitesse du run (mesuré à la lecture du code, le 04/10 ; effet sur le
  re-banc du lot B non vérifié). Et `src/api/v2.py` sert la v2f, en dur, avec ses empreintes : rejouer le banc démo
  « sur une instance de la branche », comme le plan le prévoit, demande de choisir l'un des deux chemins avant F3.
- `/v2/fiches` (panneau) ne lit jamais l'insertion (G-P5) : les masters du fil n'y montrent pas la leur. Lot
  d'affichage (signalé par Jarvis à Matteo le 04/10).
- Raison affichée « insertion des masters non collectée » pour les 8 masters du fil sans ligne InserSup et pour les
  masters hors fil : plus exacte pour les premiers (contrat débouchés 17.7).
- `suites` n'accepte pas « maths » (il rend « Mathématiques » en proposition, à l'appel suivant) : un alias de
  mention, s'il manque au banc.
- `lister_valeurs` par domaine (plan des domaines, M3) : pas fait, non demandé par l'ordre.
- Renouvellement annuel de l'annexe (F0-1) : toujours au contrat débouchés 17.7.
