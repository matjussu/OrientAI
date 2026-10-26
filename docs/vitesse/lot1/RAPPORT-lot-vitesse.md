# Lot vitesse (v2o) : ce qui a marché, ce qui a échoué, et pourquoi

Ordre 2026-10-26-1425, 26/10/2026, Claudette 2. Pour Matteo. Rien n'est en prod. Dépense : 9,19 USD sur les 10 du lot
(sonde 0,17 ; banc 5,45 ; rejeu 3,56).

## En une minute

1. **Le lot avait deux idées.** (L2) Envoyer au modèle une liste d'outils plus courte, sans changer un mot de ce
   qu'elle dit, pour payer moins. (L3) Couper un appel au modèle quand il réfléchit trop longtemps, puis lui redemander
   une réponse rapide, pour éviter les « Je n'ai pas pu terminer ma réponse à temps ».
2. **L3 a échoué, et c'est mesuré.** Au banc (79 questions, chez Mistral comme la référence), la nouvelle version a
   donné 16 réponses hors délai contre 2 pour la version en prod, dont 10 réponses de secours contre 0. Le plafond en
   cause 11. Chez Mistral, on ne peut pas dire au modèle « réponds sans réfléchir » : on coupe donc un appel qui avait
   déjà réfléchi 30 à 90 secondes, on jette ce travail, et la deuxième demande recommence à réfléchir. Une sonde
   faite avant le banc l'avait montré ; j'en avais sous-estimé l'effet. **L3 est éteint** (le code reste, avec ses
   tests).
3. **L2 tient.** Le modèle appelle toujours ses outils correctement (0 erreur sur 399 appels au banc). Chaque appel au
   modèle lit environ 2 800 jetons de moins, soit 9,5 % de coût en moins au tarif plein. Chez Mistral, cette partie était
   déjà servie en cache, donc presque gratuite : la facture du banc n'a pas baissé (elle a monté de 6,7 %, surtout à
   cause des appels coupés par L3, payés puis refaits). Chez Scaleway, qui sert la prod et ne publie aucun tarif réduit
   pour son cache, le gain serait d'environ 14 % par question (estimation du 26/10, à confirmer par la facture).
4. **Le rejeu ciblé dédouane L2.** Les 16 questions hors délai, rejouées en alternant la version en prod et la
   nouvelle version sans L3 : 6 hors délai pour la version en prod (elle n'en avait eu que 2 sur ces mêmes questions le
   13/10), 3 pour la nouvelle. Rien ne montre que la liste compactée fasse dépasser le délai. **Les délais dépassés
   varient beaucoup d'une passe à l'autre** : la version en prod en a fait 3 fois plus que le 13/10 sur les mêmes
   questions, avec un débit 11 % plus bas (215 contre 242 jetons par seconde) ; la nouvelle version, jouée en alternance
   le même après-midi, n'était pas plus lente (246). Une lenteur de Mistral ce jour-là est probable pour une part, pas
   établie ; elle pourrait aussi peser sur l'échec du lot éco-gestion le même jour (B146).
5. **Ce qui n'est pas mesuré** : la justesse des réponses de L2 seule. Le juge n'a pas tourné (le banc était déjà en
   échec). Mettre L2 seule en prod demanderait son propre banc, sur ton go.

## 1. Ce qui a été fait

| Étape | Résultat | Trace |
|---|---|---|
| Code : L2 et L3, nouvelle version v2o | 19 tests du lot, dont 3 qui vérifient qu'un sabotage fait bien échouer ce qu'il casse ; suite complète verte hors réseau ; CI verte | PR brouillon #286, `tests/test_vitesse_lot1.py` |
| Sonde chez Mistral (0,17 USD) | Mistral refuse « sans réflexion » ; « réflexion faible » réfléchit autant que la normale | `sondes/repli_mistral.json`, BACKLOG B148 |
| Valeur du plafond, lue sur les anciens bancs (gratuit) | 12 000 jetons devaient toucher 5,5 à 6,9 % des réponses ; au banc : 10,6 % | `mesures/plafond_sur_traces.txt` |
| Banc vertical (5,45 USD) | **Échec** sur les délais (16 contre 2) ; outils corrects (0 erreur sur 399) | `results/multiversion/2026-10-26_recette_v2o/VERDICT.md` |
| Rejeu ciblé, L3 éteint (3,56 USD) | Version en prod 6 hors délai, nouvelle version 3, sur les mêmes 16 questions le même après-midi | `results/multiversion/2026-10-26_rejeu_v2o_l2/rejeu.json` |

## 2. Pourquoi L3 a échoué

- Ce que je pensais : un plafond assez haut (12 000 jetons) ne toucherait que les rares réponses très longues, et la
  deuxième demande, « sans réfléchir », répondrait en quelques secondes. C'est ce qu'on avait vu chez Scaleway sur un
  seul exemple.
- Ce qui se passe chez Mistral : la deuxième demande réfléchit autant que la première (mesuré par la sonde). Elle est
  donc souvent coupée à son tour (5 fois sur 6 au banc), ou il ne reste plus de temps pour elle. Pendant ce temps, la
  première demande, si on l'avait laissée finir, aurait souvent répondu dans les délais : la version en prod a répondu
  à 10 de ces 11 questions en 26 à 84 secondes le 13/10 (la 11e, V-INF-07.0, était déjà hors délai pour elle).
- Ce qu'il faudrait pour une prochaine fois (BACKLOG B149) : un plafond qui dépend du temps qui reste, et une deuxième
  demande seulement chez un fournisseur dont on a mesuré qu'il sait répondre sans réfléchir.

## 3. Ce que dit le rejeu, et ses limites

- Sur les 16 questions visées : 6 hors délai et 4 secours pour la version en prod, 3 et 2 pour la nouvelle sans L3.
  Selon la règle écrite avant le rejeu, L2 n'est **pas mise en cause** (3 n'est pas plus que 6 + 1).
- Latence appariée question par question : la nouvelle version est un peu plus rapide en médiane (-5,4 s), avec de
  grands écarts dans les deux sens (de -62 s à +50 s pour 8 questions sur 10) : c'est le bruit habituel.
- Le coût ne se lit pas sur ce rejeu : une réponse coupée par le délai n'enregistre pas les jetons de l'appel coupé, et
  la version en prod en a deux fois plus. Le gain de L2 reste celui mesuré au banc (-2 800 jetons par appel).
- Une seule passe sur 16 questions : un écart de 1 ou 2 réponses hors délai est dans le bruit (sur deux passes d'un
  même code, le 14/10, seules 2 questions sur 10 étaient hors délai les deux fois).

## 4. Ce qui reste à décider (toi)

1. **L2 seule** : la mettre au banc complet (environ 6 USD chez Mistral, juge compris sur abonnement), ou la fondre dans
   le lot éco-gestion, qui doit être rebâti sur ce lot, et la juger avec lui.
2. **L3** : laisser éteint ; le reprendre seulement avec un plafond qui dépend du temps restant, mesuré chez le
   fournisseur qui sert (B149).
3. **Les délais dépassés le jour où Mistral est lent** : la version en prod elle-même en a eu 6 sur 16 cet après-midi.
   La prod sert aujourd'hui le cerveau chez Scaleway ; si elle revient chez Mistral, c'est un risque connu (B110, B147).
