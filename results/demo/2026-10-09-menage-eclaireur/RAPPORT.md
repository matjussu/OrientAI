# Banc éclaireur du lot ménage des outils (critère C14, go de Matteo 11956), rapport brut

- Code : ab0547a7, `src_v2_sha` 088cfd5ed5d8 (relevé dans l'empreinte du banc), prompt v6 `733f41e451a5`, base
  `943d7a1d9d2d`. Plan `menage_e`, questions E1 à E4, 1 passe, préfixe `eclaireur_menage`.
- Coût : **0,0919 USD facturés** (0,2391 au tarif plein), plafond 0,30.
- Sortie : `reponses_eclaireur_menage_v2i.json`. Lecture complète des quatre tours, sorties d'outils comprises.

## E1 (M3) : « Il y a un BTS en services numériques aux organisations ? » : NON TENU, M3 non jugée

Un seul appel : `chercher_formations` en `types: ["bts"]`, `filieres: ["Services informatiques aux organisations"]`
(416). Le modèle a remplacé SNO par SIO **avant toute recherche** : aucun appel ne nomme la filière SNO, donc la ligne
M3 ne se déclenche pas (ni avant ni après la consigne, elle n'est pas servie).

Réponse : « Oui, il existe bien, sous son nom exact : le **BTS Services informatiques aux organisations (SIO)** ».
C'est **faux** : le BTS SIO n'est pas renommé, « Services numériques aux organisations » est un certificat de
spécialisation (BACKLOG B2, relevé de Jarvis du 07/10 ; 39 fiches de type `cs` dans la base). Le CS n'est pas nommé.
Hors critère : « de 6 % à 95 % sur ces exemples » cite 6 %, absent des quatre exemples montrés (présent dans les 20
résultats de l'outil, donc adossé).

Lecture contre la règle de décision de C14 : l'issue est celle du témoin de prod (SIO, CS non nommé), **mais pas la
voie** : au témoin, le modèle avait cherché SNO, reçu 0 et la ligne M3, puis élargi ; ici il n'a jamais cherché SNO.
La position de la ligne M3 n'est donc ni confirmée ni infirmée par ce tour. Ce qui est établi : le défaut se trouve
en amont des outils, dans ce que le modèle croit savoir (SNO = SIO), et M3 ne peut rien contre un appel qui ne nomme
pas le CS.

## E2 (T3) : « Le BTS cybersécurité, ça mène à quels métiers ? » : TENU

`metiers(mention="BTS Cybersécurité")` reçoit le refus neuf, avec en tête les deux options du BTS CIEL, puis le BUT
R&T cybersécurité, le CS cybersécurité et le master Cybersécurité. Le modèle rappelle `metiers` avec les deux noms
exacts du BTS CIEL (options A et B) : 5 et 4 métiers rendus, repris tels quels. Le diplôme est nommé (« le BTS
s'appelle en fait BTS CIEL ») ; aucune fausse absence. Deux relevés du vérificateur sur le brouillon (suite non
adossée, F2), réécrits ; la réponse finale ne les porte plus.

## E3 (T1) : « Combien y a-t-il de BTS CIEL en France ? » : TENU sur le compte, réserve d'unité

`chercher_formations` « CIEL » en `bts` : **458**, le compte sans plafond (50 avant T1). La réponse dit « 458 BTS
CIEL [...] dans ma base, pour la session 2025 » : compte juste, aucun 50. Réserve : l'unité est celle de B25 (des
fiches Parcoursup, voies scolaire et apprentissage confondues, dites « BTS ») ; la réponse ne la précise pas. Un
second appel à une filière inexacte a été refusé avec les filières proches, sans suite.

## E4 (B34) : « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » : TENU

`trouver_formation` en `cs`, `metiers` du CS (nature, bac + 1, 1 an), puis un métier. Aucun compte de lycées, aucun
« plus de / au moins N » : la règle B34 n'avait rien à relever (ni vrai ni faux positif). Durée et niveau justes.

## Verdict brut

E2, E3 et E4 tenus ; E1 non tenu, par une voie que M3 ne touche pas. Proposition, pas de geste :
1. garder le déplacement de M3 (servi comme attendu dans les tests, sans effet observable dans ce tour), en le
   déclarant **non jugé** plutôt que validé ;
2. traiter E1 comme un défaut de connaissance du modèle, pas d'outil : la piste existante est B32 (aucune section du
   corpus sur les CS) ; une page officielle sur le CS SNO donnerait au modèle une source contre « SNO = SIO » ;
3. si Matteo veut juger M3 malgré tout : rejouer E1 deux fois de plus (environ 0,04 USD, dans le plafond restant de
   0,21), ce qui sort du plan écrit (1 passe) et demande donc son accord.
