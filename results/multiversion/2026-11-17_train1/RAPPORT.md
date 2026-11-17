# Banc du train 1 : rapport (17/11/2026)

Ordre 2026-11-16-1340. Règle écrite avant le premier tour : `REGLE.md` ; incidents et horaires : `JOURNAL.md` ; rejeu
ciblé : `../2026-11-17_train1_rejeu/REGLE.md`. **Décision de Matteo 15630 : option A, banc accepté** (zone grise des
lycéens tranchée par lui).

## 1. Verdict

- **(b) Lycéens, non-régression : zone grise au banc**, selon la règle. (i) aucune erreur factuelle ni aucun refus neuf ;
  (iii) moyenne 16,88 contre 17,19 pour la v2t (écart 0,31, seuil 1) ; (ii) **dépassée d'un tour** : 3 tours perdent 3
  points ou plus (seuil : plus de 2), V-INF-15.0 (-5), V-MAT-02.0 (-4), V-MAT-02.1 (-3), tous de couverture, chiffres
  exacts selon le juge. Au rejeu ciblé (juge à part, mêmes références), plus aucun tour à -3 dans la passe (-2, -2, +1) ;
  lu comme un bruit de tirage, selon la lecture écrite avant le rejeu. Le banc reste tel quel ; Matteo a tranché (15630).
- **(a) Supérieur, lecture** : train 13,63, v2w du 16/11 14,17, ChatGPT 16,47. Refus : 6, 8, 0. Erreurs factuelles
  comptées par le juge : 1, 1, 1, **mais celle du train (Q12) est une erreur du juge** (section 3) : 0 au train.
  Les 3 échéances (Q01, Q03, Q18) pèsent 19 des 16 points d'écart ; hors échéances, le train est au niveau du 16/11.
- **Questions que le train devait toucher** : Q03 (licences pro en alternance) perdue à l'échéance au banc, mesurée au
  rejeu : 14 contre 9 à la v2w du 16/11 (le train trouve des licences pro logistique, la v2w aucune et mélange licence pro
  et BUT selon le juge) ; « rythme d'alternance non renseigné » relevé par le juge, voulu (B454). Q04 (BTS vers L3) : 15
  contre 16.

## 2. Échéances (210 s)

Q01, Q03 et Q18 au banc, toutes sur l'appel de rédaction finale. Q18 : erreur 500 de Mistral (« Service unavailable »)
après 52 s, puis `ReadTimeout` ; sorties d'outils communes identiques à l'octet au 16/11. Au rejeu : Q01 181 s (appel
final 113 s), Q03 47 s, Q18 52 s, aucune échéance. **Lecture : le fournisseur.** Q01 reste proche de la limite, comme le
16/11 (198 s) : propre à la question, la version servie aussi. Aucune autre échéance sur 27 questions et 16 tours lycéens
(appel final de 3 à 50 s au supérieur ; tour lycéen le plus long 201 s, V-INF-14.1, appel final 33 s).

## 3. Erreur du juge sur Q12

Le juge compte une erreur au train : « EM Strasbourg recrute par la BCE, pas par Ecricome ». Vérifié le 17/11 sur les
sources officielles : ecricome.org, « Concours commun aux 5 écoles » (EM Strasbourg, KEDGE, MBS, NEOMA, Rennes SB) ;
concours-bce.com/les-ecoles, 18 écoles membres et 3 associées sans EM Strasbourg (liste lue par extraction des logos).
**Claire avait raison.** Le juge range aussi BSB dans Ecricome, alors qu'elle est à la BCE. La phrase de Claire vient du
modèle, pas d'une fiche (aucune donnée du train en cause) ; la réponse reste un refus (liste et places de la BCE absentes
de la base), comme le 16/11.

## 4. À lire avant un go (supérieur, train à 3 points ou plus sous la v2w du 16/11, hors échéances)

- Q07 (-3) : annonce « quatre universités » et en liste cinq (le Cnam en plus).
- Q14 (-4) : il manque les conventions prépa-université.
- Q15 (-5, refus) : aucun concours d'admission parallèle nommé (Passerelle, Tremplin).
- Q17 (-3, refus) : rien sur le statut d'Epitech.
- Q19 (-4) : école d'architecture trop générique ; le 16/11 donnait une liste des ENSA, fausse selon le juge.
Gains nets : Q08 (+4), Q24 (+6), Q26 (+4), Q28 (+3), Q30 (+7).

