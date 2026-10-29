# Éclaireur 2 de la voie (b) contre la prod (v2s) : rapport (29/10 au soir, Claudette 2)

Go de Matteo 13810, relayé par Jarvis. Règle et avenant : `REGLE.md` de ce dossier (avenant du 29/10 : A = v2s, la prod
du jour ; (b) = v2sb ; base P2 sur les deux bras). Lecture : `lire_eclaireur.py`, écrit et témoigné avant le premier
appel (13 témoins verts). Sorties : `lecture.json`, `a_relire.md`.

## 1. Verdict selon la règle

**(b) ne passe pas** : C1a, C1c et C6 tombent. C1b, C2, C3, C4 et C5 sont tenus.

| Critère | A (v2s) | (b) (v2sb) | Verdict |
|---|---|---|---|
| C1a : échéances après la 1re rédaction, sur les 26 tours rédigés dans les deux bras | 0 | 3 (V-INF-19.1, V-MAT-14.1, V-SAN-05.1) | **tombé** |
| C1b : échéances pendant l'appel qui pose les jetons | sans objet | 0 | tenu |
| C1c : total des échéances, (b) au plus A + 2 | 0 | 4 | **tombé** |
| C2 : durée médiane du tour, (b) au plus 1,1 × A | 51,73 s | 47,93 s (0,927) | tenu |
| C3 : 0 paire fausse servie | sans objet | 0 sur 135 valeurs écrites depuis un jeton (§4) | tenu à la relecture |
| C4 : 0 mot changé servi | sans objet | 0 sur 12 tours vérifiés (ceux où des jetons ont été posés) | tenu |
| C5 : 0 « d'(chiffre », « de (chiffre », ni élision devant une valeur du code | 0 | 0 | tenu |
| C6 : aucune phrase juste retirée après la pose | sans objet | 3 phrases justes retirées sur 4 (§5) | **tombé** |

Totaux bruts des échéances, sans décider : A 0 sur 27, (b) 4 sur 27.

## 2. Ce qui a été joué

- 21 conversations, 27 tours par bras, en série, une conversation à la fois, bras alternés, chez Scaleway, le 29/10
  de 19h16 à 20h11 (dernier enregistrement du registre). Aucun arrêt pendant le jeu. Contrôle d'artefacts complet à chaque conversation, garde 402
  verte à chaque conversation. Appel qui pose les jetons fait avec l'effort low sur la 1re conversation de (b)
  (V-SAN-02.0 : 14 jetons, 3,3 s).
- **Coût facturé** : 7,679863 USD au registre (plafond 11), dont A 4,111309 et (b) 3,568554. Conversation la plus chère :
  0,502608 USD.
- **Un faux départ, de mon outillage** : à 19h16, la garde 402 cherchait la sortie de A dans le worktree, alors que A
  l'écrivait sous sa propre racine (le lien vers le dossier du tag, posé à l'éclaireur 1, était parti avec /tmp au
  crash). Arrêt après le 1er tour de A (V-SAN-02.0, 0,098 USD, gardé). Sortie et registre déplacés dans ce dossier,
  lien posé, garde rejouée verte, reprise sans rejouer ce tour. Journal du faux départ : `jouer_1_arret_racine.log`.

## 3. C1 : où sont tombées les 4 échéances de (b)

Mesuré sur la trace (`appels_modele`, `brouillons`, `verifications`, `appels_coupes`) :

| Tour | Fin de la 1re rédaction, A / (b) | Ce qui se passait à l'échéance en (b) | Ce que A a fait sur ce tour |
|---|---|---|---|
| V-SAN-05.0 | 95,1 s / jamais | 1er appel au modèle coupé à 98,9 s, avant toute rédaction (réponse vide servie) | rédaction finie, pas de réécriture |
| V-INF-19.1 | 44,1 s / 60,5 s | réécriture pour « absences » (une recherche vide) : appel fini sur `length` après 55,9 s, l'appel suivant coupé | même réécriture, finie en 42,7 s |
| V-MAT-14.1 | 78,2 s / 88,9 s | réécriture pour « absences » (`chercher_masters` vide), coupée après 31 s | pas d'absence, pas de réécriture |
| V-SAN-05.1 | 71,7 s / 108,2 s | réécriture pour « absences » lancée avec 12 s devant elle, coupée | pas de réécriture |

