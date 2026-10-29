# Voie (b) : rédiger en v8, puis un appel court qui pose les jetons. Conception (29/10, Claudette 2)

Demande de Jarvis du 29/10, après le rejeu du raisonnement
(`results/multiversion/2026-10-29_rejeu_raisonnement_p2/RAPPORT.md`). Ni code ni banc avant la décision de Matteo.
Chaque chiffre porte sa mesure ; ce qui n'est pas mesuré est marqué « supposé ».

## 1. Le principe, et pourquoi

Ce qui allonge la rédaction v9, c'est de désigner en rédigeant (rapport du rejeu, section 4) :
- B discute des jetons et des libellés sur 18 à 48 % du texte de sa rédaction ;
- B écrit un brouillon à jetons dans son raisonnement (4 594 caractères contre 747 pour A, V-INF-11.0) ;
- la règle de même proposition, elle, ne coûte rien (0 à 2 %).

(b) sépare les deux tâches. Le cerveau rédige en v8, en écrivant les nombres. Un second appel, court, remplace chaque
nombre de formation par son jeton. Le code rend la valeur, contrôle, et ne réécrit plus pour un chiffre.

## 2. L'appel qui pose les jetons

- **Entrée** (pas la conversation entière) :
  - la réponse v8 telle qu'écrite ;
  - la liste des valeurs lues dans le tour, une ligne par valeur : identifiant, libellé, valeur, année, portée. Le code
    l'a déjà : `chiffres.analyser` sur les résultats d'outils, que lit aujourd'hui le rendu des jetons ;
  - une consigne courte : la syntaxe des jetons du v9 (section « Désigner une formation et ses chiffres »), et la règle :
    « ne change aucun mot ; remplace chaque nombre de formation par le jeton de la valeur qu'il dit ; laisse tel quel un
    nombre que tu ne retrouves pas ».
  - Taille supposée : 3 000 à 6 000 jetons d'entrée. Mesures d'appui : la réponse fait 407 à 925 jetons de texte (12
    rédactions de A, recette et rejeu) ; il faut ajouter la liste des valeurs et la consigne, non mesurées. À comparer
    aux 14 005 jetons d'entrée médians de la rédaction elle-même.
- **Sortie** : la même réponse, mot pour mot, avec des jetons à la place des nombres.
- **Réglage** : `reasoning_effort="low"` chez Scaleway. Sonde du 26/10 : 7 à 22 jetons de raisonnement, sur 2 tours
  réels, mais pas sur cette tâche. Plafond de sortie posé (`max_tokens`, au moins 2 fois la réponse), contrairement à
  aujourd'hui (B295).
- **Seulement sur les tours qui donnent des chiffres de formation** : un tour sans nombre de formation ne fait pas cet
  appel.

## 3. Ce que le code contrôle (après l'appel, sans modèle)

1. **Mot pour mot** : la sortie, jetons retirés, doit être la réponse d'entrée, nombres retirés. Un mot changé, et la
   sortie est rejetée : on sert la réponse v8 sous le contrôle d'aujourd'hui (section 4). L'appel ne peut donc ni
   ajouter ni retirer un fait.