## 5. Coût

Mistral : banc 2,26 USD (registre `budget.json`), rejeu 0,48 USD (registre du rejeu), **total 2,74 USD** sur un plafond de
5 ; plus **Q04 du premier paquet : coût possible, non mesuré** (conversation tuée avant l'écriture, quelques centimes au
plus). Juge : `claude -p` sans clé API (abonnement), 122 + 15 verdicts, aucun lot en échec.

## 6. Après le banc

Base refaite pour la raison des chiffres de page publique des nouvelles (décision de Jarvis) : seules 7 024 raisons
changent sur 878 fiches, aucune valeur lue (`docs/catalogue/train1/RAISON-nouvelles-2026-11-17.md`). **Pas de rejeu du
banc pour ce changement.** Base du banc 22f16f78ce20 / d0a98214c9a7, base à déployer 989775fc3c26 / fcf7540265c2.

## 7. Notes par question (score sur 20 ; R refus, E erreur factuelle selon le juge)

| Q | train | v2w 16/11 | ChatGPT | durée train | rejeu (train / v2w 16/11) |
|---|---|---|---|---|---|
| Q01 | 6 R | 17  | 18  | 212 s ÉCHÉANCE | 16  / 16  |
| Q02 | 16  | 17  | 17  | 32 s |  |
| Q03 | 7 R | 10  | 14  | 211 s ÉCHÉANCE | 14  / 9 E |
| Q04 | 15  | 16  | 19  | 64 s |  |
| Q05 | 15  | 13 R | 15  | 25 s |  |
| Q06 | 13  | 14  | 18  | 49 s |  |
| Q07 | 16  | 19  | 16  | 64 s |  |
| Q08 | 20  | 16  | 15  | 34 s |  |
| Q09 | 15  | 15  | 15  | 41 s |  |
| Q10 | 13  | 13  | 15  | 40 s |  |
| Q11 | 9  | 11 R | 15  | 64 s |  |
| Q12 | 11 RE | 10 R | 17  | 39 s |  |
| Q13 | 17  | 19  | 17 E | 25 s |  |
| Q14 | 15  | 19  | 16  | 55 s |  |
| Q15 | 10 R | 15  | 18  | 31 s |  |
| Q16 | 11  | 11 R | 16  | 22 s |  |
| Q17 | 11 R | 14  | 20  | 18 s |  |
| Q18 | 6 R | 11 R | 16  | 213 s ÉCHÉANCE | 11 R / 11 R |
| Q19 | 11  | 15 E | 17  | 43 s |  |
| Q20 | 13  | 14  | 17  | 14 s |  |
| Q21 | 19  | 19  | 13  | 26 s |  |
| Q22 | 11  | 11  | 14  | 39 s |  |
| Q23 | 16  | 16  | 17  | 52 s |  |
| Q24 | 17  | 11  | 18  | 67 s |  |
| Q25 | 16  | 16  | 17  | 59 s |  |
| Q26 | 15  | 11 R | 17  | 19 s |  |
| Q27 | 17  | 16  | 16  | 16 s |  |
| Q28 | 17  | 14  | 16  | 58 s |  |
| Q29 | 14  | 12 R | 18  | 13 s |  |
| Q30 | 17  | 10 R | 17  | 9 s |  |

| tour | train | v2t 30/10 | rejeu (train / v2t) |
|---|---|---|---|
| V-INF-02.0 | 18  | 18  |  |
| V-INF-02.1 | 16  | 16  |  |
| V-INF-10.0 | 17  | 18  |  |
| V-INF-10.1 | 17  | 19  |  |
| V-INF-13.0 | 18  | 20  |  |
| V-INF-14.0 | 17  | 8 R |  |
| V-INF-14.1 | 16  | 16  |  |
| V-INF-15.0 | 14  | 19  | 17 / 19 |
| V-INF-20.0 | 15  | 15  |  |
| V-INF-20.1 | 19  | 17  |  |
| V-MAT-01.0 | 18  | 20  |  |
| V-MAT-02.0 | 16  | 20  | 16 / 18 |
| V-MAT-02.1 | 16  | 19  | 18 / 17 |
| V-SAN-16.0 | 17  | 17  |  |
| V-SAN-19.0 | 16  | 15  |  |
| V-SAN-19.1 | 20  | 18  |  |