Lecture (elle ne révise pas le verdict, la règle a écrit C1a avant) :
- **Aucune des 4 ne vient de l'appel qui pose les jetons.** Sur ces tours, il n'a jamais été atteint.
- Les 3 échéances de C1a tombent pendant une réécriture pour « absences ». Ce chemin est le même code dans les deux
  bras : (b) ne retire que la réécriture pour les chiffres (`chiffres_reecrits = not self.pose_jetons`). C1a
  comptait « après la 1re rédaction » comme la zone où (b) agit. Ce banc montre que cette zone contient aussi un
  chemin commun : C1a ne sépare donc pas encore le mécanisme du hasard. Seul C1b le fait, et il est tenu.
- (b) n'est pas plus lent avant la 1re rédaction. Médiane de fin de rédaction : A 39,4 s, (b) 34,8 s. (b) finit plus
  tard que A sur 14 tours sur 26.
- **A est inhabituellement épargné.** 0 échéance sur 27, contre 3 sur 16 (éclaireur 1) et 5 sur 19 (banc de capture)
  pour la prod. À un taux de 23 % (8 sur 35), 0 sur 27 arrive avec une probabilité d'environ 0,1 %. (b), avec 4 sur
  27 (15 %), est dans le taux habituel. La cause n'est pas établie.
- Constat commun aux deux bras, hors de la voie (b) : une réécriture est lancée sans garde de temps (12 s restantes
  sur V-SAN-05.1). L'appel qui pose les jetons, lui, en a une (25 s). BACKLOG B305.

## 4. C3 : les 135 valeurs écrites depuis un jeton