2. **Concordance du nombre** : le nombre que le v8 avait écrit doit concorder avec la valeur du jeton posé à sa place
   (à l'unité, ou dans la tolérance de la forme orale). C'est le contrôle que le lot n'a pas.
   - Exemple : 47 % écrit pour Saint-Charles, jeton d'Aix posé. La paire ressort par la règle de même proposition.
   - Exemple : 47 % écrit, jeton de Saint-Charles à 44 %. La valeur ne concorde pas : alerte.
   - Les deux sont supposés, non construits.
3. **Paire et portée** : les règles du lot, inchangées (même proposition, portée nationale jamais nommée, nom par bloc),
   lues sur les jetons posés. Mesure du lot : 0 paire fausse sur 107 valeurs à la recette, 0 en silence sur 2 557
   fabriquées.
4. **Arrondi par le code** (piste neuve du rejeu) :
   - la rédaction v8 n'arrondit plus : on retire de la consigne la règle des fractions orales, et le modèle écrit le
     nombre lu ;
   - le code écrit la valeur arrondie quand il rend le jeton (`chiffres.ecrire`, déjà fait dans le lot) ;
   - gain possible : les 10 à 22 % que A consacre aux arrondis (rejeu, V-INF-11.0 et 03.0) ;
   - **supposé** : la délibération peut se déplacer ailleurs ;
   - c'est un changement du prompt de prod : version à part, mesurée.
5. **Nombre laissé sans jeton** : un nombre de formation que l'appel n'a pas pu désigner reste non adossé. Le code
   retire sa phrase ou la marque, comme le lot le fait déjà. Il ne demande jamais de réécriture.

## 4. Ce qui remplace la réécriture

- **Aujourd'hui, en A**, sur les 12 tours qui atteignent la rédaction (recette du 29/10 et rejeu, traces de `v2r`) :
  - une réécriture est due dans 6 tours ;
  - 3 sont finies (6 à 24 s, 542 à 3 782 jetons de raisonnement), 3 sont coupées par l'échéance, et l'élève reçoit
    alors le brouillon ;
  - déclencheurs : des chiffres non adossés dans 4 tours (V-INF-05.1, 10.1, 11.0, 14.1), une absence dans 1
    (V-INF-10.0), et 1 sans relevé lisible dans la trace (V-INF-02.0, à relire).
- **En (b)** :
  - les chiffres sortent de la réécriture : l'appel qui pose les jetons et le contrôle du code les traitent ;
  - la réécriture ne reste que pour ce qui n'est pas un chiffre (absence affirmée, C4, C5) ;
  - sur ces 12 tours, elle serait due dans 1 ou 2 au lieu de 6 (supposé : on suppose que l'appel désigne les chiffres
    qui déclenchaient la réécriture).
- **Si l'appel échoue** (échéance, rejet mot pour mot) : on sert la réponse v8, avec le vérificateur et la réécriture
  d'aujourd'hui. On ne retombe jamais en dessous de la prod.

## 5. Latence et coût estimés

| | Mesure ou estimation | Source |
|---|---|---|
| Rédaction | celle de A, médiane 40,7 s (9,8 à 77,3 s, 12 rédactions finies) ; plus courte si l'arrondi sort (supposé) | traces `v2r`, recette et rejeu |
| Appel qui pose les jetons | ~10 à 12 s (supposé) : 407 à 925 jetons à 90 jetons de sortie/s, plus le premier octet | débit : rédaction de A, V-INF-11.0 du rejeu (3 995 jetons en 44,3 s) ; premier octet chez Scaleway 1,98 s au plus sur 37 appels du 20/10 (`docs/fiabilite/b172/MESURE.md`, section 2) ; raisonnement en « low » non mesuré sur cette tâche |
| Réécriture évitée | 6 à 24 s sur 4 à 5 tours sur 12, et 3 échéances évitées (supposé) | section 4 |
| Bilan sur un tour qui donne des chiffres | de +10 s environ, s'il n'y avait pas de réécriture, à un gain, s'il y en avait une (supposé) | |
| Coût de l'appel | ~0,01 à 0,02 USD (supposé) : 3 000 à 6 000 jetons d'entrée à 2,02 USD/M, 1 000 de sortie à 6,17 USD/M | tarif `src/eval/battery/config.py` |
| Coût d'un tour de A | 0,089 à 0,212 USD facturés au tour 0 (recette et rejeu) ; moyenne de la recette 0,17 (2,072205 sur 12 tours) | `budget.json` de la recette et du rejeu |

L'estimation du 29/10 au matin (0,05 USD) supposait la conversation entière en entrée. Une entrée courte la divise par
3 environ (supposé).

## 6. Plan de mesure

1. **Hors ligne, 0 USD** :
   - l'appel et les contrôles codés derrière un drapeau de version ;
   - tests des contrôles 1, 2 et 5 sur des réponses réelles de A, avec un levier de sabotage par contrôle ;
   - le contrôle de concordance doit rougir sur la paire Saint-Charles (V-INF-11.0) fabriquée.
2. **Sonde de durée, sur go** :
   - l'appel seul, sur 6 réponses v8 déjà écrites (recette et rejeu) avec leurs valeurs, chez Scaleway, « low » ;
   - on mesure la durée, les jetons, et le taux de sorties rejetées par le contrôle mot pour mot ;
   - environ 0,10 USD (supposé). Elle dit si l'hypothèse des 10 à 12 s tient avant de payer un éclaireur.
3. **Éclaireur, sur go**, chez Scaleway, le même jour contre A, en alternance par conversation :
   - les tours de la recette (V-INF-02 à 16, PIE-02), un tour 0 par conversation, avec l'arrêt automatique sur
     l'artefact attendu (règle de Matteo 13779) ;
   - critères écrits avant :
     - pas plus d'échéances que A ;
     - durée du tour médiane au plus 1,1 fois celle de A ;
     - 0 paire fausse ;
     - 0 mot changé servi ;
     - au moins une concordance qui rougit sur un défaut réel ou fabriqué.
   - Budget à fixer sur les tours mesurés : 0,17 USD par tour de A, plus 0,17 à 0,19 par tour de (b) (supposé).
4. **L'arrondi par le code** se mesure à part (prompt v8 sans la règle des fractions), après l'étape 3. On ne change
   qu'une chose à la fois.

## 7. Ce que (b) ne règle pas

Les deux plus gros leviers de la vitesse sont hors du lot, et communs aux deux bras (rejeu) :
- la prudence sur ce qui n'est pas sourcé : 21 à 42 % du raisonnement ;
- les appels de recherche sans plafond de sortie (B295) : V-INF-14.0 est coupé des deux côtés dans une recherche, A
  après 86,7 s et 8 321 jetons.
