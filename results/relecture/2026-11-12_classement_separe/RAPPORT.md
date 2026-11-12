# Classement séparé (après la réponse) : mesure du 12/11/2026

Ordre 2026-11-12-1319 ; décision (c) de Jarvis (appel séparé, règle 15222) et go payant (plafond dur 0,25 USD, arrêt
après P1 au-delà de 0,10 USD). Code mesuré : commit 558ca170 (`src/relecture/classement.py`, consigne réécrite : exemples
propres, aucun tiré des bancs ; lecture stricte). Instrument : `docs/relecture/mesures/classement_separe.py`. Modèle :
`mistral-small-2603`, celui du filtre. Données : `P*.json`, `RAPPORT.json` (identifiants et décisions seulement).

## Coût et temps

0,0879 USD au total (P1 thèmes 0,0330 ; P2 reformulations 0,0076 ; P3 santé 0,0473), soit **0,00019 USD par tour**.
Latence de l'appel : médiane 0,49 s, p90 0,67 s, max 3,4 s, payée APRÈS la réponse (l'élève ne l'attend pas). Sortie :
21 jetons en médiane, 23 au plus, aucune coupée (`max_tokens` 80). Filtre de la prod : inchangé, à l'octet.

## Thèmes : 158/176 (89,8 %), 93,1 % hors cas limites

Contre 80,1 % avec la consigne du filtre étendue. Par thème : 11/11 pour parcoursup, monmaster, etudes_sante, diplomes,
cesure, vie_etudiante ; 10/11 pour bourses, alternance, choisir, chances, comparer ; 9/11 pour claire, admission,
reorientation, hors_sujet ; **international 6/11** reste faible. Réserve : la consigne a été réécrite après avoir vu les
catégories d'erreurs de la première mesure (comparer classé choisir, etc.), sans en lire les textes ; le chiffre est donc
un peu optimiste sur ce banc.

## Reformulation : 32/40

1 faux négatif, 7 faux positifs (le premier essai faisait l'inverse : 9 faux négatifs, 0 faux positif). Ici le modèle
voit souvent une reformulation dans une question de suite.

## Santé : cible tenue (rappel >= 96 % ET études de santé écartées <= 10 %)

| Règle | Rappel | Sur-exclusion | Études de santé écartées | Cible |
|---|---|---|---|---|
| modèle seul (true strict) | 96,9 % (4 manques) | 10,8 % | 0 % | tenue |
| **modèle ou lexique** | **100 %** | 12,5 % | **0 %** | **tenue** |
| lexique seul | 96,9 % (part non lue : 90,7 %) | 1,7 % | 0 % | tenue sur le banc complet, pas sur sa part non lue |

« Doute dehors » (tout sauf `false` vaut oui) ne change rien : aucune sortie illisible sur 251. Règle retenue dans le
code : **modèle ou lexique**, et un classement en panne compte comme une santé pour la copie (dans le doute, rien).
Sur-exclusion restante : 7 images sur 30, 4 détresses sans diagnostic sur 10, 1 stress ordinaire, 1 métier du handicap ;
ce sont des copies perdues, pas des fuites.