Relecture en trois passes, base P2 en lecture seule :
1. **112 valeurs** : leur ligne porte le marqueur `[[id]]` de leur formation, ou nomme son établissement ou sa commune.
2. **22 valeurs** sans nom de lieu dans la ligne (13 options du PASS de Lille, IUT de Lens, 3 formations de
   Strasbourg) : relues une par une contre la base. Le libellé de la ligne est l'option (`specialite`) ou l'intitulé
   de la fiche du jeton, et la valeur est la sienne (taux d'accès et places, session 2025).
3. **1 valeur** : V-INF-08.0, chiffre national de la mention Informatique (64,3 %, InserSup, portée nationale), que la
   phrase présente comme tel. La « promotion 2024 » est écrite par le modèle et n'a pas été relue contre la source
   nationale.

Aucune paire fausse trouvée. Limite : la 1re passe vérifie qu'une ligne nomme la formation du jeton, pas qu'elle n'en
nomme aucune autre. Ce cas est celui de la règle des lieux concurrents, qui l'a rejeté une fois (§5, V-SAN-14.0).

**Discordances de l'appel (3), relues** :
- V-INF-06.0 : la v8 écrit « 6 sur 10 (62 %) » de néo-bacheliers au portail maths-info de Lyon 1, la fiche dit 51 %.
  C'est une vraie faute de la v8, attrapée. Le code a servi « (chiffre à vérifier sur sa fiche officielle) » aux deux
  places, mais trois défauts restent dans la phrase servie (§6).
- V-MAT-08.0 : « 1 candidat sur 2 » pour 46 % (TSI de Pau). Arrondi large, refusé par la concordance stricte ; servi
  « une part des candidats (chiffre à vérifier ...) ». C'est une forme dégradée, pas une faute évitée.

Relevés, sans décider : 15 appels faits (durée médiane 5,6 s), 147 jetons posés, 0 écarté, 1 appel rejeté (V-SAN-03.0,
« texte changé », réponse v8 servie). Appels sautés : 7 « aucun chiffre adossé », 2 « échéance proche », 4 jamais
atteints (les tours en échéance). Réécritures abouties : A 10, (b) 1.

## 5. C6 : les 4 phrases retirées après la pose

Motifs recalculés hors ligne (le motif n'est pas tracé) avec `chiffres.controler` sur le texte à jetons, base P2.

| Tour | Phrase | Motif du code | Juste ? |
|---|---|---|---|
| V-INF-13.0 | « Places : 104, inchangées depuis 2023. » (BUT info, IUT de Villetaneuse) | formation non désignée ; « année écrite 2023, valeur de 2025 » | **juste** : 104 places en 2023, 2024 et 2025 |
| V-INF-13.0 | « Places : 88, inchangées depuis 2023. » (BUT info, IUT de Montreuil) | idem | **juste** : 88 places en 2023, 2024 et 2025 |
| V-SAN-15.0 | « BTS du lycée Jean Jaurès : 4 sur 5 en emploi 12 mois après la sortie, et 3 sur 10 poursuivent leurs études (promotions 2023-2024 cumulées, InserJeunes ...) » | formation non désignée (nommée par son établissement, sans marqueur) | **juste** : psup:15945, BTS diététique du lycée Jean Jaurès, 80 % et 29 %, InserJeunes cumul 2023-2024 |
| V-SAN-14.0 | « Sur les 9 écoles ..., les coûts annuels publiés vont de 1 709 € (Créteil) à 4 953 € (ADERE, Paris). » | lieu concurrent (Créteil pour le jeton d'ADERE) ; formation non désignée | **contestable** : les deux valeurs sont justes, mais le minimum « 1 709 € » est démenti par la même réponse (CHU de Rouen, 0 €). Le retrait n'est pas fautif. |

C6 tombe : 3 phrases justes retirées. Deux défauts de règle (BACKLOG) :
- **B301** : « formation non désignée dans la phrase » retire une phrase qui nomme sa formation en prose (établissement)
  ou en tête de son bloc de liste, sans marqueur dans la phrase même.
- **B302** : « année écrite, valeur d'une autre année » rejette « inchangées depuis 2023 », alors que la série est
  constante.

## 6. Forme : défauts hors du périmètre de C5

Une seule réponse, V-INF-06.0 (b), autour du jeton discordant (BACKLOG B303, B304) :
- « ((chiffre à vérifier sur sa fiche officielle)) » : double parenthèse quand la v8 avait mis le nombre entre
  parenthèses ;
- le nom écrit par le code (« (IUT Lyon1 Site de Villeurbanne Doua) ») tombe en fin de phrase, après la clause qui
  parle du portail de Lyon 1 ;
- « soit 4 admis sur 10 qui venaient d'ailleurs » reste servi : c'est un nombre calculé par la v8 depuis son 62 %
  faux (51 % donne environ 5 sur 10). Il n'est pas adossé, donc ni le jeton ni le code ne le voient.

## 7. Trois réponses choisies avant lecture, à relire par Jarvis

`a_relire.md`, section 1, A et (b) côte à côte : V-SAN-02.0 (taux d'accès du PASS à Lille), V-INF-08.0 (master de
cryptologie de Bordeaux), V-MAT-09.0 (actuariat à Lyon 1).

## 8. Ce que je propose, sans décider

- Le mécanisme lui-même tient là où on l'attendait. 0 échéance pendant l'appel, 0 mot changé, 0 paire fausse,
  0 défaut B297 ni B298, durée médiane 0,93 × A, moins cher, 1 réécriture contre 10, une vraie faute de la v8 attrapée.
- Ce qui le fait tomber ici :
  - C6, par deux règles de paire trop larges (B301, B302), corrigibles à 0 USD et rejouables hors ligne sur ces tours ;
  - C1a et C1c, par des échéances sur un chemin commun aux deux bras, face à une référence A qui en a eu 0 sur 27.
- Avant un éclaireur 3 : corriger B301 à B304, puis rejouer hors ligne les 27 tours de (b). Et décider à l'avance
  ce que C1 doit compter, par exemple les seules échéances dans un segment que (b) change (l'appel lui-même, C1b),
  plus une alarme sur le total.
