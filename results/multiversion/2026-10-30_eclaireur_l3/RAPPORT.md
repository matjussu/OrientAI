# Éclaireur L3 : rapport (30/10 et 31/10/2026, Claudette 2)

Go de Matteo 13880 ; arrêt du 30/10 (`ARRET.md`), rejeu du 31/10 (go de Jarvis, Matteo 13923), chez Scaleway, base du
gel v2t (2c614d46a01f), échéance de banc 600 s ET plafond par appel 600 s (`appliquer_echeance_longue`, 7e9fc3c7).
A = v2t (racine d17bbda9, ac7688dd9627) ; B = v2u (bec08e16eade). Dépense : **7,45 USD sur 9** (registre corrigé de
+0,42 le 31/10, ff67f4da).

## Ce qui a été joué

- Premier passage (30/10) : 11 tours sur 38 coupés à 120 s par appel ; gardées les 3 conversations sans aucun tour coupé
  (V-INF-20, V-SAN-01, V-SAN-19).
- Rejeu (31/10) : sonde du débit V-INF-08 passée (médiane 160 jetons/s en A, 206 en B) ; V-INF-08, V-SAN-10, V-INF-12
  sur les deux bras ; V-INF-04 en B puis en A (arrêt du contrôle commun sur une réponse vide, puis A seul sur go).
- **Lu : 7 conversations communes, 13 tours par bras.** Non jouées : V-SAN-20, V-INF-14, V-MAT-14, V-INF-17, V-INF-18
  (L3 arrêté sur décision de Jarvis du 31/10).
- Aucune échéance réelle au rejeu (`garde_echeance.py`) ; aucun refus 402 ; garde L3 conforme.

## Panne V-INF-04.1 : le tour, pas la v2u

Sur les deux bras, deux appels au cerveau finis en « length » (sortie maximale, réflexion seule) puis réponse vide :
B à 119,7 s (0,42 USD, mécanisme actif : L3b seul), A à 122,9 s (0,39 USD, aucun mécanisme). Au premier passage, ce tour
avait été coupé à 120 s sur les deux bras. À échéance longue, l'emballement ne coupe plus : il finit en « length ».
Défaut d'instrument trouvé là et corrigé (dbc94ed1) : le lanceur perdait le facturé et les appels d'une réponse vide.

## Critères (`lire_eclaireur.py lire`, `lecture.json`)

| | A (v2t) | B (v2u) | critère | verdict |
|---|---|---|---|---|
| K1 : réflexion des appels à outils, sommée | 53 457 | 45 542 (85 %) | B au plus 80 % de A | NE TIENT PAS |
| K2 : réflexion du 1er appel, tours de santé touchés | 5 357 (4 tours) | 7 097 (+32 %) | B sous A | NE TIENT PAS |
| K3 : appels d'outils ratés | 6 | 1 | B au plus A | tient |
| K4 : coût médian par tour | 0,162 USD | 0,116 USD (-28 %) | B au plus A | tient |
| K5 : lecture de Jarvis | | | pas de perte de fond | à lire (`K5_reponses.md`, V-SAN-10.1 seule lisible) |

**L'éclaireur ne passe pas** (K1 et K2). Réserves de mesure :
- K1 compte 0 pour V-INF-04.1 en B (appels non relevés avant dbc94ed1) contre 1 105 en A ; sans ce tour : 87 %, toujours
  au-dessus de 80 %.
- K2 porte sur 4 tours (V-SAN-20.1 non joué). Par tour (A / B) : V-SAN-01.0 1 406 / 2 625 ; V-SAN-01.1 444 / 1 004 ;
  V-SAN-10.0 1 215 / 1 015 ; V-SAN-10.1 2 292 / 2 453. Avec les 4 sections de la réforme d'office (M1), le modèle
  réfléchit PLUS au 1er appel sur 3 tours sur 4 : la conception de M1 laissait ce point non établi, il est mesuré ici
  contre M1, sur un petit nombre de tours.

## Relevés sans décider

- Temps normalisé du tour : médiane A 79,6 s, B 57,5 s ; p90 120 s sur les deux (plafonné) ; échéances simulées à 120 s :
  A 5, B 2.
- Coût total : A 2,37 USD, B 2,28 USD.
- K1 par tour : les plus fortes baisses de B sont sur des tours à M2 ou L3b (V-INF-20.1 7 839 -> 3 298 ; V-SAN-01.0
  6 085 -> 2 625 ; V-SAN-19.1 4 492 -> 3 371) ; hausses sur V-INF-12.0 (L3b, 7 457 -> 9 312) et V-SAN-10.0 (M1).
  Attribution par mécanisme non tentée sur 13 tours (bruit borne haute 22,2 s, B318).
